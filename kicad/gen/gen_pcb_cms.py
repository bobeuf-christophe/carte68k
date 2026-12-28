# -*- coding: utf-8 -*-
"""Génère kicad_cms/carte68k_cms.kicad_pcb : version CMS compacte, placée, non routée.

A lancer avec le Python de KiCad : /usr/bin/python3 gen_pcb_cms.py
- 4 couches : F.Cu / B.Cu signaux, In1.Cu plan GND, In2.Cu plan VCC
- composants des deux faces : 100 nF et résistances de tirage au dos, sous les circuits
- USB-C sur le bord gauche, prise VGA sur le bord bas
"""
import json
import pcbnew
import netlist_cms as NL

FPDIR = "/usr/share/kicad/footprints/%s.pretty"
OUT = "../../kicad_cms/carte68k_cms.kicad_pcb"
MM = pcbnew.FromMM
GAPX, GAPY = MM(3.0), MM(3.5)

uuids = json.load(open("../../kicad_cms/.sym_uuids.json"))
board = pcbnew.BOARD()
board.SetCopperLayerCount(4)

netinfo = {}
for name in sorted(NL.nets()):
    ni = pcbnew.NETINFO_ITEM(board, name)
    board.Add(ni)
    netinfo[name] = ni

ds = board.GetDesignSettings()
nc = ds.m_NetSettings.m_DefaultNetClass
nc.SetTrackWidth(MM(0.15))
nc.SetClearance(MM(0.15))
nc.SetViaDiameter(MM(0.5))
nc.SetViaDrill(MM(0.25))

comp = {c["ref"]: c for c in NL.COMPONENTS if not c["virtual"]}
fps = {}
for ref, c in comp.items():
    lib, name = c["fp"].split(":")
    fp = pcbnew.FootprintLoad(FPDIR % lib, name)
    assert fp is not None, c["fp"]
    fp.SetFPID(pcbnew.LIB_ID(lib, name))
    fp.SetReference(ref)
    fp.SetValue(c["value"])
    fp.SetPath(pcbnew.KIID_PATH("/" + uuids[ref]))
    for pad in fp.Pads():
        num = pad.GetNumber()
        if num == "":
            continue
        key = int(num) if num.isdigit() else num
        net = c["nets"].get(key, "NC")
        if net != "NC":
            pad.SetNet(netinfo[net])
    board.Add(fp)
    fps[ref] = fp


def crt(fp):
    """Boîte de la zone d'encombrement (courtyard) sur la face du composant."""
    layer = pcbnew.B_CrtYd if fp.IsFlipped() else pcbnew.F_CrtYd
    poly = fp.GetCourtyard(layer)
    b = poly.BBox() if poly.OutlineCount() else fp.GetBoundingBox(False, False)
    return b.GetX(), b.GetY(), b.GetWidth(), b.GetHeight()


def put(fp, x, y):
    """Coin haut-gauche de l'encombrement en (x, y)."""
    bx, by, _, _ = crt(fp)
    p = fp.GetPosition()
    fp.SetPosition(pcbnew.VECTOR2I(p.x + x - bx, p.y + y - by))


def center(fp):
    bx, by, w, h = crt(fp)
    return bx + w // 2, by + h // 2


def put_center(fp, cx, cy):
    bx, by, w, h = crt(fp)
    p = fp.GetPosition()
    fp.SetPosition(pcbnew.VECTOR2I(p.x + cx - (bx + w // 2), p.y + cy - (by + h // 2)))


for ref in ("U4", "U5"):
    fps[ref].SetOrientationDegrees(90)         # SOIC-28 couchés, empilés à droite du CPU
fps["U25"].SetOrientationDegrees(90)           # SOP-32 couché
fps["J2"].SetOrientationDegrees(-90)           # ouverture USB-C vers la gauche

# ------------------------------------------------------------ rangées, face avant
ROWS = [
    ["J2", "U1", "U2", "U3", ("U4", "U5")],
    ["X1", "U12", "SW8", "U6", "U7", "U8", "U9", "U10", "U11", "SW1"],
    ["X2", "U13", "U14", "U15", "U16", "U17", "U18", "U20", "U19"],
    ["U21", "U22", "U23", "U24", "U26", "U27", "U28", "U25"],
]
X0, Y0 = MM(2), MM(2)
y = Y0
right = 0
for row in ROWS:
    x = X0
    def size(item):
        if isinstance(item, tuple):                # colonne de deux composants empilés
            ws = [crt(fps[r])[2] for r in item]
            hs = [crt(fps[r])[3] for r in item]
            return max(ws), sum(hs) + MM(2) * (len(item) - 1)
        return crt(fps[item])[2], crt(fps[item])[3]
    h_row = max(size(i)[1] for i in row)
    for item in row:
        w, h = size(item)
        if isinstance(item, tuple):
            yy = y + (h_row - h) // 2
            for r in item:
                put(fps[r], x, yy)
                yy += crt(fps[r])[3] + MM(2)
        else:
            put(fps[item], x, y + (h_row - h) // 2)  # centrés verticalement dans la rangée
        x += w + GAPX
    right = max(right, x - GAPX)
    y += h_row + GAPY

# petits composants de la face avant : LED, résistances, cavaliers, alim
smalls = ["D%d" % i for i in range(1, 9)] + ["R%d" % i for i in range(20, 28)] + \
         ["R1", "R2", "R3", "R4", "R5", "R6", "R7", "R8", "JP1", "JP2", "JP3", "F1", "C1", "C2", "R40", "R41"]
j1 = fps["J1"]
_, _, j1w, _ = crt(j1)
limit = right - j1w - MM(3)                      # à gauche de la prise VGA
x = X0
row_h = 0
y_small = y
for ref in smalls:
    fp = fps[ref]
    _, _, w, h = crt(fp)
    if x + w > X0 + limit:
        x = X0
        y += row_h + MM(1)
        row_h = 0
    put(fp, x, y)
    x += w + MM(1)
    row_h = max(row_h, h)
y += row_h

# bord bas : la rangée de broches de J1 la plus proche du bord est à 3,03 mm
left_edge, top_edge, right_edge = 0, 0, right + MM(2)
low = max(p.GetPosition().y for p in j1.Pads() if p.GetNumber() not in ("", "0"))
high = min(p.GetPosition().y for p in j1.Pads() if p.GetNumber() not in ("", "0"))
bottom_edge = max(y + MM(2), y_small + (low - high) + MM(3.03) + MM(4))
pos = j1.GetPosition()
j1.SetPosition(pcbnew.VECTOR2I(right_edge - MM(12.5), bottom_edge - MM(3.03) - (low - pos.y)))
# USB-C : ouverture au ras du bord gauche
bx, by, bw, bh = crt(fps["J2"])
p = fps["J2"].GetPosition()
fps["J2"].SetPosition(pcbnew.VECTOR2I(p.x + left_edge - MM(1) - bx, p.y))

# ------------------------------------------------------------ face arrière
def flip(ref):
    fp = fps[ref]
    fp.Flip(fp.GetPosition(), False)

for cap, ic in NL.DECOUPLING_FOR.items():
    flip(cap)
    cx, cy = center(fps[ic])
    put_center(fps[cap], cx, cy)
cx, cy = center(fps["U1"])
for i, ref in enumerate(["R%d" % k for k in range(10, 17)]):
    flip(ref)
    fps[ref].SetOrientationDegrees(90)
    put_center(fps[ref], cx - MM(7.5) + i * MM(2.5), cy + MM(5))
sx, sy = center(fps["SW1"])
for i, ref in enumerate(["R%d" % k for k in range(30, 37)]):
    flip(ref)
    put_center(fps[ref], sx - MM(2) + (i % 2) * MM(4), sy - MM(4.5) + (i // 2) * MM(2.2))

# ------------------------------------------------------------ contour, plans, textes
def seg(a, b):
    s = pcbnew.PCB_SHAPE(board)
    s.SetShape(pcbnew.SHAPE_T_SEGMENT)
    s.SetStart(a)
    s.SetEnd(b)
    s.SetLayer(pcbnew.Edge_Cuts)
    s.SetWidth(MM(0.1))
    board.Add(s)

pts = [pcbnew.VECTOR2I(left_edge, top_edge), pcbnew.VECTOR2I(right_edge, top_edge),
       pcbnew.VECTOR2I(right_edge, bottom_edge), pcbnew.VECTOR2I(left_edge, bottom_edge)]
for i in range(4):
    seg(pts[i], pts[(i + 1) % 4])

for layer, net in ((pcbnew.In1_Cu, "GND"), (pcbnew.In2_Cu, "VCC")):
    z = pcbnew.ZONE(board)
    z.SetLayer(layer)
    z.SetNet(netinfo[net])
    z.SetLocalClearance(MM(0.2))
    z.SetMinThickness(MM(0.2))
    ol = z.Outline()
    ol.NewOutline()
    m = MM(0.4)
    for px, py in ((left_edge + m, top_edge + m), (right_edge - m, top_edge + m),
                   (right_edge - m, bottom_edge - m), (left_edge + m, bottom_edge - m)):
        ol.Append(px, py)
    board.Add(z)

t = pcbnew.PCB_TEXT(board)
t.SetText("CARTE 68000 + VGA  CMS v0.1")
t.SetLayer(pcbnew.B_SilkS)
t.SetMirrored(True)
t.SetTextSize(pcbnew.VECTOR2I(MM(1.5), MM(1.5)))
t.SetTextThickness(MM(0.2))
t.SetPosition(pcbnew.VECTOR2I((left_edge + right_edge) // 2, bottom_edge - MM(1.5)))
board.Add(t)

board.Save(OUT)
print("PCB CMS : %.1f x %.1f mm, %d empreintes, %d nets"
      % (pcbnew.ToMM(right_edge - left_edge), pcbnew.ToMM(bottom_edge - top_edge), len(fps), len(netinfo)))
