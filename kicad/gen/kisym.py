# -*- coding: utf-8 -*-
"""Lecture des bibliothèques de symboles KiCad (.kicad_sym) : parseur S-expression,
résolution des symboles dérivés (extends), unités et broches."""
import re

SYMDIR = "/usr/share/kicad/symbols"
_tok = re.compile(r'\s*(?:(\()|(\))|("(?:[^"\\]|\\.)*")|([^\s()"]+))')


def parse(text):
    stack, cur = [], []
    pos = 0
    n = len(text)
    while pos < n:
        m = _tok.match(text, pos)
        if not m or m.end() == pos:
            break
        pos = m.end()
        o, c, s, a = m.groups()
        if o:
            stack.append(cur)
            cur = []
        elif c:
            done = cur
            cur = stack.pop()
            cur.append(done)
        elif s is not None:
            cur.append(Str(s[1:-1].replace('\\"', '"').replace("\\\\", "\\")))
        elif a is not None:
            cur.append(a)
    return cur[0] if len(cur) == 1 else cur


class Str(str):
    """Chaîne entre guillemets dans le fichier."""


def dump(node):
    if isinstance(node, list):
        return "(" + " ".join(dump(x) for x in node) + ")"
    if isinstance(node, Str):
        return '"' + node.replace("\\", "\\\\").replace('"', '\\"') + '"'
    return str(node)


def find(node, key):
    return [x for x in node if isinstance(x, list) and x and x[0] == key]


def first(node, key):
    r = find(node, key)
    return r[0] if r else None


_cache = {}


def load_lib(lib):
    if lib not in _cache:
        tree = parse(open("%s/%s.kicad_sym" % (SYMDIR, lib), encoding="utf-8").read())
        _cache[lib] = {s[1]: s for s in find(tree, "symbol")}
    return _cache[lib]


def flatten(lib, name, syms=None):
    """Symbole autonome (sans extends), renommé « lib:name » pour lib_symbols."""
    syms = syms if syms is not None else load_lib(lib)
    s = syms[name]
    ext = first(s, "extends")
    if ext:
        parent = flatten(lib, ext[1], syms)
        props = {p[1]: p for p in find(s, "property")}
        out = [x for x in parent if not (isinstance(x, list) and x and x[0] == "property" and x[1] in props)]
        out = out[:2] + list(props.values()) + out[2:]
        base = parent[1].split(":")[-1]
        renamed = []
        for x in out:
            if isinstance(x, list) and x and x[0] == "symbol":
                x = ["symbol", Str(x[1].replace(base + "_", name + "_", 1))] + x[2:]
            renamed.append(x)
        out = renamed
    else:
        out = list(s)
    out[1] = Str("%s:%s" % (lib, name))
    return out


class LibSym:
    """Géométrie d'un symbole : unités, broches (numéro -> unité, position, angle, cachée)."""

    def __init__(self, flat):
        self.flat = flat
        self.lib_id = flat[1]
        short = self.lib_id.split(":")[-1]
        self.pins = {}       # num -> (unit, x, y, angle, hidden, name, type)
        self.graph = {}      # unit -> liste de points (bbox)
        units = set()
        for sub in find(flat, "symbol"):
            m = re.match(r"^(.*)_(\d+)_(\d+)$", sub[1])
            unit, style = int(m.group(2)), int(m.group(3))
            if style == 2:
                continue      # représentation De Morgan ignorée
            if unit:
                units.add(unit)
            pts = self.graph.setdefault(unit, [])
            for g in sub:
                if not isinstance(g, list):
                    continue
                if g[0] == "pin":
                    at = first(g, "at")
                    ln = float(first(g, "length")[1])
                    x, y, a = float(at[1]), float(at[2]), int(float(at[3])) if len(at) > 3 else 0
                    hidden = "hide" in g
                    name = first(g, "name")[1]
                    num = first(g, "number")[1]
                    dx, dy = {0: (ln, 0), 90: (0, ln), 180: (-ln, 0), 270: (0, -ln)}[a]
                    pts += [(x, y), (x + dx, y + dy)]
                    self.pins[num] = (unit, x, y, a, hidden, name, g[1])
                else:
                    pts += _points(g)
        self.units = sorted(units) or [1]
        self.short = short

    def unit_pins(self, u):
        return {n: p for n, p in self.pins.items() if p[0] in (0, u)}

    def bbox(self, u):
        pts = self.graph.get(u, []) + self.graph.get(0, [])
        xs = [p[0] for p in pts] or [0]
        ys = [p[1] for p in pts] or [0]
        return min(xs), min(ys), max(xs), max(ys)


def _points(g):
    out = []
    for x in g:
        if isinstance(x, list):
            if x and x[0] in ("xy", "start", "end", "mid", "center") and len(x) >= 3:
                try:
                    out.append((float(x[1]), float(x[2])))
                except ValueError:
                    pass
            elif x and x[0] == "pts":
                out += _points(x)
    if g and g[0] == "circle":
        c = first(g, "center")
        r = first(g, "radius")
        if c and r:
            cx, cy, rr = float(c[1]), float(c[2]), float(r[1])
            out += [(cx - rr, cy - rr), (cx + rr, cy + rr)]
    return out
