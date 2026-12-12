"""End-to-end run of the Krkn output: each scenario file incident2chaos writes, run by Krkn on a kind cluster.

Usage (from the root of incident2chaos): python tools/e2e/krkn_run.py REPORT KRKN_CHECKOUT
KRKN_CHECKOUT is krkn-chaos/krkn at the commit of src/incident2chaos/data/krkn_mapping.json, with its
requirements installed. Each file runs alone through Krkn's run_kraken.py, with Krkn's own CI configuration
(CI/config/common_test_config.yaml) and its telemetry, alerts and metrics turned off. Node scenarios target the
node that runs the test pods, by name, since kind does not label its nodes as workers. A file passes when Krkn exits with code 0
and its log reports no "no targets found" (Krkn exits 0 when a selector matches nothing). Files that need a cloud or bare-metal nodes (node stop, zone outage, disk detach) and
Node Interface Down, which would cut a kind node off for good, are listed as not run.
Writes krkn-e2e-result.txt and exits 1 on any failure.
"""

import subprocess
import sys
import time
from dataclasses import replace
from pathlib import Path

import yaml

from incident2chaos.generate import experiments, krkn_files, load_report
from incident2chaos.recipes import Target

TARGET = Target(namespace="shop", label="app=my-service", service="my-service", port=80, duration_seconds=20)
NOT_ON_KIND = {"node_scenarios", "zone_outages_scenarios"}


def config_for(krkn, plugin, path):
    config = yaml.safe_load((krkn / "CI" / "config" / "common_test_config.yaml").read_text(encoding="utf-8"))
    config["kraken"]["chaos_scenarios"] = [{plugin: [str(path)]}]
    config["telemetry"]["enabled"] = False
    monitoring = config["performance_monitoring"]
    monitoring.update({"capture_metrics": False, "enable_alerts": False, "enable_metrics": False,
                       "check_critical_alerts": False})
    config["tunings"]["wait_duration"] = 1
    return config


def main(report_path, checkout):
    krkn = Path(checkout).resolve()
    out = Path("krkn-e2e").resolve()
    out.mkdir(exist_ok=True)
    report = load_report(report_path)
    node = subprocess.run(["kubectl", "-n", "shop", "get", "pods", "-l", "app=my-service", "-o",
                           "jsonpath={.items[0].spec.nodeName}"], capture_output=True, text=True, check=True).stdout
    target = replace(TARGET, node=node)
    items = experiments(report, tool="krkn", target=target, all_faults=True)
    files = krkn_files(report, items, folder=str(out))
    results = []
    for item in items:
        if not item.manifests:
            results.append((item.fault, "-", "none", "no scenario: " + item.summary[:90]))
            continue
        for scenario in item.manifests:
            path = out / scenario.filename
            path.write_text(files[scenario.filename], encoding="utf-8")
            is_interface_down = any(isinstance(e, dict) and e.get("id") == "node_interface_down"
                                    for e in (scenario.document if isinstance(scenario.document, list) else []))
            if scenario.plugin in NOT_ON_KIND or is_interface_down:
                results.append((item.fault, scenario.plugin, "not run", "needs a cloud, bare metal or a node to lose"))
                continue
            config = out / f"config-{scenario.filename}"
            config.write_text(yaml.safe_dump(config_for(krkn, scenario.plugin, path)), encoding="utf-8")
            started = time.time()
            run = subprocess.run([sys.executable, "run_kraken.py", "-c", str(config)], cwd=krkn,
                                 capture_output=True, text=True, timeout=900)
            (out / f"log-{scenario.filename}.txt").write_text(run.stdout + run.stderr, encoding="utf-8")
            empty = "no targets found" in run.stdout + run.stderr
            status = "ok" if run.returncode == 0 and not empty else "FAIL"
            results.append((item.fault, scenario.plugin, status,
                            f"exit {run.returncode} after {time.time() - started:.0f} s"
                            + ("; Krkn found no target" if empty else "")))
            subprocess.run(["kubectl", "-n", "shop", "rollout", "status", "deploy/my-service", "--timeout=180s"])
    lines = [f"{f:<4} {p:<28} {s:<8} {d}" for f, p, s, d in results]
    ran = [r for r in results if r[2] in ("ok", "FAIL")]
    failed = [r for r in results if r[2] == "FAIL"]
    lines.append(f"{len(ran)} file(s) run by Krkn, {len(failed)} failed")
    Path("krkn-e2e-result.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    return 1 if failed or not ran else 0


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(2)
    sys.exit(main(sys.argv[1], sys.argv[2]))
