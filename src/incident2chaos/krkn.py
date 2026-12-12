"""Krkn scenario files: one per fault class, following the author's Krkn line for that class.

The author's 20 lines (src/incident2chaos/data/krkn_mapping.json) say whether Krkn injects each
fault class directly, only by approximation, or not at all, and with which scenario. The files
follow the example scenario files of krkn-chaos/krkn at commit 4d67540 and of its website.

A Krkn scenario file holds only the keys Krkn reads (some scenario types refuse any other key),
so the link of the report, the fault class and its label go in comments at the top of each file.
"""

import json
from dataclasses import dataclass
from functools import lru_cache
from importlib import resources

NETWORK_IMAGE = "quay.io/krkn-chaos/krkn-hub-multiarch:workload-krkn-network-chaos"
HOG_IMAGE = "quay.io/krkn-chaos/krkn-hub-multiarch:workload-krkn-hog"
HIJACK_IMAGE = "quay.io/krkn-chaos/krkn-hub-multiarch:workload-krkn-service-hijacking"
HTTP_LOAD_IMAGE = "quay.io/krkn-chaos/krkn-hub-multiarch:workload-krkn-http-load"
WORKER_NODES = "node-role.kubernetes.io/worker="

LABEL_WORDS = {"A": "direct", "P": "approximation", "N": "none"}


@lru_cache(maxsize=None)
def krkn_mapping():
    """Return the author's Krkn mapping: commit, note and the 20 classes keyed by code."""
    data = json.loads(resources.files("incident2chaos.data").joinpath("krkn_mapping.json").read_text(
        encoding="utf-8"))
    return {**data, "classes": {item["code"]: item for item in data["classes"]}}


def krkn_injectability(fault):
    """Return A, P or N for a fault class under the author's Krkn lines; NS for F99 or nothing."""
    if fault in ("", "F99"):
        return "NS"
    return krkn_mapping()["classes"][fault]["krkn"]


@dataclass
class KrknScenario:
    """One Krkn scenario file: the plugin list it belongs under in Krkn's config.yaml, and its content."""

    plugin: str
    filename: str
    document: object


def _network(module, name, target, **values):
    """A network_chaos_ng entry. Pod modules select pods by label; node modules a node or the workers."""
    on_pods = module.startswith("pod_")
    entry = {
        "id": module,
        "image": NETWORK_IMAGE,
        "wait_duration": 0,
        "test_duration": target.duration_seconds,
        "label_selector": target.label if on_pods else ("" if target.node else WORKER_NODES),
        "service_account": "",
        "taints": [],
        "namespace": target.namespace if on_pods else "default",
        "instance_count": 1,
        "execution": "parallel",
        "interfaces": [],
        "target": "" if on_pods else target.node,
        "ingress": False if on_pods else True,
        "egress": True,
    }
    entry.update(values)
    return KrknScenario("network_chaos_ng_scenarios", f"{name}.yaml", [entry])


def _node(action, name, target, cloud_type, **values):
    entry = {
        "actions": [action],
        "node_name": target.node,
        "label_selector": "" if target.node else WORKER_NODES.rstrip("="),
        "instance_count": 1,
        "runs": 1,
        "timeout": 360,
        "duration": target.duration_seconds,
        "cloud_type": cloud_type,
        "kube_check": True,
    }
    entry.update(values)
    return KrknScenario("node_scenarios", f"{name}.yaml", {"node_scenarios": [entry]})


def _hog(kind, name, target, **values):
    entry = {
        "duration": target.duration_seconds,
        "workers": "",
        "hog-type": kind,
        "image": HOG_IMAGE,
        "namespace": "default",
        **values,
        "node-selector": f"kubernetes.io/hostname={target.node}" if target.node else WORKER_NODES,
        "number-of-nodes": 1,
        "taints": [],
    }
    if target.node:
        entry["node-name"] = target.node
    return KrknScenario("hog_scenarios", f"{name}.yaml", entry)


def _service_name(target):
    return target.service or next(iter(target.label_pair().values()))


def _hijack(name, target, steps_for_methods):
    plan = [{"resource": target.http_path, "steps": steps_for_methods}]
    return KrknScenario("service_hijacking_scenarios", f"{name}.yaml", {
        "service_target_port": target.port,
        "service_name": _service_name(target),
        "service_namespace": target.namespace,
        "image": HIJACK_IMAGE,
        "chaos_duration": target.duration_seconds,
        "privileged": True,
        "plan": plan,
    })


def _step(target, status, payload, mime="application/json"):
    return [{"duration": target.duration_seconds, "status": status, "mime_type": mime, "payload": payload}]


def _url(target):
    return target.url or "http://{}.{}.svc.cluster.local{}".format(_service_name(target), target.namespace,
                                                                   target.http_path)


def _http_load(name, target, rate):
    return KrknScenario("http_load_scenarios", f"{name}.yaml", [{"http_load_scenario": {
        "runs": 1,
        "number-of-pods": 2,
        "namespace": target.namespace,
        "image": HTTP_LOAD_IMAGE,
        "attacker-nodes": {},
        "targets": {"endpoints": [{"url": _url(target), "method": "GET"}]},
        "rate": rate,
        "duration": f"{target.duration_seconds}s",
        "workers": 10,
        "max_workers": 100,
        "connections": 100,
        "timeout": "10s",
        "keepalive": True,
        "http2": True,
        "insecure": False,
    }}])


def krkn(fault, name, target):
    """Return (summary, [KrknScenario]) for a fault class, or None when the author's line is 'none'."""
    if krkn_injectability(fault) == "N":
        return None
    if fault == "F1":
        return ("kill-pods: one target pod killed", [KrknScenario("pod_disruption_scenarios", f"{name}.yaml", [{
            "id": "kill-pods",
            "config": {"namespace_pattern": f"^{target.namespace}$", "label_selector": target.label,
                       "kill": 1, "krkn_pod_recovery_time": 120}}])])
    if fault == "F2":
        return (f"node_stop_start_scenario: one node stopped for {target.duration_seconds} s, then started "
                f"(cloud_type {target.cloud})", [_node("node_stop_start_scenario", name, target, target.cloud)])
    if fault == "F3":
        if target.cloud == "gcp":
            zone = target.zone or "us-central1-a"
            outage = {"cloud_type": "gcp", "duration": target.duration_seconds, "zone": zone}
            where = f"cluster nodes in zone {zone} stopped"
        else:
            outage = {"cloud_type": "aws", "duration": target.duration_seconds, "vpc_id": target.vpc_id,
                      "subnet_id": list(target.subnets)}
            where = ("network access denied for subnets " + ", ".join(target.subnets) if target.subnets
                     else "network access denied for the subnets you list (set vpc_id and subnet_id)")
        return (f"Approximation: Zone Outage, {where}; other resources in the zone keep serving",
                [KrknScenario("zone_outages_scenarios", f"{name}.yaml", {"zone_outage": outage})])
    if fault == "F5":
        return ("Node Network Chaos: 200 ms of delay on the node's traffic",
                [_network("node_network_chaos", name, target, latency="200ms")])
    if fault == "F6":
        return ("Node Network Chaos: 25 percent of the node's packets dropped",
                [_network("node_network_chaos", name, target, loss="25")])
    if fault == "F7":
        scenario = _network("node_interface_down", name, target, recovery_time=30)
        scenario.document[0].pop("ingress")
        scenario.document[0].pop("egress")
        return ("Node Interface Down: the node's default interface taken offline", [scenario])
    if fault == "F8":
        return ("Approximation: Node Network Chaos caps the node's bandwidth at 1 mbit; traffic still has to "
                "reach the cap", [_network("node_network_chaos", name, target, bandwidth="1mbit")])
    if fault == "F9":
        return ("DNS Outage: the target pods' outgoing queries on port 53 blocked",
                [_network("pod_network_filter", name, target, ports=[53], protocols=["tcp", "udp"])])
    if fault == "F10":
        return ("CPU Hog: 90 percent of the processor on one node",
                [_hog("cpu", name, target, **{"cpu-load-percentage": 90, "cpu-method": "all"})])
    if fault == "F11":
        return ("Memory Hog: 90 percent of the memory on one node",
                [_hog("memory", name, target, **{"memory-vm-bytes": "90%"})])
    if fault == "F12":
        return ("node_disk_detach_attach_scenario: the node's eligible disks taken offline, then back "
                "(direct only on bare-metal nodes that Krkn supports; set BMC_USER and BMC_PASSWORD)",
                [_node("node_disk_detach_attach_scenario", name, target, "bm")])
    if fault == "F14":
        return (f"Service Hijacking: HTTP 500 on {target.http_path} of service {_service_name(target)}",
                [_hijack(name, target, {method: _step(target, 500, '{"status": "internal server error"}')
                                        for method in ("GET", "POST")})])
    if fault == "F15":
        return (f"Approximation: Service Hijacking returns a bad configuration on {target.http_path}; clients "
                "still have to apply it",
                [_hijack(name, target, {"GET": _step(target, 200, '{"incident2chaos": "bad configuration, '
                                                                  'replace with your own"}')})])
    if fault == "F16":
        return ("Approximation: Aurora Disruption blocks the target pods' MySQL and PostgreSQL connections "
                "(ports 3306 and 5432); the database still serves other callers",
                [_network("pod_network_filter", name, target, ports=[3306, 5432], protocols=["tcp"])])
    if fault == "F17":
        return (f"Approximation: Service Hijacking returns HTTP 401 on {target.http_path}; the caller's "
                "credentials stay valid",
                [_hijack(name, target, {method: _step(target, 401, '{"status": "unauthorized"}')
                                        for method in ("GET", "POST")})])
    if fault == "F18":
        return ("Approximation: HTTP Load at 200 requests a second per attacker pod; whether a pool or quota "
                "fills depends on the service", [_http_load(name, target, "200/1s")])
    if fault == "F19":
        return (f"Approximation: Service Hijacking returns an incorrect value with HTTP 200 on {target.http_path}; "
                "the stored record stays intact",
                [_hijack(name, target, {"GET": _step(target, 200, '{"incident2chaos": "incorrect value, '
                                                                  'replace with your own"}')})])
    if fault == "F20":
        return ("Approximation: HTTP Load at 500 requests a second per attacker pod; queue buildup and retries "
                "depend on the service and its clients", [_http_load(name, target, "500/1s")])
    return None


def config_snippet(scenarios, folder="scenarios"):
    """The chaos_scenarios list of Krkn's config.yaml for these files, in their order."""
    entries = []
    for scenario in scenarios:
        path = f"{folder}/{scenario.filename}"
        if entries and scenario.plugin in entries[-1]:
            entries[-1][scenario.plugin].append(path)
        else:
            entries.append({scenario.plugin: [path]})
    return {"kraken": {"chaos_scenarios": entries}}
