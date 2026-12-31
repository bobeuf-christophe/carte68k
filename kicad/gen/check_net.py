import re, sys, importlib
NL = importlib.import_module(sys.argv[2] if len(sys.argv) > 2 else "netlist")
t = open(sys.argv[1], encoding="utf-8").read()
got = {}
for m in re.finditer(r'\(net \(code "?\d+"?\) \(name "((?:[^"\\]|\\.)*)"\)(.*?)\)\s*(?=\(net |\)\s*\)\s*$)', t, re.S):
    name = m.group(1).split("/")[-1].replace("{slash}", "/")
    nodes = set(re.findall(r'\(node \(ref "([^"]+)"\) \(pin "([^"]+)"\)', m.group(2)))
    if name.startswith("unconnected-") or name.startswith("Net-("):
        continue
    nodes = {n for n in nodes if not n[0].startswith("#")}
    got[name] = nodes
want = {n: set(v) for n, v in NL.nets().items()}
bad = 0
for n in sorted(set(want) | set(got)):
    if want.get(n) != got.get(n):
        bad += 1
        print("DIFF", n, "voulu-seul:", sorted(want.get(n, set()) - got.get(n, set()))[:6],
              "kicad-seul:", sorted(got.get(n, set()) - want.get(n, set()))[:6])
print("nets voulus", len(want), "nets kicad", len(got), "differences", bad)
