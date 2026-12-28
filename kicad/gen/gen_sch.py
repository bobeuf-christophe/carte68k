# -*- coding: utf-8 -*-
"""Génère carte68k.kicad_sch (KiCad 7) à partir de netlist.py.

Un symbole rectangulaire par type de circuit, broches dans l'ordre physique
(gauche : 1..n/2 de haut en bas, droite : la suite de bas en haut).
Chaque broche reçoit une étiquette de net posée sur son extrémité.
"""
import importlib
import math
import os
import sys
import uuid

NL = importlib.import_module(sys.argv[1] if len(sys.argv) > 1 else "netlist")

G = 2.54
OUT = sys.argv[2] if len(sys.argv) > 2 else "../carte68k.kicad_sch"
ODIR = os.path.dirname(OUT)
LIB = "carte68k"

GROUP_TITLES = {
    "cpu": "Processeur, horloge 8 MHz, reset (U1 DIP-64 OU U29 PLCC-68 : un seul CPU)",
    "mem": "ROM et RAM du programme",
    "glue": "Decodage d'adresses et logique de colle",
    "io": "Entrees / sorties",
    "vid": "Video VGA 640x480 : horloges, compteurs, PROM de timing, memoire video",
    "out": "Sortie VGA",
    "pwr": "Alimentation 5 V",
    "dec": "Decouplage : un 100 nF par circuit integre",
}
GROUP_ORDER = ["cpu", "mem", "glue", "io", "vid", "out", "pwr", "dec"]


def u():
    return str(uuid.uuid4())


def q(s):
    return '"' + s.replace('\\', '\\\\').replace('"', '\\"') + '"'


def fmt(v):
    return ("%.4f" % v).rstrip("0").rstrip(".")


def text_len(s):
    return len(s.replace("~{", "").replace("}", ""))


class Sym:
    """Géométrie d'un symbole : position (lib, y vers le haut) de chaque broche."""

    def __init__(self, name, pins):
        self.name = name
        self.pins = pins  # {num: nom}
        order = sorted(pins)
        n = len(order)
        left_n = math.ceil(n / 2)
        self.left = order[:left_n]
        self.right = list(reversed(order[left_n:]))
        rows = max(len(self.left), len(self.right))
        self.rows = rows
        maxname = max(text_len(v) for v in pins.values())
        two = n <= 2
        half_w = 2.54 if two else max(5.08, math.ceil((maxname * 1.27 * 0.75 + 1.5) / G) * G)
        self.half_w = half_w
        self.top = (rows - 1) / 2 * G
        self.pos = {}
        for i, p in enumerate(self.left):
            self.pos[p] = (-(half_w + G), self.top - i * G, 0)
        for i, p in enumerate(self.right):
            self.pos[p] = (half_w + G, self.top - i * G, 180)
        self.body_top = self.top + G
        self.body_bot = self.top - (rows - 1) * G - G

    def pin_type(self, num, net_hint=None):
        nm = self.pins[num]
        if self.name in getattr(NL, "POWER_OUT_SYMBOLS", ()):
            return "power_out"
        if nm in ("VCC", "GND"):
            return "power_in"
        return "passive"

    def lib(self):
        hide_names = self.name in ("R", "C", "CP", "LED", "SW_Push", "Jumper")
        s = ["(symbol %s" % q(LIB + ":" + self.name)]
        if hide_names:
            s.append("(pin_names (offset 0) hide)")
        else:
            s.append("(pin_names (offset 0.762))")
        s.append("(in_bom yes) (on_board yes)")
        s.append('(property "Reference" "U" (at 0 %s 0) (effects (font (size 1.27 1.27))))' % fmt(self.body_top + 1.27))
        s.append('(property "Value" %s (at 0 %s 0) (effects (font (size 1.27 1.27))))' % (q(self.name), fmt(self.body_bot - 1.27)))
        s.append('(property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))')
        s.append('(property "Datasheet" "~" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))')
        s.append('(symbol %s (rectangle (start %s %s) (end %s %s) (stroke (width 0.254) (type default)) (fill (type background))))'
                 % (q(self.name + "_0_1"), fmt(-self.half_w), fmt(self.body_top), fmt(self.half_w), fmt(self.body_bot)))
        pins = []
        for num in sorted(self.pos):
            x, y, a = self.pos[num]
            pins.append('(pin %s line (at %s %s %d) (length 2.54) (name %s (effects (font (size 1.016 1.016)))) '
                        '(number %s (effects (font (size 1.016 1.016)))))'
                        % (self.pin_type(num), fmt(x), fmt(y), a, q(self.pins[num]), q(str(num))))
        s.append('(symbol %s %s)' % (q(self.name + "_1_1"), " ".join(pins)))
        s.append(")")
        return "\n    ".join(s)


def build():
    root = u()
    syms = {}
    for c in NL.COMPONENTS:
        if c["sym"] not in syms:
            syms[c["sym"]] = Sym(c["sym"], NL.PIN_NAMES[c["sym"]])

    W, H = 1189.0, 841.0
    margin = 20.0
    body = []
    x, y = margin, margin + 10
    row_h = 0.0
    for g in GROUP_ORDER:
        comps = [c for c in NL.COMPONENTS if c["group"] == g]
        if not comps:
            continue
        if x > margin:
            x = margin
            y += row_h + 12.7
            row_h = 0.0
        body.append('(text %s (at %s %s 0) (effects (font (size 3 3) (thickness 0.6) bold) (justify left bottom)) (uuid %s))'
                    % (q(GROUP_TITLES[g]), fmt(x), fmt(y), u()))
        y += 7.62
        for c in comps:
            s = syms[c["sym"]]
            label_w = max([text_len(n) for n in c["nets"].values()] + [2]) * 1.27 + 3
            cell_w = 2 * (s.half_w + G + label_w) + 6
            cell_h = (s.body_top - s.body_bot) + 10.16
            if x + cell_w > W - margin:
                x = margin
                y += row_h + 5.08
                row_h = 0.0
            cx = round((x + cell_w / 2) / G) * G
            cy = round((y + 5.08 + s.body_top) / G) * G
            body.append(instance(c, s, cx, cy, root))
            for num, (px, py, a) in s.pos.items():
                net = c["nets"][num]
                ax, ay = cx + px, cy - py
                if net == "NC":
                    body.append("(no_connect (at %s %s) (uuid %s))" % (fmt(ax), fmt(ay), u()))
                    continue
                ang = 180 if a == 0 else 0
                just = "right" if ang == 180 else "left"
                body.append('(label %s (at %s %s %d) (effects (font (size 1.27 1.27)) (justify %s bottom)) (uuid %s))'
                            % (q(net), fmt(ax), fmt(ay), ang, just, u()))
            x += cell_w
            row_h = max(row_h, cell_h)
    assert y + row_h < H, "la feuille A0 est trop petite (%.0f mm)" % (y + row_h)

    out = ['(kicad_sch (version 20230121) (generator eeschema)',
           '  (uuid %s)' % root,
           '  (paper "A0")',
           '  (title_block (title "Carte d\'etude 68000 + VGA TTL") (date "2026-12-28") (rev "0.1")'
           ' (comment 1 "Genere depuis kicad/gen/netlist.py - ebauche non verifiee sur materiel"))',
           '  (lib_symbols']
    for name in sorted(syms):
        out.append("    " + syms[name].lib())
    out.append("  )")
    out += ["  " + b for b in body]
    out.append('  (sheet_instances (path "/" (page "1")))')
    out.append(")")
    open(OUT, "w", encoding="utf-8").write("\n".join(out) + "\n")
    lib = ['(kicad_symbol_lib (version 20220914) (generator kicad_symbol_editor)']
    for name in sorted(syms):
        lib.append("  " + syms[name].lib().replace(q(LIB + ":" + name), q(name), 1))
    lib.append(")")
    open(os.path.join(ODIR, "carte68k.kicad_sym"), "w", encoding="utf-8").write("\n".join(lib) + "\n")
    open(os.path.join(ODIR, "sym-lib-table"), "w").write('(sym_lib_table\n  (lib (name "carte68k")(type "KiCad")'
                                        '(uri "${KIPRJMOD}/carte68k.kicad_sym")(options "")(descr "Carte 68000"))\n)\n')
    print("schéma :", OUT, len(NL.COMPONENTS), "symboles, hauteur utilisée %.0f mm" % (y + row_h))


def instance(c, s, cx, cy, root):
    su = c.setdefault("uuid", u())
    pins = " ".join('(pin %s (uuid %s))' % (q(str(n)), u()) for n in sorted(s.pos))
    flag = "no" if c.get("virtual") else "yes"
    return ('(symbol (lib_id %s) (at %s %s 0) (unit 1) (in_bom %s) (on_board %s) (dnp no) (uuid %s)\n'
            '    (property "Reference" %s (at %s %s 0) (effects (font (size 1.27 1.27))))\n'
            '    (property "Value" %s (at %s %s 0) (effects (font (size 1.27 1.27))))\n'
            '    (property "Footprint" %s (at %s %s 0) (effects (font (size 1.27 1.27)) hide))\n'
            '    (property "Datasheet" "~" (at %s %s 0) (effects (font (size 1.27 1.27)) hide))\n'
            '    %s\n'
            '    (instances (project "carte68k" (path "/%s" (reference %s) (unit 1)))))'
            % (q(LIB + ":" + c["sym"]), fmt(cx), fmt(cy), flag, flag, su,
               q(c["ref"]), fmt(cx), fmt(cy - s.body_top - 1.27),
               q(c["value"]), fmt(cx), fmt(cy - s.body_bot + 1.27),
               q(c["fp"]), fmt(cx), fmt(cy), fmt(cx), fmt(cy),
               pins, root, q(c["ref"])))


if __name__ == "__main__":
    import json
    build()
    json.dump({c["ref"]: c["uuid"] for c in NL.COMPONENTS}, open(os.path.join(ODIR, ".sym_uuids.json"), "w"))
