"""tools/all_faults_coverage.py: the comparison of Section 4.6 of the paper. On the nonpilot reports that state a primary
fault, how many have a direct match (A) for at least one recorded fault class, and how many for every recorded
fault class; and the reports with a directly injectable error response (F14) recorded beside an approximation-only
dependency failure (F16) or overload or retry storm (F20). Reads the dataset files only and prints the counts as JSON.
Usage: python3 -I tools/all_faults_coverage.py dataset"""
import csv, json, math, sys, collections
D = sys.argv[1]
rows = list(csv.DictReader(open(D + "/corpus.csv", encoding="utf-8")))
fc = {f["code"]: f for f in json.load(open(D + "/fault_classes.json", encoding="utf-8"))}
inj = lambda c: fc[c]["injectability"]["default"]
def wil(k, n, z=1.959964):
    p = k / n; d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d; h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [round(100 * p, 1), round(100 * (c - h), 1), round(100 * (c + h), 1)]
st = [r for r in rows if r["in_scope"] == "yes" and r["fault_primary"] not in ("", "F99")]
pil = [r for r in st if r["corpus_no"].startswith("P")]
npst = [r for r in st if not r["corpus_no"].startswith("P")]
fl = lambda r: [x for x in r["faults"].split(";") if x] or [r["fault_primary"]]
for r in npst:
    assert fl(r)[0] == r["fault_primary"], r["corpus_no"]
out = {}
out["stated"] = len(st); out["pilot_stated"] = len(pil); out["nopilot_stated"] = len(npst)
out["pilot_primary_A"] = sum(inj(r["fault_primary"]) == "A" for r in pil)
out["pilot_any_A"] = sum(any(inj(x) == "A" for x in fl(r)) for r in pil)
out["nopilot_primary_A"] = sum(inj(r["fault_primary"]) == "A" for r in npst)
anyA = [r for r in npst if any(inj(x) == "A" for x in fl(r))]
allA = [r for r in npst if all(inj(x) == "A" for x in fl(r))]
out["nopilot_any_A"] = [len(anyA), len(npst)] + wil(len(anyA), len(npst))
out["nopilot_all_A"] = [len(allA), len(npst)] + wil(len(allA), len(npst))
multi = [r for r in npst if len(fl(r)) > 1]
out["nopilot_multi"] = len(multi)
out["multi_all_A"] = sum(all(inj(x) == "A" for x in fl(r)) for r in multi)
out["single_all_A"] = sum(all(inj(x) == "A" for x in fl(r)) for r in npst if len(fl(r)) == 1)
# primary A but some other recorded class not A
gap = [r for r in npst if inj(r["fault_primary"]) == "A" and not all(inj(x) == "A" for x in fl(r))]
out["primary_A_not_all_A"] = len(gap)
out["gap_classes"] = collections.Counter(x for r in gap for x in fl(r) if inj(x) != "A").most_common()
e = [r for r in npst if "F14" in fl(r) and ({"F16", "F20"} & set(fl(r)))]
out["F14_with_F16_or_F20"] = len(e)
out["F14_with_F16_or_F20_primary"] = dict(collections.Counter(r["fault_primary"] for r in e))
out["F14_primary_with_F16_or_F20"] = sum(r["fault_primary"] == "F14" for r in e)
print(json.dumps(out, indent=1))
