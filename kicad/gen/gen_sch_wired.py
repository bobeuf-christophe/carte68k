# -*- coding: utf-8 -*-
"""Schéma KiCad 7 câblé : chaque broche est reliée par un fil, pas seulement par une étiquette.

Usage : python3 gen_sch_wired.py netlist_cms ../../kicad_cms carte68k_cms

Principe de dessin, sur chaque feuille :
- les composants sont sur une rangée ;
- chaque broche part horizontalement vers une colonne qui lui est propre, puis descend
  dans le canal sous la rangée ;
- chaque signal a sa ligne horizontale dans le canal, qui commence à la marge gauche
  (où son nom est écrit) et rejoint toutes ses broches, avec un point de jonction ;
- les signaux de même famille (A, D, VA, MA, VD, T...) sont rangés côte à côte : les bus
  apparaissent comme des faisceaux de lignes parallèles ;
- un signal présent sur plusieurs feuilles porte une étiquette globale à la marge gauche.
Toutes les liaisons se font bout à bout : un fil ne touche jamais l'intérieur d'un autre.
"""
import importlib
import json
import os
import re
import sys
import uuid

MOD, ODIR, PROJ = sys.argv[1], sys.argv[2], sys.argv[3]
NL = importlib.import_module(MOD)
sys.argv = [sys.argv[0], MOD, os.path.join(ODIR, PROJ + ".kicad_sch")]
import gen_sch as GS  # noqa: E402  (réutilise la géométrie des symboles)

G = 2.54
COL = 1.27          # pas des colonnes de fils
TRACK = 2.54        # pas des lignes du canal
LIB = "carte68k"

SHEETS = [
    ("cpu_memoire", "Processeur, horloge, reset, ROM et RAM", ("cpu", "mem")),
    ("decodage_es", "Decodage d'adresses, logique de colle, entrees/sorties", ("glue", "io")),
    ("video_timing", "Video : horloges, compteurs, PROM de timing", ("vid_t",)),
    ("video_memoire", "Video : multiplexeurs, memoire video, sortie VGA", ("vid_m", "out")),
    ("alimentation", "Alimentation et decouplage", ("pwr", "dec")),
]
VID_TIMING = {"X2", "U13", "U14", "U15", "U16", "U17", "U18", "U19", "U20"}


def u():
    return str(uuid.uuid4())


q, fmt = GS.q, GS.fmt


def group_of(c):
    if c["group"] == "vid":
        return "vid_t" if c["ref"] in VID_TIMING else "vid_m"
    return c["group"]


def natkey(n):
    """Ordre des lignes : alim d'abord, puis familles de bus, puis le reste."""
    m = re.match(r"^([A-Z~{}/]*?)(\d+)$", n)
    fam_order = ["A", "D", "VA", "MA", "VD", "T"]
    if n in ("VCC", "GND"):
        return (0, ("VCC", "GND").index(n), 0, n)
    if m and m.group(1) in fam_order:
        return (1, fam_order.index(m.group(1)), int(m.group(2)), n)
    return (2, 0, 0, n)


def paper_for(w, h):
    for name, pw, ph in (("A4", 297, 210), ("A3", 420, 297), ("A2", 594, 420), ("A1", 841, 594), ("A0", 1189, 841)):
        if w <= pw - 20 and h <= ph - 20:
            return name, pw, ph
    raise SystemExit("feuille trop grande : %.0f x %.0f mm" % (w, h))


def snap(v, step=1.27):
    return round(v / step) * step


def build_sheet(comps, title, root, sheet_uuid, sheet_nets_count):
    syms = {c["sym"]: GS.Sym(c["sym"], NL.PIN_NAMES[c["sym"]]) for c in comps}
    # largeur des noms de signaux à la marge gauche
    names = set(n for c in comps for n in c["nets"].values() if n != "NC")
    label_w = max(GS.text_len(n) for n in names) * 1.27 + 8
    x0 = snap(15 + label_w, G)               # début des lignes du canal
    x = x0 + 5.08
    top = 30.0
    placed = []
    body_bottom = top
    for c in comps:
        s = syms[c["sym"]]
        nl = len(s.left)
        nr = len(s.right)
        gl = (nl + 1) * COL
        gr = (nr + 1) * COL
        cx = snap(x + gl + s.half_w + G, G)
        cy = snap(top + 5.08 + s.body_top, G)
        placed.append((c, s, cx, cy))
        x = cx + s.half_w + G + gr + 6.35
        body_bottom = max(body_bottom, cy - s.body_bot)
    width = x + 10
    chan0 = snap(body_bottom + 10, G)

    nets = sorted(names, key=natkey)
    track_y = {n: chan0 + i * TRACK for i, n in enumerate(nets)}
    height = chan0 + len(nets) * TRACK + 15
    paper, pw, ph = paper_for(width, height)

    items = []
    taps = {n: [] for n in nets}
    for c, s, cx, cy in placed:
        items.append(GS.instance(c, s, cx, cy, root).replace('(path "/%s"' % root,
                                                             '(path "/%s/%s"' % (root, sheet_uuid)))
        for side, order in (("L", s.left), ("R", s.right)):
            n = len(order)
            for i, num in enumerate(order):
                px, py, _ = s.pos[num]
                ax, ay = cx + px, cy - py
                net = c["nets"][num]
                if net == "NC":
                    items.append("(no_connect (at %s %s) (uuid %s))" % (fmt(ax), fmt(ay), u()))
                    continue
                k = n - i                     # broche du haut = colonne la plus éloignée
                colx = ax - k * COL if side == "L" else ax + k * COL
                ty = track_y[net]
                items.append(wire(ax, ay, colx, ay))
                items.append(wire(colx, ay, colx, ty))
                taps[net].append(colx)
    # lignes du canal : de la marge gauche jusqu'à la dernière broche, découpées à chaque piquage
    for net in nets:
        ty = track_y[net]
        xs = sorted(set(taps[net]))
        pts = [x0] + xs
        for a, b in zip(pts, pts[1:]):
            items.append(wire(a, ty, b, ty))
        for tx in xs[:-1]:
            items.append("(junction (at %s %s) (diameter 0) (color 0 0 0 0) (uuid %s))" % (fmt(tx), fmt(ty), u()))
        if sheet_nets_count[net] > 1 or net in ("VCC", "GND"):
            items.append('(global_label %s (shape bidirectional) (at %s %s 180) (fields_autoplaced) '
                         '(effects (font (size 1.27 1.27)) (justify right)) (uuid %s) '
                         '(property "Intersheetrefs" "${INTERSHEET_REFS}" (at 0 0 0) '
                         '(effects (font (size 1.27 1.27)) hide)))' % (q(net), fmt(x0), fmt(ty), u()))
        else:
            items.append('(label %s (at %s %s 180) (effects (font (size 1.27 1.27)) (justify right bottom)) (uuid %s))'
                         % (q(net), fmt(x0), fmt(ty), u()))
    items.append('(text %s (at 15 18 0) (effects (font (size 4 4) (thickness 0.8) bold) (justify left bottom)) (uuid %s))'
                 % (q(title), u()))
    items.append('(text %s (at %s %s 0) (effects (font (size 2 2) (thickness 0.4)) (justify left bottom)) (uuid %s))'
                 % (q("Signaux (une ligne par signal, bus = faisceaux de lignes)"), fmt(15), fmt(chan0 - 4), u()))

    out = ['(kicad_sch (version 20230121) (generator eeschema)', '  (uuid %s)' % u(),
           '  (paper "%s")' % paper,
           '  (title_block (title %s) (date "2026-12-31") (rev "0.2"))' % q(title),
           '  (lib_symbols']
    for name in sorted(syms):
        out.append("    " + syms[name].lib())
    out.append("  )")
    out += ["  " + i for i in items]
    out.append(")")
    return "\n".join(out) + "\n", paper, width, height


def wire(x1, y1, x2, y2):
    return "(wire (pts (xy %s %s) (xy %s %s)) (stroke (width 0) (type default)) (uuid %s))" % (
        fmt(x1), fmt(y1), fmt(x2), fmt(y2), u())


def main():
    root = u()
    comps = [c for c in NL.COMPONENTS]
    groups = {}
    for c in comps:
        groups.setdefault(group_of(c), []).append(c)
    sheet_of = {}
    for fname, _, gs in SHEETS:
        for g in gs:
            for c in groups.get(g, []):
                sheet_of[c["ref"]] = fname
    missing = [c["ref"] for c in comps if c["ref"] not in sheet_of]
    assert not missing, missing
    # nombre de feuilles où apparaît chaque signal
    where = {}
    for c in comps:
        for n in c["nets"].values():
            if n != "NC":
                where.setdefault(n, set()).add(sheet_of[c["ref"]])
    count = {n: len(s) for n, s in where.items()}

    paths = {}
    sheet_blocks = []
    for i, (fname, title, gs) in enumerate(SHEETS):
        sheet_uuid = u()
        cs = [c for c in comps if sheet_of[c["ref"]] == fname]
        text, paper, w, h = build_sheet(cs, title, root, sheet_uuid, count)
        open(os.path.join(ODIR, fname + ".kicad_sch"), "w", encoding="utf-8").write(text)
        for c in cs:
            paths[c["ref"]] = "/%s/%s" % (sheet_uuid, c["uuid"])
        bx, by = 30 + (i % 3) * 120, 50 + (i // 3) * 60
        sheet_blocks.append(
            '(sheet (at %d %d) (size 100 40) (fields_autoplaced) (stroke (width 0.1524) (type solid)) '
            '(fill (color 0 0 0 0.0000)) (uuid %s)\n'
            '    (property "Sheetname" %s (at %d %s 0) (effects (font (size 2 2)) (justify left bottom)))\n'
            '    (property "Sheetfile" %s (at %d %d 0) (effects (font (size 1.27 1.27)) (justify left top)))\n'
            '    (instances (project %s (path "/%s" (page "%d")))))'
            % (bx, by, sheet_uuid, q(title), bx, fmt(by - 0.7), q(fname + ".kicad_sch"), bx, by + 41,
               q(PROJ), root, i + 2))
        print("feuille %-14s %-3s %4.0f x %4.0f mm, %d composants" % (fname, paper, w, h, len(cs)))

    root_txt = ['(kicad_sch (version 20230121) (generator eeschema)', '  (uuid %s)' % root, '  (paper "A3")',
                '  (title_block (title "Carte d\'etude 68000 + VGA TTL") (date "2026-12-31") (rev "0.2")'
                ' (comment 1 "Genere depuis kicad/gen - schema cable, une feuille par fonction"))',
                '  (lib_symbols)',
                '  (text "Carte d\'etude 68000 + VGA TTL : cliquer sur une feuille pour l\'ouvrir" (at 30 30 0) '
                '(effects (font (size 4 4) (thickness 0.8) bold) (justify left bottom)) (uuid %s))' % u()]
    root_txt += ["  " + b for b in sheet_blocks]
    root_txt.append('  (sheet_instances (path "/" (page "1")))')
    root_txt.append(")")
    open(os.path.join(ODIR, PROJ + ".kicad_sch"), "w", encoding="utf-8").write("\n".join(root_txt) + "\n")
    json.dump(paths, open(os.path.join(ODIR, ".sym_paths.json"), "w"))
    # bibliothèque du projet
    syms = {}
    for c in comps:
        syms.setdefault(c["sym"], GS.Sym(c["sym"], NL.PIN_NAMES[c["sym"]]))
    lib = ['(kicad_symbol_lib (version 20220914) (generator kicad_symbol_editor)']
    for name in sorted(syms):
        lib.append("  " + syms[name].lib().replace(q(LIB + ":" + name), q(name), 1))
    lib.append(")")
    open(os.path.join(ODIR, "carte68k.kicad_sym"), "w", encoding="utf-8").write("\n".join(lib) + "\n")


if __name__ == "__main__":
    main()
