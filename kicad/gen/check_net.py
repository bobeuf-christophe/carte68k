import re, sys, netlist as NL
t = open(sys.argv[1], encoding="utf-8").read()
got = {}
for m in re.finditer(r'\(net \(code "?\d+"?\) \(name "((?:[^"\\]|\\.)*)"\)(.*?)\)\s*(?=\(net |\)\s*\)\s*$)', t, re.S):
    name = m.group(1).lstrip("/").replace("{slash}", "/")
    nodes = set(re.findall(r'\(node \(ref "([^"]+)"\) \(pin "([^"]+)"\)', m.group(2)))
    if name.startswith("unconnected-") or name.startswith("Net-("):
        continue
    got[name] = nodes
want = {n: set(v) for n, v in NL.nets().items()}
bad = 0
for n in sorted(set(want) | set(got)):
    if want.get(n) != got.get(n):
        bad += 1
        print("DIFF", n, "voulu-seul:", sorted(want.get(n, set()) - got.get(n, set()))[:6],
              "kicad-seul:", sorted(got.get(n, set()) - want.get(n, set()))[:6])
print("nets voulus", len(want), "nets kicad", len(got), "differences", bad)
