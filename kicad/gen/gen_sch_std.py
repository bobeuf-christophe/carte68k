# -*- coding: utf-8 -*-
"""Schéma KiCad 7 câblé avec les symboles de la bibliothèque standard KiCad.

Usage : python3 gen_sch_std.py <module netlist> <dossier> <projet>
  ex.   python3 gen_sch_std.py netlist_cms ../../kicad_cms carte68k_cms

- portes logiques dessinées (une unité par porte : 74LS32 A, B, C, D + unité d'alimentation),
  74xx, mémoires, 68000, oscillateurs, connecteurs : symboles standard de KiCad ;
- symboles du projet seulement sans équivalent standard (DS1813, flash en TSOP-32) ;
- même câblage que gen_sch_wired.py : un fil par broche jusqu'à la ligne de son signal,
  bus en faisceaux de lignes parallèles, étiquettes globales entre feuilles.
"""
import importlib
import json
import os
import sys
import uuid

MOD, ODIR, PROJ = sys.argv[1], sys.argv[2], sys.argv[3]
NL = importlib.import_module(MOD)
sys.argv = [sys.argv[0], MOD, ODIR, PROJ]
import gen_sch as GS          # noqa: E402  symboles du projet
import gen_sch_wired as GW    # noqa: E402  ordre des signaux, format
import kisym                  # noqa: E402
import symmap                 # noqa: E402

G, COL, TRACK = 2.54, 1.27, 2.54
MAXW = 1130.0                 # largeur utile maxi d'une feuille A0
q, fmt, snap = GS.q, GS.fmt, GW.snap

SHEETS = [
    ("processeur", "Processeur, horloge 8 MHz, reset", ("cpu",)),
    ("memoire", "ROM et RAM du programme", ("mem",)),
    ("decodage", "Decodage d'adresses et logique de colle", ("glue",)),
    ("entrees_sorties", "Entrees / sorties : LED et interrupteurs", ("io",)),
    ("video_timing", "Video : horloge pixel, compteurs, PROM de timing", ("vid_t",)),
    ("video_memoire", "Video : multiplexeurs d'adresse, memoire video", ("vid_m",)),
    ("sortie_vga", "Sortie VGA", ("out",)),
    ("alimentation", "Alimentation et decouplage", ("pwr", "dec")),
]


def u():
    return str(uuid.uuid4())


_syms = {}


def libsym(c):
    t = c["sym"]
    if t not in _syms:
        m = symmap.STD.get(t)
        if m:
            flat = kisym.flatten(*m)
        else:
            flat = kisym.parse(GS.Sym(t, NL.PIN_NAMES[t]).lib())
        _syms[t] = kisym.LibSym(flat)
    return _syms[t]


def elements(c):
    """Une entrée par unité du symbole : (unité, broches visibles {num: (x, y, angle)})."""
    L = libsym(c)
    nets = {str(k): v for k, v in c["nets"].items()}
    lib_pins = set(L.pins)
    for p, n in nets.items():
        assert p in lib_pins or n == "NC", (c["ref"], p, n, L.lib_id)
    out = []
    for unit in L.units:
        vis = {}
        for num, (un, x, y, a, hidden, name, typ) in L.unit_pins(unit).items():
            net = nets.get(num, "NC")
            if hidden:
                twin = [m for m, p in L.pins.items() if not p[4] and abs(p[1] - x) < 1e-6 and abs(p[2] - y) < 1e-6]
                assert net == "NC" or (twin and all(nets.get(t) == net for t in twin)), (c["ref"], num, net)
                continue
            vis[num] = (x, y, a)
        out.append((unit, vis))
    return out


def instance(c, unit, L, cx, cy, top_y, bot_y, root, sheet_uuid, sym_uuid, pins):
    flag = "no" if c.get("virtual") else "yes"
    pl = " ".join('(pin %s (uuid %s))' % (q(n), u()) for n in sorted(pins))
    return ('(symbol (lib_id %s) (at %s %s 0) (unit %d) (in_bom %s) (on_board %s) (dnp no) (uuid %s)\n'
            '    (property "Reference" %s (at %s %s 0) (effects (font (size 1.27 1.27)) (justify left)))\n'
            '    (property "Value" %s (at %s %s 0) (effects (font (size 1.27 1.27)) (justify left)))\n'
            '    (property "Footprint" %s (at %s %s 0) (effects (font (size 1.27 1.27)) hide))\n'
            '    (property "Datasheet" "~" (at %s %s 0) (effects (font (size 1.27 1.27)) hide))\n'
            '    %s\n'
            '    (instances (project %s (path "/%s/%s" (reference %s) (unit %d)))))'
            % (q(L.lib_id), fmt(cx), fmt(cy), unit, flag, flag, sym_uuid,
               q(c["ref"]), fmt(cx + L.bbox(unit)[0]), fmt(top_y),
               q(c["value"]), fmt(cx + L.bbox(unit)[0]), fmt(bot_y),
               q(c["fp"]), fmt(cx), fmt(cy), fmt(cx), fmt(cy),
               pl, q(PROJ), root, sheet_uuid, q(c["ref"]), unit))


def layout(comps):
    """Coupe la liste en feuilles d'une seule rangée de largeur <= MAXW."""
    parts, cur, w = [], [], 0.0
    for c in comps:
        L = libsym(c)
        cw = 0.0
        for unit, vis in elements(c):
            cw += cell_width(L, unit, vis)
        if cur and w + cw > MAXW - 60:
            parts.append(cur)
            cur, w = [], 0.0
        cur.append(c)
        w += cw
    if cur:
        parts.append(cur)
    return parts


def sides(vis):
    s = {"L": [], "R": [], "T": [], "B": []}
    for num, (x, y, a) in vis.items():
        s[{0: "L", 180: "R", 270: "T", 90: "B"}[a]].append(num)
    return s


def cell_width(L, unit, vis):
    s = sides(vis)
    x0, _, x1, _ = L.bbox(unit)
    return (len(s["L"]) + 1) * COL + (x1 - x0) + (len(s["R"]) + len(s["T"]) + 2) * COL + 7.62


def build_sheet(comps, title, root, sheet_uuid, count):
    names = sorted({n for c in comps for n in c["nets"].values() if n != "NC"}, key=GW.natkey)
    label_w = max(GS.text_len(n) for n in names) * 1.27 + 8
    x0 = snap(15 + label_w, G)
    x = x0 + 5.08
    placed = []
    max_top_pins = 0
    for c in comps:
        L = libsym(c)
        for unit, vis in elements(c):
            max_top_pins = max(max_top_pins, len(sides(vis)["T"]))
    top = 30.0 + max_top_pins * COL
    bottom = top
    for c in comps:
        L = libsym(c)
        for unit, vis in elements(c):
            s = sides(vis)
            bx0, by0, bx1, by1 = L.bbox(unit)
            cx = snap(x + (len(s["L"]) + 1) * COL - bx0, G)
            cy = snap(top + 6 + by1, G)
            placed.append((c, unit, vis, cx, cy))
            x += cell_width(L, unit, vis)
            bottom = max(bottom, cy - by0)
    width = x + 10
    chan0 = snap(bottom + 10, G)
    track_y = {n: chan0 + i * TRACK for i, n in enumerate(names)}
    height = chan0 + len(names) * TRACK + 15
    paper, pw, ph = GW.paper_for(width, height)

    items, taps, sym_uuid = [], {n: [] for n in names}, {}
    for c, unit, vis, cx, cy in placed:
        L = libsym(c)
        s = sides(vis)
        bx0, by0, bx1, by1 = L.bbox(unit)
        su = sym_uuid.setdefault((c["ref"], unit), u())
        if unit == L.units[0]:
            c["uuid"] = su
        nT = len(s["T"])
        items.append(instance(c, unit, L, cx, cy, cy - by1 - nT * COL - 2.0, cy - by0 + 3.0,
                              root, sheet_uuid, su, L.unit_pins(unit)))
        nets = {str(k): v for k, v in c["nets"].items()}

        def absxy(num):
            px, py, _ = vis[num]
            return cx + px, cy - py

        right_x = cx + bx1
        for side in ("L", "R"):
            order = sorted(s[side], key=lambda n: absxy(n)[1])         # de haut en bas
            n = len(order)
            for i, num in enumerate(order):
                ax, ay = absxy(num)
                net = nets.get(num, "NC")
                if net == "NC":
                    items.append("(no_connect (at %s %s) (uuid %s))" % (fmt(ax), fmt(ay), u()))
                    continue
                k = n - i
                col = ax - k * COL if side == "L" else ax + k * COL
                items += [GW.wire(ax, ay, col, ay), GW.wire(col, ay, col, track_y[net])]
                taps[net].append(col)
        tops = sorted(s["T"], key=lambda n: absxy(n)[0])                 # de gauche à droite
        if tops:
            yref = min(absxy(n)[1] for n in tops)
            for i, num in enumerate(tops):
                ax, ay = absxy(num)
                net = nets.get(num, "NC")
                if net == "NC":
                    items.append("(no_connect (at %s %s) (uuid %s))" % (fmt(ax), fmt(ay), u()))
                    continue
                yr = yref - (nT - i) * COL
                col = right_x + (len(s["R"]) + 1 + nT - i) * COL
                items += [GW.wire(ax, ay, ax, yr), GW.wire(ax, yr, col, yr), GW.wire(col, yr, col, track_y[net])]
                taps[net].append(col)
        for num in s["B"]:
            ax, ay = absxy(num)
            net = nets.get(num, "NC")
            if net == "NC":
                items.append("(no_connect (at %s %s) (uuid %s))" % (fmt(ax), fmt(ay), u()))
                continue
            items.append(GW.wire(ax, ay, ax, track_y[net]))
            taps[net].append(ax)

    for net in names:
        ty = track_y[net]
        xs = sorted(set(taps[net]))
        assert len(xs) == len(taps[net]), ("deux piquages au même x", net)
        pts = [x0] + xs
        for a, b in zip(pts, pts[1:]):
            items.append(GW.wire(a, ty, b, ty))
        for tx in xs[:-1]:
            items.append("(junction (at %s %s) (diameter 0) (color 0 0 0 0) (uuid %s))" % (fmt(tx), fmt(ty), u()))
        if count[net] > 1 or net in ("VCC", "GND"):
            items.append('(global_label %s (shape bidirectional) (at %s %s 180) (fields_autoplaced) '
                         '(effects (font (size 1.27 1.27)) (justify right)) (uuid %s) '
                         '(property "Intersheetrefs" "${INTERSHEET_REFS}" (at 0 0 0) '
                         '(effects (font (size 1.27 1.27)) hide)))' % (q(net), fmt(x0), fmt(ty), u()))
        else:
            items.append('(label %s (at %s %s 180) (effects (font (size 1.27 1.27)) (justify right bottom)) (uuid %s))'
                         % (q(net), fmt(x0), fmt(ty), u()))
    items.append('(text %s (at 15 18 0) (effects (font (size 4 4) (thickness 0.8) bold) (justify left bottom)) (uuid %s))'
                 % (q(title), u()))
    items.append('(text "Signaux : une ligne par signal, les bus forment des faisceaux" (at 15 %s 0) '
                 '(effects (font (size 2 2) (thickness 0.4)) (justify left bottom)) (uuid %s))' % (fmt(chan0 - 4), u()))

    used = sorted({libsym(c).lib_id for c in comps})
    flat = {libsym(c).lib_id: libsym(c).flat for c in comps}
    out = ['(kicad_sch (version 20230121) (generator eeschema)', '  (uuid %s)' % u(), '  (paper "%s")' % paper,
           '  (title_block (title %s) (date "2026-12-31") (rev "0.3"))' % q(title), '  (lib_symbols']
    out += ["    " + kisym.dump(flat[i]) for i in used]
    out.append("  )")
    out += ["  " + i for i in items]
    out.append(")")
    return "\n".join(out) + "\n", paper, width, height


def main():
    root = u()
    comps = list(NL.COMPONENTS)
    by_group = {}
    for c in comps:
        by_group.setdefault(GW.group_of(c), []).append(c)
    sheets = []
    for fname, title, gs in SHEETS:
        cs = [c for g in gs for c in by_group.get(g, [])]
        if not cs:
            continue
        parts = layout(cs)
        for i, part in enumerate(parts):
            suffix = "" if len(parts) == 1 else "_%d" % (i + 1)
            t = title if len(parts) == 1 else "%s (%d/%d)" % (title, i + 1, len(parts))
            sheets.append((fname + suffix, t, part))
    placed = {c["ref"] for _, _, p in sheets for c in p}
    assert placed == {c["ref"] for c in comps}
    where = {}
    for fname, _, part in sheets:
        for c in part:
            for n in c["nets"].values():
                if n != "NC":
                    where.setdefault(n, set()).add(fname)
    count = {n: len(s) for n, s in where.items()}

    for f in os.listdir(ODIR):          # anciennes feuilles
        if f.endswith(".kicad_sch") and f != PROJ + ".kicad_sch":
            os.remove(os.path.join(ODIR, f))
    paths, blocks = {}, []
    for i, (fname, title, part) in enumerate(sheets):
        su = u()
        text, paper, w, h = build_sheet(part, title, root, su, count)
        open(os.path.join(ODIR, fname + ".kicad_sch"), "w", encoding="utf-8").write(text)
        for c in part:
            paths[c["ref"]] = "/%s/%s" % (su, c["uuid"])
        bx, by = 25 + (i % 3) * 125, 45 + (i // 3) * 55
        blocks.append(
            '(sheet (at %d %d) (size 110 35) (fields_autoplaced) (stroke (width 0.1524) (type solid)) '
            '(fill (color 0 0 0 0.0000)) (uuid %s)\n'
            '    (property "Sheetname" %s (at %d %s 0) (effects (font (size 2 2)) (justify left bottom)))\n'
            '    (property "Sheetfile" %s (at %d %d 0) (effects (font (size 1.27 1.27)) (justify left top)))\n'
            '    (instances (project %s (path "/%s" (page "%d")))))'
            % (bx, by, su, q(title), bx, fmt(by - 0.7), q(fname + ".kicad_sch"), bx, by + 36, q(PROJ), root, i + 2))
        print("feuille %-20s %-3s %5.0f x %4.0f mm, %2d composants" % (fname, paper, w, h, len(part)))
    rt = ['(kicad_sch (version 20230121) (generator eeschema)', '  (uuid %s)' % root, '  (paper "A3")',
          '  (title_block (title "Carte d\'etude 68000 + VGA TTL") (date "2026-12-31") (rev "0.3")'
          ' (comment 1 "Symboles de la bibliotheque standard KiCad, schema cable genere depuis kicad/gen"))',
          '  (lib_symbols)',
          '  (text "Carte d\'etude 68000 + VGA TTL : double-cliquer sur une feuille pour l\'ouvrir" (at 25 30 0) '
          '(effects (font (size 4 4) (thickness 0.8) bold) (justify left bottom)) (uuid %s))' % u()]
    rt += ["  " + b for b in blocks]
    rt += ['  (sheet_instances (path "/" (page "1")))', ")"]
    open(os.path.join(ODIR, PROJ + ".kicad_sch"), "w", encoding="utf-8").write("\n".join(rt) + "\n")
    json.dump(paths, open(os.path.join(ODIR, ".sym_paths.json"), "w"))
    # bibliothèque du projet : seulement les symboles sans équivalent standard
    custom = sorted({c["sym"] for c in comps if not symmap.STD.get(c["sym"])})
    lib = ['(kicad_symbol_lib (version 20220914) (generator kicad_symbol_editor)']
    for name in custom:
        lib.append("  " + GS.Sym(name, NL.PIN_NAMES[name]).lib().replace(q("carte68k:" + name), q(name), 1))
    lib.append(")")
    open(os.path.join(ODIR, "carte68k.kicad_sym"), "w", encoding="utf-8").write("\n".join(lib) + "\n")


if __name__ == "__main__":
    main()
