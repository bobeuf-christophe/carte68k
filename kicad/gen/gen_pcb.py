# -*- coding: utf-8 -*-
"""Génère carte68k.kicad_pcb (KiCad 7) : ébauche placée, non routée.

A lancer avec le Python de KiCad : /usr/bin/python3 gen_pcb.py
- 4 couches : F.Cu et B.Cu pour les signaux, In1.Cu = plan GND, In2.Cu = plan VCC
- circuits intégrés en rangées, pin 1 à gauche, chacun avec son 100 nF au-dessus
- prise VGA sur le bord bas, jack d'alimentation sur le bord gauche
"""
import json
import pcbnew
import netlist as NL

FPDIR = "/usr/share/kicad/footprints/%s.pretty"
OUT = "../carte68k.kicad_pcb"
MM = pcbnew.FromMM

uuids = json.load(open("../.sym_uuids.json"))
board = pcbnew.BOARD()
board.SetCopperLayerCount(4)

# ----------------------------------------------------------- nets
netinfo = {}
for name in sorted(NL.nets()):
    ni = pcbnew.NETINFO_ITEM(board, name)
    board.Add(ni)
    netinfo[name] = ni

# règles : pistes 0,25 mm, alimentation 0,6 mm
ds = board.GetDesignSettings()
ns = ds.m_NetSettings
default = ns.m_DefaultNetClass
default.SetTrackWidth(MM(0.25))
default.SetClearance(MM(0.2))
default.SetViaDiameter(MM(0.7))
default.SetViaDrill(MM(0.35))
pwr = pcbnew.NETCLASS("Alim")
pwr.SetTrackWidth(MM(0.6))
pwr.SetClearance(MM(0.25))
pwr.SetViaDiameter(MM(0.9))
pwr.SetViaDrill(MM(0.45))
ns.m_NetClasses["Alim"] = pwr
for n in ("VCC", "GND"):
    ns.m_NetClassPatternAssignments.append(pcbnew.NETCLASS_PATTERN_ASSIGNMENT(n, "Alim")) \
        if hasattr(pcbnew, "NETCLASS_PATTERN_ASSIGNMENT") else None

# ----------------------------------------------------------- empreintes
comp = {c["ref"]: c for c in NL.COMPONENTS}
fps = {}


def load(c):
    lib, name = c["fp"].split(":")
    fp = pcbnew.FootprintLoad(FPDIR % lib, name)
    assert fp is not None, c["fp"]
    fp.SetFPID(pcbnew.LIB_ID(lib, name))
    fp.SetReference(c["ref"])
    fp.SetValue(c["value"])
    fp.SetPath(pcbnew.KIID_PATH("/" + uuids[c["ref"]]))
    for pad in fp.Pads():
        num = pad.GetNumber()
        if num == "":
            continue
        net = c["nets"].get(int(num), "NC")
        if net != "NC":
            pad.SetNet(netinfo[net])
    board.Add(fp)
    fps[c["ref"]] = fp
    return fp


def bbox(fp):
    b = fp.GetBoundingBox(False, False)
    return b.GetX(), b.GetY(), b.GetWidth(), b.GetHeight()


def place(fp, x, y):
    """Place la boîte englobante de fp avec son coin haut-gauche en (x, y)."""
    bx, by, _, _ = bbox(fp)
    p = fp.GetPosition()
    fp.SetPosition(pcbnew.VECTOR2I(p.x + x - bx, p.y + y - by))


for c in NL.COMPONENTS:
    fp = load(c)
    if c["fp"].startswith("Package_DIP") or c["fp"].startswith("Oscillator"):
        fp.SetOrientationDegrees(90)      # rangées horizontales, broche 1 en bas à gauche

cap_of = {ic: cap for cap, ic in NL.DECOUPLING_FOR.items()}

# cellules : un circuit + son condensateur au-dessus
ROWS = [
    ["U29", "U1", "X1", "U12", "SW8"],
    ["U2", "U3", "U4", "U5", "U6", "U7"],
    ["U8", "U9", "U10", "U11", "SW1", "U13", "U14", "X2"],
    ["U15", "U16", "U17", "U18", "U19", "U20"],
    ["U21", "U22", "U23", "U24", "U25", "U26", "U27", "U28"],
]
GAP = MM(4)
X0, Y0 = MM(20), MM(20)
y = Y0
right = 0
for row in ROWS:
    x = X0
    row_h = 0
    for ref in row:
        fp = fps[ref]
        _, _, w, h = bbox(fp)
        top = y
        if ref in cap_of:
            cap = fps[cap_of[ref]]
            _, _, cw, ch = bbox(cap)
            place(cap, x + (w - cw) // 2, y)
            top = y + ch + MM(1)
        place(fp, x, top)
        x += w + GAP
        row_h = max(row_h, top - y + h)
    right = max(right, x)
    y += row_h + GAP

# petits composants : résistances, LED, cavaliers, condensateurs d'alim
smalls = [r for r in comp if r[0] in "RDJC" and r not in ("J1", "J2") and r not in NL.DECOUPLING_FOR]
smalls.sort(key=lambda r: (r[0], int("".join(ch for ch in r if ch.isdigit()) or 0)))
x = X0
row_h = 0
for ref in smalls:
    fp = fps[ref]
    _, _, w, h = bbox(fp)
    if x + w > right:
        x = X0
        y += row_h + MM(2)
        row_h = 0
    place(fp, x, y)
    x += w + MM(2)
    row_h = max(row_h, h)
y += row_h + MM(6)

# contour de la carte
left, top_edge = MM(5), MM(5)
right_edge = right + MM(2)
j1 = fps["J1"]
_, _, jw, jh = bbox(j1)
bottom_edge = y + MM(12)
# prise VGA : broches à 3,03 mm du bord bas, boîtier en débord
# la rangée de broches la plus proche du bord (11-15) est à 3,03 mm du bord
low = max(p.GetPosition().y for p in j1.Pads() if p.GetNumber() not in ("", "0"))
pos = j1.GetPosition()
j1.SetPosition(pcbnew.VECTOR2I(right_edge - MM(45), bottom_edge - MM(3.03) - (low - pos.y)))
# jack : ouverture sur le bord gauche
j2 = fps["J2"]
bx, by, bw, bh = bbox(j2)
p = j2.GetPosition()
j2.SetPosition(pcbnew.VECTOR2I(p.x + left - bx, p.y + bottom_edge - MM(14) - by))

def seg(a, b):
    s = pcbnew.PCB_SHAPE(board)
    s.SetShape(pcbnew.SHAPE_T_SEGMENT)
    s.SetStart(a)
    s.SetEnd(b)
    s.SetLayer(pcbnew.Edge_Cuts)
    s.SetWidth(MM(0.1))
    board.Add(s)

c1 = pcbnew.VECTOR2I(left, top_edge)
c2 = pcbnew.VECTOR2I(right_edge, top_edge)
c3 = pcbnew.VECTOR2I(right_edge, bottom_edge)
c4 = pcbnew.VECTOR2I(left, bottom_edge)
for a, b in ((c1, c2), (c2, c3), (c3, c4), (c4, c1)):
    seg(a, b)

# plans GND (In1) et VCC (In2)
for layer, net in ((pcbnew.In1_Cu, "GND"), (pcbnew.In2_Cu, "VCC")):
    z = pcbnew.ZONE(board)
    z.SetLayer(layer)
    z.SetNet(netinfo[net])
    z.SetLocalClearance(MM(0.3))
    z.SetMinThickness(MM(0.25))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
    ol = z.Outline()
    ol.NewOutline()
    m = MM(0.5)
    for pt in ((left + m, top_edge + m), (right_edge - m, top_edge + m),
               (right_edge - m, bottom_edge - m), (left + m, bottom_edge - m)):
        ol.Append(pt[0], pt[1])
    board.Add(z)

# textes de sérigraphie
def text(s, x, yy, size=1.5):
    t = pcbnew.PCB_TEXT(board)
    t.SetText(s)
    t.SetPosition(pcbnew.VECTOR2I(x, yy))
    t.SetLayer(pcbnew.F_SilkS)
    t.SetTextSize(pcbnew.VECTOR2I(MM(size), MM(size)))
    t.SetTextThickness(MM(size * 0.15))
    t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_LEFT)
    board.Add(t)

text("CARTE 68000 + VGA TTL  v0.1  (ebauche)", left + MM(3), top_edge + MM(4), 2)
u1 = bbox(fps["U1"])
text("UN SEUL 68000 : U1 (DIP-64) OU U29 (PLCC-68)", u1[0], u1[1] + u1[3] + MM(3))

# Les plans sont remplis dans KiCad (touche B) : le remplissage hors interface plante en 7.0.
board.Save(OUT)
print("PCB : %s  %.0f x %.0f mm, %d empreintes, %d nets"
      % (OUT, pcbnew.ToMM(right_edge - left), pcbnew.ToMM(bottom_edge - top_edge),
         len(fps), len(netinfo)))
