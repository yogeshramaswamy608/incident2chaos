import csv
import hashlib
import json
import re
from collections import Counter
from importlib import resources
from pathlib import Path

import jsonschema
import pytest
import yaml

from incident2chaos import cli
from incident2chaos.codebook import fault_classes, injectability, triggers
from incident2chaos.coverage import measure, wilson
from incident2chaos.generate import Report, corpus_rows, experiments, load_report, render, report_from_corpus
from incident2chaos.recipes import Target, chaos_mesh, litmus

ROOT = Path(__file__).resolve().parents[1]
SCHEMAS = ROOT / "tests" / "schemas"
FAULTS = [f"F{i}" for i in range(1, 21)]
FULL_TARGET = Target(namespace="shop", label="app=checkout", dependency_label="app=orders-db", node="node-1",
                     zone="us-east-1a", host="db.example.com", port=8080, url="http://checkout.shop/")


# The codebook

def test_codebook_has_20_fault_classes_and_14_trigger_codes():
    assert list(fault_classes()) == FAULTS
    assert list(triggers()) == [f"T{i}" for i in range(1, 14)] + ["T99"]


def test_injectability_matches_each_codebook_line():
    for code, item in fault_classes().items():
        label = re.match(r"F\d+ .+?\. (A|P|N)(?:\.| on | in )", item["codebook_line"]).group(1)
        assert injectability(code) == label, code
    # Codebook version 3 (the author's mapping check, Tue Nov 24, 2026): F3, F8 and F16 are P, F19 is A.
    assert [injectability(c) for c in ("F3", "F8", "F16", "F19")] == ["P", "P", "P", "A"]
    assert injectability("F3", "Google Cloud incident report") == "P"
    assert injectability("F99") == "NS"


# The corpus and the paper's figures

def test_corpus_rows_are_unique_and_carry_no_report_text():
    rows = corpus_rows()
    assert len(rows) == 437
    assert len({(r["source"], r["report_id"]) for r in rows}) == 437
    # Dataset 2.0.0 withdrew the AWS and Cloudflare reports under those sites' terms (dataset/site_terms.md).
    assert not {r["source"] for r in rows} & {"AWS PES", "Cloudflare blog post-mortem"}
    for row in rows:
        assert row["url"].startswith("https://")
        for column in ("evidence_trigger", "evidence_fault"):
            assert len(row[column].split()) < 25, (row["corpus_no"], column)
            assert '"' not in row[column] and "“" not in row[column]
        assert len(row["title"]) <= 150, row["corpus_no"]
        if row["in_scope"] == "no":
            assert row["fault_primary"] == "" and row["trigger_primary"] == ""


def test_coverage_reproduces_paper_1_headline():
    result, mismatches = measure()
    assert mismatches == []
    (overall,) = result
    assert (overall["reports"], overall["in_scope"], overall["stated"]) == (437, 436, 429)
    assert (overall["A"], overall["P"], overall["N"], overall["not_stated"]) == (199, 228, 2, 7)
    assert round(100 * overall["A_share"], 1) == 46.4
    assert (round(100 * overall["A_low"], 1), round(100 * overall["A_high"], 1)) == (41.7, 51.1)
    assert overall["any_fault_A"] == 371


def test_coverage_by_source_matches_paper_table_3():
    expected = {  # source: reports, in scope, A, P, N, not stated, A share %, low %, high %
        "Microsoft Azure PIR": (81, 80, 36, 43, 1, 0, 45.0, 34.6, 55.9),
        "Google Cloud incident report": (172, 172, 87, 84, 1, 0, 50.6, 43.2, 58.0),
        "GitHub availability report": (184, 184, 76, 101, 0, 7, 42.9, 35.9, 50.3),
    }
    result, _ = measure(by="source")
    got = {r["group"]: (r["reports"], r["in_scope"], r["A"], r["P"], r["N"], r["not_stated"],
                        round(100 * r["A_share"], 1), round(100 * r["A_low"], 1), round(100 * r["A_high"], 1))
           for r in result if r["group"] != "All"}
    assert got == expected


def test_coverage_by_trigger_matches_paper_table_1():
    expected = {"T99": (44, 80), "T2": (24, 72), "T3": (37, 74), "T1": (34, 58), "T5": (6, 36), "T8": (18, 24),
                "T10": (12, 23), "T6": (9, 17), "T11": (1, 13), "T7": (9, 9), "T4": (3, 9), "T9": (1, 6),
                "T12": (0, 5), "T13": (1, 3)}
    result, _ = measure(by="trigger")
    got = {r["group"]: (r["A"], r["stated"]) for r in result if r["group"] not in ("All", "")}
    assert got == expected


def test_primary_fault_counts_match_paper_table_2():
    rows = [r for r in corpus_rows() if r["in_scope"] == "yes"]
    counts = Counter(r["fault_primary"] for r in rows)
    assert counts["F14"] == 64 and counts["F20"] == 63 and counts["F16"] == 45 and counts["F99"] == 7
    assert sum(counts.values()) == 436


def test_wilson_interval():
    low, high = wilson(199, 429)
    # Cross-check with the quadratic form of the score interval: (p - x)^2 = z^2 x (1 - x) / n.
    n, p, z = 429, 199 / 429, 1.959963984540054
    a, b, c = 1 + z * z / n, -(2 * p + z * z / n), p * p
    roots = sorted(((-b - (b * b - 4 * a * c) ** 0.5) / (2 * a), (-b + (b * b - 4 * a * c) ** 0.5) / (2 * a)))
    assert (round(low, 10), round(high, 10)) == (round(roots[0], 10), round(roots[1], 10))
    assert (round(low, 4), round(high, 4)) == (0.4172, 0.5112)
    assert wilson(0, 0) == (0.0, 0.0)


def _kappa(pairs):
    n = len(pairs)
    observed = sum(a == b for a, b in pairs) / n
    left, right = Counter(a for a, _ in pairs), Counter(b for _, b in pairs)
    expected = sum(left[k] * right[k] for k in left) / (n * n)
    return (observed - expected) / (1 - expected)


def test_blind_sample_reproduces_the_agreement_figures():
    text = resources.files("incident2chaos.data").joinpath("blind_sample.csv").read_text(encoding="utf-8")
    rows = list(csv.DictReader(text.splitlines()))
    assert len(rows) == 43
    both = [r for r in rows if r["first_pass_in_scope"] == "yes"]
    assert len(both) == 42
    by_no = {r["corpus_no"]: r for r in corpus_rows()}
    trig = [(r["first_pass_trigger"], r["author_trigger"]) for r in both]
    fault = [(r["first_pass_fault"], r["author_fault"]) for r in both]
    inj = [(injectability(a, by_no[r["corpus_no"]]["source"]), injectability(b, by_no[r["corpus_no"]]["source"]))
           for r, (a, b) in zip(both, fault)]
    assert sum(a == b for a, b in trig) == 31 and round(_kappa(trig), 2) == 0.70
    assert sum(a == b for a, b in fault) == 37 and round(_kappa(fault), 2) == 0.87
    assert sum(a == b for a, b in inj) == 39 and round(_kappa(inj), 2) == 0.86


def test_packaged_data_files_are_the_files_of_the_zenodo_record():
    # MD5 of the five data files of Zenodo dataset version 2.0.0. The three tables are the rows of version 1.0.2
    # without the AWS and Cloudflare reports; codebook version 3 changes the injectability of F3, F8, F16 and F19,
    # so 73 corpus values and 5 pilot values follow, and fault_classes.json carries the four new lines.
    expected = {
        "corpus.csv": "3630d0260a1cb2f3b50a036df16cbeff",
        "blind_sample.csv": "d4a429303245965209f6615dead38271",
        "pilot_check.csv": "2f343ef38887c4643f27855bb9a19664",
        "fault_classes.json": "cf70c67752674bd35207b84935a7422f",
        "triggers.json": "41422043c5a3ed96e7ef1c8167fbe54c",
    }
    for name, md5 in expected.items():
        data = resources.files("incident2chaos.data").joinpath(name).read_bytes()
        assert hashlib.md5(data).hexdigest() == md5, name


def test_azure_links_hold_the_review_address_by_tracking_id():
    # The address form of dataset version 1.0.2; tools/check_links.py opens the links themselves.
    base = "https://azure.status.microsoft/en-us/status/history/?trackingId="
    by_no = {r["corpus_no"]: r for r in corpus_rows()}
    azure = [r for r in by_no.values() if r["source"] == "Microsoft Azure PIR"]
    assert len(azure) == 81
    for row in azure:
        assert row["url"] == base + row["report_id"], row["corpus_no"]
    for name, count in (("blind_sample.csv", 43), ("pilot_check.csv", 34)):
        text = resources.files("incident2chaos.data").joinpath(name).read_text(encoding="utf-8")
        rows = list(csv.DictReader(text.splitlines()))
        assert len(rows) == count
        for row in rows:
            assert row["url"] == by_no[row["corpus_no"]]["url"], (name, row["corpus_no"])


def test_pilot_check_reproduces_the_pilot_figures():
    text = resources.files("incident2chaos.data").joinpath("pilot_check.csv").read_text(encoding="utf-8")
    rows = list(csv.DictReader(text.splitlines()))
    assert len(rows) == 34 and Counter(r["verdict"] for r in rows) == {"AGREE": 25, "CHANGE": 9}
    trig = [(r["proposed_trigger"], r["final_trigger"]) for r in rows]
    fault = [(r["proposed_fault"], r["final_fault"]) for r in rows]
    assert sum(a == b for a, b in trig) == 30 and round(_kappa(trig), 2) == 0.86
    assert sum(a == b for a, b in fault) == 29 and round(_kappa(fault), 2) == 0.83
    by_no = {r["corpus_no"]: r for r in corpus_rows()}
    for r in rows:
        assert by_no[r["corpus_no"]]["fault_primary"] == r["final_fault"]
        assert by_no[r["corpus_no"]]["trigger_primary"] == r["final_trigger"]


# The experiments

def _validator(schema):
    return jsonschema.Draft7Validator(schema)


def _unknown_fields(value, schema, path="", skip=("metadata",)):
    """Kubernetes drops unknown fields without an error, so check every key exists in the CRD schema."""
    found = []
    if isinstance(value, dict) and "properties" in schema:
        for key, item in value.items():
            if path == "" and key in skip:
                continue
            if key not in schema["properties"]:
                found.append(f"{path}.{key}")
            else:
                found += _unknown_fields(item, schema["properties"][key], f"{path}.{key}")
    elif isinstance(value, list) and "items" in schema:
        for i, item in enumerate(value):
            found += _unknown_fields(item, schema["items"], f"{path}[{i}]")
    return found


CM = json.loads((SCHEMAS / "chaos_mesh_crds.json").read_text())["schemas"]
LITMUS = json.loads((SCHEMAS / "litmus_chaosengine_crd.json").read_text())["schema"]


@pytest.mark.parametrize("fault", FAULTS)
def test_every_fault_class_except_f4_has_an_experiment(fault):
    recipes = [chaos_mesh(fault, "i2c-test", FULL_TARGET), litmus(fault, "i2c-test", FULL_TARGET)]
    if fault == "F4":
        assert recipes == [None, None]
    else:
        assert any(recipes), fault


@pytest.mark.parametrize("fault", FAULTS)
def test_chaos_mesh_manifests_validate_against_the_crds(fault):
    recipe = chaos_mesh(fault, "i2c-test", FULL_TARGET)
    if recipe is None:
        pytest.skip(f"no Chaos Mesh recipe for {fault}")
    for manifest in recipe.manifests:
        assert manifest["apiVersion"] == "chaos-mesh.org/v1alpha1"
        errors = list(_validator(CM[manifest["kind"]]).iter_errors(manifest))
        assert errors == [], [e.message for e in errors]
        assert _unknown_fields(manifest, CM[manifest["kind"]]) == []


@pytest.mark.parametrize("fault", FAULTS)
def test_litmus_manifests_validate_against_the_chaosengine_crd(fault):
    recipe = litmus(fault, "i2c-test", FULL_TARGET)
    if recipe is None:
        pytest.skip(f"no LitmusChaos recipe for {fault}")
    for manifest in recipe.manifests:
        if manifest["kind"] == "Secret":
            assert manifest["stringData"]["script.js"].startswith("import http")
            continue
        assert manifest["kind"] == "ChaosEngine"
        errors = list(_validator(LITMUS).iter_errors(manifest))
        assert errors == [], [e.message for e in errors]
        assert _unknown_fields(manifest, LITMUS) == []
        env = {e["name"]: e["value"] for e in manifest["spec"]["experiments"][0]["spec"]["components"]["env"]}
        assert env["TOTAL_CHAOS_DURATION"] == "60"
        assert all(isinstance(v, str) for v in env.values())


def test_names_are_valid_kubernetes_names():
    report = Report.from_mapping({"id": "A very long report id with Spaces and #anchors 2026-07-19T10:00Z " * 3,
                                  "title": "t", "url": "", "faults": FAULTS})
    for tool in ("chaos-mesh", "litmus"):
        for item in experiments(report, tool=tool, target=FULL_TARGET, all_faults=True):
            for manifest in item.manifests:
                name = manifest["metadata"]["name"]
                assert len(name) <= 63 and re.fullmatch(r"[a-z0-9]([-a-z0-9]*[a-z0-9])?", name), name


def test_example_report_generates_and_parses():
    report = load_report(ROOT / "examples" / "azure-storage-2024-11-13.yaml")
    assert report.primary_fault == "F9" and report.source == "Microsoft Azure PIR"
    items = experiments(report, tool="chaos-mesh", target=FULL_TARGET, all_faults=True)
    assert [i.fault for i in items] == ["F9", "F15", "F16", "F14"]
    assert [i.injectability for i in items] == ["A", "P", "P", "A"]
    docs = [d for d in yaml.safe_load_all(render(report, items, "chaos-mesh")) if d]
    assert [d["kind"] for d in docs] == ["DNSChaos", "IOChaos", "NetworkChaos", "HTTPChaos"]
    assert docs[0]["metadata"]["annotations"]["incident2chaos.io/report"] == "https://azure.status.microsoft/en-us/status/history/?trackingId=PSM0-BQ8"


def test_report_from_corpus_and_out_of_scope():
    report = report_from_corpus("31")
    assert report.id == "PSM0-BQ8" and report.primary_fault == "F9"
    with pytest.raises(ValueError):
        report_from_corpus("36")
    with pytest.raises(KeyError):
        report_from_corpus("no-such-report")


def test_not_injectable_and_not_stated():
    report = Report.from_mapping({"id": "x", "faults": ["F4", "F99"], "primary_fault": "F4"})
    items = experiments(report, all_faults=True)
    assert [(i.fault, i.injectability, i.manifests) for i in items] == [("F4", "N", []), ("F99", "NS", [])]


def test_bad_codes_are_rejected():
    with pytest.raises(ValueError):
        Report.from_mapping({"id": "x", "faults": ["F21"]})
    with pytest.raises(ValueError):
        Report.from_mapping({"id": "x", "faults": ["F1"], "trigger": "T14"})


# The command line

def test_cli_faults_generate_and_coverage(tmp_path, capsys):
    assert cli.main(["faults", "--triggers"]) == 0
    out = capsys.readouterr().out
    assert "F20" in out and "T99" in out and "A on AWS, P elsewhere" not in out
    target = tmp_path / "exp.yaml"
    assert cli.main(["generate", "--report", str(ROOT / "examples" / "azure-storage-2024-11-13.yaml"),
                     "--tool", "litmus", "--out", str(target)]) == 0
    docs = [d for d in yaml.safe_load_all(target.read_text()) if d]
    assert docs[0]["kind"] == "ChaosEngine" and docs[0]["spec"]["experiments"][0]["name"] == "pod-dns-error"
    capsys.readouterr()
    assert cli.main(["coverage", "--json"]) == 0
    data = json.loads(capsys.readouterr().out)
    assert data["groups"][0]["A"] == 199 and data["stored_value_mismatches"] == []
    assert cli.main(["generate"]) == 2


def test_unknown_field_check_catches_a_typo():
    manifest = chaos_mesh("F9", "i2c-test", FULL_TARGET).manifests[0]
    manifest["spec"]["pattern"] = manifest["spec"].pop("patterns")
    assert _unknown_fields(manifest, CM["DNSChaos"]) == [".spec.pattern"]


def test_badge_over_a_folder_of_reports(tmp_path, capsys):
    out = tmp_path / "badge.svg"
    folder = str(ROOT / "tools" / "e2e" / "badge_reports")
    assert cli.main(["badge", "--reports", folder, "--out", str(out)]) == 0
    svg = out.read_text()
    assert svg.startswith("<svg") and "Primary faults we can inject: 1 of 2 (50%)" in svg
    assert "1 of 2 have a primary fault" in capsys.readouterr().out
    assert cli.main(["badge", "--reports", folder, "--out", str(out), "--min-share", "0.9"]) == 1
    assert cli.main(["badge", "--reports", folder, "--out", str(out), "--min-share", "0.5"]) == 0
    assert cli.main(["badge", "--reports", str(tmp_path / "empty"), "--out", str(out)]) == 2


def _coded(folder, name, primary, faults=None):
    folder.mkdir(parents=True, exist_ok=True)
    text = f"id: {name}\ntitle: {name}\n"
    if faults is not None:
        text += f"faults: [{', '.join(faults)}]\n"
    if primary:
        text += f"primary_fault: {primary}\n"
    (folder / f"{name}.yaml").write_text(text, encoding="utf-8")


def test_badge_three_of_five_and_each_report_counted_once(tmp_path, capsys):
    reports = tmp_path / "postmortems" / "coded"
    _coded(reports, "a1", "F9", ["F9", "F15", "F16"])   # direct, three faults listed, counted once
    _coded(reports, "a2", "F1")
    _coded(reports, "a3", "F1")                          # the same fault class again, its own report
    _coded(reports, "p1", "F15")                         # approximation only
    _coded(reports, "n1", "F4")                          # not injectable
    _coded(reports, "x1", "F99")                         # not stated, not counted in the five
    out = tmp_path / "badge.svg"
    assert cli.main(["badge", "--reports", str(reports), "--out", str(out)]) == 0
    svg = out.read_text()
    assert "Primary faults we can inject: 3 of 5 (60%)" in svg and "chaos coverage" not in svg
    log = capsys.readouterr().out
    assert "read 6 coded report(s)" in log and "5 state a primary fault, 1 do not" in log
    assert "3 of 5 have a primary fault" in log and "(60.0%)" in log
    assert sorted(p.name for p in tmp_path.rglob("*") if p.is_file()) == [
        "a1.yaml", "a2.yaml", "a3.yaml", "badge.svg", "n1.yaml", "p1.yaml", "x1.yaml"]


def test_badge_zero_of_five_passes_without_a_positive_minimum(tmp_path):
    reports = tmp_path / "coded"
    for i in range(3):
        _coded(reports, f"p{i}", "F15")
    for i in range(2):
        _coded(reports, f"n{i}", "F4")
    out = tmp_path / "badge.svg"
    assert cli.main(["badge", "--reports", str(reports), "--out", str(out)]) == 0
    assert "Primary faults we can inject: 0 of 5 (0%)" in out.read_text()
    assert cli.main(["badge", "--reports", str(reports), "--out", str(out), "--min-share", "0"]) == 0
    assert cli.main(["badge", "--reports", str(reports), "--out", str(out), "--min-share", "0.01"]) == 1


def test_badge_fails_grey_when_no_report_states_a_primary_fault(tmp_path, capsys):
    reports = tmp_path / "coded"
    _coded(reports, "r1", "F99")
    _coded(reports, "r2", None, [])
    out = tmp_path / "badge.svg"
    for extra in ([], ["--min-share", "0"], ["--min-share", "0.5"]):
        assert cli.main(["badge", "--reports", str(reports), "--out", str(out)] + extra) == 2
        svg = out.read_text()
        assert "No primary faults stated" in svg and "%" not in svg and 'fill="#555"' in svg
        assert 'fill="#B42318"' not in svg and 'fill="#1F7A3D"' not in svg and 'fill="#B7791F"' not in svg
        err = capsys.readouterr().err
        assert "read 2 coded report(s)" in err and "none states a primary fault" in err
        assert "r1.yaml" in err and "r2.yaml" in err


def test_badge_minimum_is_exact(tmp_path):
    reports = tmp_path / "coded"
    for i in range(3):
        _coded(reports, f"a{i}", "F1")
    for i in range(7):
        _coded(reports, f"p{i}", "F15")
    out = tmp_path / "badge.svg"
    # 3 of 10 is exactly 0.3; a float comparison (3/10 < 0.3 * 10 / 10) must not fail it.
    assert cli.main(["badge", "--reports", str(reports), "--out", str(out), "--min-share", "0.3"]) == 0
    assert cli.main(["badge", "--reports", str(reports), "--out", str(out), "--min-share", "0.31"]) == 1
    for bad in ("1.5", "-0.1", "half", "nan"):
        with pytest.raises(SystemExit) as stop:
            cli.main(["badge", "--reports", str(reports), "--out", str(out), "--min-share", bad])
        assert stop.value.code == 2


def test_badge_percent_rounds_halves_up():
    from incident2chaos.badge import whole_percent
    assert [whole_percent(1, 8), whole_percent(3, 8), whole_percent(2, 3), whole_percent(0, 5)] == [13, 38, 67, 0]