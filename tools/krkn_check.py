"""Check every Krkn scenario file incident2chaos writes against Krkn's own config parsers.

Usage: python tools/krkn_check.py KRKN_CHECKOUT
KRKN_CHECKOUT is a checkout of https://github.com/krkn-chaos/krkn at the commit named in
src/incident2chaos/data/krkn_mapping.json. The hog files are also read by krkn-lib's HogConfig
when krkn-lib is installed (pip install krkn-lib; Krkn's requirements.txt names the version).

Network, pod and hog files go through the classes Krkn builds from them. For node, zone,
service hijacking and HTTP load files the script checks the keys those plugins read by index,
since their plugins need a cluster to run. Exit code 0 when every file passes.
"""

import importlib.util
import sys
from pathlib import Path

import yaml

from incident2chaos.generate import Report, experiments
from incident2chaos.recipes import Target

REQUIRED = {  # keys each plugin reads with [] at the pinned commit
    "node_scenarios": ["actions", "cloud_type"],
    "zone_outages_scenarios": ["cloud_type", "duration"],
    "service_hijacking_scenarios": ["service_name", "service_namespace", "plan", "image", "service_target_port",
                                    "chaos_duration"],
    "http_load_scenarios": ["targets", "rate", "duration"],
}


def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main(checkout):
    root = Path(checkout) / "krkn" / "scenario_plugins"
    ng = _load(root / "network_chaos_ng" / "models.py", "ng_models")
    pods = _load(root / "pod_disruption" / "models" / "models.py", "pod_models")
    classes = {"node_network_chaos": ng.NetworkChaosConfig, "pod_network_filter": ng.NetworkFilterConfig,
               "node_network_filter": ng.NetworkFilterConfig, "node_interface_down": ng.InterfaceDownConfig}
    try:
        from krkn_lib.models.krkn import HogConfig
    except ImportError:
        HogConfig = None
    report = Report.from_mapping({"id": "check", "title": "check", "url": "https://example.com/r",
                                  "faults": [f"F{i}" for i in range(1, 21)]})
    failures = 0
    checked = 0
    for cloud in ("aws", "gcp"):
        target = Target(namespace="shop", label="app=checkout", cloud=cloud, vpc_id="vpc-1", subnets=("subnet-1",))
        for item in experiments(report, tool="krkn", target=target, all_faults=True):
            for scenario in item.manifests:
                doc = yaml.safe_load(yaml.safe_dump(scenario.document))
                problems = []
                if scenario.plugin == "network_chaos_ng_scenarios":
                    for entry in doc:
                        problems += classes[entry["id"]](**entry).validate()
                elif scenario.plugin == "pod_disruption_scenarios":
                    for entry in doc:
                        pods.InputParams(entry["config"])
                elif scenario.plugin == "hog_scenarios":
                    if HogConfig is not None:
                        HogConfig.from_yaml_dict(doc)
                    elif "hog-type" not in doc or "node-selector" not in doc:
                        problems.append("hog-type or node-selector missing")
                else:
                    entries = {"node_scenarios": lambda d: d["node_scenarios"],
                               "zone_outages_scenarios": lambda d: [d["zone_outage"]],
                               "service_hijacking_scenarios": lambda d: [d],
                               "http_load_scenarios": lambda d: [e["http_load_scenario"] for e in d]}[scenario.plugin](doc)
                    for entry in entries:
                        problems += [f"missing {k}" for k in REQUIRED[scenario.plugin] if k not in entry]
                        if scenario.plugin == "zone_outages_scenarios":
                            need = ["zone"] if entry["cloud_type"] == "gcp" else ["vpc_id", "subnet_id"]
                            problems += [f"missing {k}" for k in need if k not in entry]
                checked += 1
                status = "ok" if not problems else "FAIL " + "; ".join(problems)
                failures += bool(problems)
                print(f"{cloud} {item.fault:<4} {scenario.plugin:<28} {status}")
    print(f"{checked} file(s) checked, {failures} failed; HogConfig {'used' if HogConfig else 'not installed'}")
    return 1 if failures else 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(2)
    sys.exit(main(sys.argv[1]))
