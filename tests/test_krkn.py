"""The Krkn output: the author's 20 Krkn lines, the scenario files written from them, and Krkn's coverage."""

import re
from pathlib import Path

import pytest
import yaml

from incident2chaos import cli
from incident2chaos.codebook import fault_classes
from incident2chaos.coverage import measure
from incident2chaos.generate import Report, experiments, krkn_files, render
from incident2chaos.krkn import krkn_injectability, krkn_mapping
from incident2chaos.recipes import Target

ROOT = Path(__file__).resolve().parents[1]
FAULTS = [f"F{i}" for i in range(1, 21)]
TARGET = Target(namespace="shop", label="app=checkout", node="", port=8080)
REPORT = Report.from_mapping({"id": "every-class", "title": "Every class", "url": "https://example.com/report",
                              "faults": FAULTS})

# The fields Krkn builds its network_chaos_ng configs from at commit 4d67540
# (krkn/scenario_plugins/network_chaos_ng/models.py); Krkn passes the file's keys as keyword arguments,
# so a key outside these stops the scenario.
NETWORK_BASE = {"id", "image", "wait_duration", "test_duration", "label_selector", "service_account", "taints",
                "namespace", "instance_count", "execution", "interfaces", "target", "ingress", "egress"}
NETWORK_FIELDS = {
    "pod_network_filter": NETWORK_BASE | {"ports", "protocols"},
    "node_network_chaos": NETWORK_BASE | {"latency", "loss", "bandwidth", "force"},
    "node_interface_down": NETWORK_BASE | {"recovery_time"},
}
REQUIRED_NETWORK = NETWORK_BASE - {"ingress", "egress"}


def test_the_author_lines_are_20_with_10_direct_8_approximation_2_none():
    mapping = krkn_mapping()
    assert list(mapping["classes"]) == FAULTS
    assert mapping["krkn_commit"].startswith("4d67540")
    labels = [mapping["classes"][f]["label"] for f in FAULTS]
    assert (labels.count("direct"), labels.count("approximation"), labels.count("none")) == (10, 8, 2)
    for code, line in mapping["classes"].items():
        match = re.match(rf"{code} .+? \((direct|approximation|none)(?: at commit 4d67540)?\) – .+\.$",
                         line["author_line"])
        assert match and match.group(1) == line["label"], code
        assert line["krkn"] == {"direct": "A", "approximation": "P", "none": "N"}[line["label"]]
    assert [f for f in FAULTS if krkn_injectability(f) == "N"] == ["F4", "F13"]
    assert mapping["classes"]["F12"]["condition"].startswith("Direct only on bare-metal nodes")
    assert mapping["classes"]["F3"]["author_note"].startswith("No. Codebook v3 counts F3 only")


@pytest.mark.parametrize("fault", FAULTS)
def test_each_class_follows_its_krkn_line(fault):
    (item,) = experiments(Report.from_mapping({"id": "r1", "primary_fault": fault}), tool="krkn", target=TARGET)
    assert item.injectability == krkn_injectability(fault)
    if item.injectability == "N":
        assert item.manifests == []
        assert krkn_mapping()["classes"][fault]["author_line"] in item.summary
        return
    assert item.manifests
    if item.injectability == "P":
        assert item.summary.startswith("Approximation")
    for scenario in item.manifests:
        assert scenario.filename == f"i2c-{fault.lower()}-r1.yaml"
        assert yaml.safe_load(yaml.safe_dump(scenario.document)) == scenario.document


def test_network_files_hold_only_the_keys_krkn_reads():
    items = experiments(REPORT, tool="krkn", target=TARGET, all_faults=True)
    seen = set()
    for item in items:
        for scenario in item.manifests:
            if scenario.plugin != "network_chaos_ng_scenarios":
                continue
            for entry in scenario.document:
                seen.add(entry["id"])
                assert set(entry) <= NETWORK_FIELDS[entry["id"]], (item.fault, set(entry) - NETWORK_FIELDS[entry["id"]])
                assert REQUIRED_NETWORK <= set(entry), item.fault
                assert entry["target"] or entry["label_selector"]
                assert entry["execution"] in ("serial", "parallel")
                if entry.get("loss") is not None:
                    assert isinstance(entry["loss"], str) and entry["loss"].isdigit()
    assert seen == set(NETWORK_FIELDS)


def test_pod_scenarios_select_the_target_pods():
    by_fault = {i.fault: i for i in experiments(REPORT, tool="krkn", target=TARGET, all_faults=True)}
    (kill,) = by_fault["F1"].manifests[0].document
    assert kill["id"] == "kill-pods"
    assert kill["config"]["label_selector"] == "app=checkout" and kill["config"]["namespace_pattern"] == "^shop$"
    (dns,) = by_fault["F9"].manifests[0].document
    assert (dns["ports"], dns["protocols"], dns["egress"], dns["ingress"]) == ([53], ["tcp", "udp"], True, False)
    (aurora,) = by_fault["F16"].manifests[0].document
    assert (aurora["ports"], aurora["protocols"], aurora["namespace"]) == ([3306, 5432], ["tcp"], "shop")
    hijack = by_fault["F14"].manifests[0].document
    assert hijack["service_name"] == "checkout" and hijack["service_target_port"] == 8080
    assert {s["status"] for steps in hijack["plan"][0]["steps"].values() for s in steps} == {500}
    assert by_fault["F17"].manifests[0].document["plan"][0]["steps"]["GET"][0]["status"] == 401


def test_zone_outage_follows_the_cloud():
    report = Report.from_mapping({"id": "z", "primary_fault": "F3"})
    (aws,) = experiments(report, tool="krkn", target=Target(vpc_id="vpc-1", subnets=("subnet-a", "subnet-b")))
    assert aws.manifests[0].document == {"zone_outage": {"cloud_type": "aws", "duration": 60, "vpc_id": "vpc-1",
                                                         "subnet_id": ["subnet-a", "subnet-b"]}}
    (gcp,) = experiments(report, tool="krkn", target=Target(cloud="gcp", zone="europe-west1-b"))
    assert gcp.manifests[0].document == {"zone_outage": {"cloud_type": "gcp", "duration": 60,
                                                         "zone": "europe-west1-b"}}
    assert aws.summary.startswith("Approximation") and gcp.summary.startswith("Approximation")


def test_storage_fault_carries_the_bare_metal_condition():
    (item,) = experiments(Report.from_mapping({"id": "s", "primary_fault": "F12"}), tool="krkn", target=TARGET)
    (entry,) = item.manifests[0].document["node_scenarios"]
    assert entry["actions"] == ["node_disk_detach_attach_scenario"] and entry["cloud_type"] == "bm"
    assert "bare-metal" in item.summary
    assert "# condition: Direct only on bare-metal nodes" in krkn_files(
        Report.from_mapping({"id": "s", "primary_fault": "F12"}), [item])["i2c-f12-s.yaml"]


def test_rendered_stream_and_files_carry_the_report_link_and_the_author_line():
    items = experiments(REPORT, tool="krkn", target=TARGET, all_faults=True)
    text = render(REPORT, items, "krkn")
    docs = [d for d in yaml.safe_load_all(text) if d is not None]
    assert len(docs) == 18 + 1  # 18 classes with a scenario file, then the config entries
    assert "kraken" in docs[-1]
    assert "# link: https://example.com/report" in text
    files = krkn_files(REPORT, items)
    assert len(files) == 19 and "krkn-config.yaml" in files
    for name, body in files.items():
        if name == "krkn-config.yaml":
            continue
        assert "# link: https://example.com/report" in body
        assert "# Krkn: " in body and "the author's line: F" in body
        assert yaml.safe_load(body) is not None
    listed = [p for entry in yaml.safe_load(files["krkn-config.yaml"])["kraken"]["chaos_scenarios"]
              for paths in entry.values() for p in paths]
    assert sorted(listed) == sorted(f"scenarios/{n}" for n in files if n != "krkn-config.yaml")


def test_cli_writes_one_file_per_scenario(tmp_path, capsys):
    out = tmp_path / "krkn"
    example = str(ROOT / "examples" / "azure-storage-2024-11-13.yaml")
    assert cli.main(["generate", "--report", example, "--tool", "krkn", "--all-faults", "--namespace", "shop",
                     "--label", "app=checkout", "--out-dir", str(out)]) == 0
    assert "wrote 4 Krkn scenario file(s) and krkn-config.yaml" in capsys.readouterr().out
    assert sorted(p.name for p in out.iterdir()) == sorted(
        [f"i2c-{f}-azure-psm0-bq8.yaml" for f in ("f9", "f14", "f15", "f16")] + ["krkn-config.yaml"])
    assert cli.main(["generate", "--report", example, "--tool", "chaos-mesh", "--out-dir", str(out)]) == 2
    assert cli.main(["faults", "--tool", "krkn"]) == 0
    printed = capsys.readouterr().out
    for line in krkn_mapping()["classes"].values():
        assert line["author_line"] in printed


def test_krkn_coverage_of_the_corpus():
    result, mismatches = measure(tool="krkn")
    assert mismatches == []
    (overall,) = result
    assert (overall["stated"], overall["A"], overall["P"], overall["N"], overall["not_stated"]) == (429, 183, 244, 2, 7)
    assert round(100 * overall["A_share"], 1) == 42.7
    assert (round(100 * overall["A_low"], 1), round(100 * overall["A_high"], 1)) == (38.1, 47.4)
    assert overall["any_fault_A"] == 361
    # Against Chaos Mesh and LitmusChaos (199 of 429) the difference is F19 alone: 16 primary faults that
    # Krkn only approximates. F13, which Krkn cannot inject, is no report's primary fault.
    chaos_tools, _ = measure()
    assert chaos_tools[0]["A"] - overall["A"] == 16
    by_source = {r["group"]: (r["A"], r["stated"]) for r in measure(by="source", tool="krkn")[0]}
    assert by_source == {"GitHub availability report": (65, 177), "Google Cloud incident report": (83, 172),
                         "Microsoft Azure PIR": (35, 80)}


def test_krkn_mapping_names_the_codebook_classes_in_order():
    assert list(krkn_mapping()["classes"]) == list(fault_classes())
