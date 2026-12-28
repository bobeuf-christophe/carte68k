# -*- coding: utf-8 -*-
"""Netlist de la carte d'étude 68000 + VGA TTL.

Source unique pour le schéma (gen_sch.py) et le PCB (gen_pcb.py).
Chaque composant : référence, symbole, valeur, empreinte, groupe,
noms des broches et net de chaque broche ("NC" = non connectée).
Les noms de nets suivent la doc (~{X} = signal actif à 0).
"""

DIP = "Package_DIP:DIP-{n}_W{w}mm_Socket"

# ---------------------------------------------------------------- brochages
def names(*seq):
    return {i + 1: s for i, s in enumerate(seq)}

PIN_NAMES = {
    "74HC32": names("1A", "1B", "1Y", "2A", "2B", "2Y", "GND", "3Y", "3A", "3B", "4Y", "4A", "4B", "VCC"),
    "74HC08": names("1A", "1B", "1Y", "2A", "2B", "2Y", "GND", "3Y", "3A", "3B", "4Y", "4A", "4B", "VCC"),
    "74HC04": names("1A", "1Y", "2A", "2Y", "3A", "3Y", "GND", "4Y", "4A", "5Y", "5A", "6Y", "6A", "VCC"),
    "74HC21": names("1A", "1B", "NC", "1C", "1D", "1Y", "GND", "2Y", "2A", "2B", "NC", "2C", "2D", "VCC"),
    "74AC10": names("1A", "1B", "2A", "2B", "2C", "2Y", "GND", "3Y", "3A", "3B", "3C", "1Y", "1C", "VCC"),
    "74HC138": names("A", "B", "C", "~{G2A}", "~{G2B}", "G1", "~{Y7}", "GND",
                     "~{Y6}", "~{Y5}", "~{Y4}", "~{Y3}", "~{Y2}", "~{Y1}", "~{Y0}", "VCC"),
    "74HC574": names("~{OE}", "D0", "D1", "D2", "D3", "D4", "D5", "D6", "D7", "GND",
                     "CLK", "Q7", "Q6", "Q5", "Q4", "Q3", "Q2", "Q1", "Q0", "VCC"),
    "74HC541": names("~{OE1}", "A1", "A2", "A3", "A4", "A5", "A6", "A7", "A8", "GND",
                     "Y8", "Y7", "Y6", "Y5", "Y4", "Y3", "Y2", "Y1", "~{OE2}", "VCC"),
    "74HC245": names("DIR", "A1", "A2", "A3", "A4", "A5", "A6", "A7", "A8", "GND",
                     "B8", "B7", "B6", "B5", "B4", "B3", "B2", "B1", "~{OE}", "VCC"),
    "74HC163": names("~{CLR}", "CLK", "A", "B", "C", "D", "ENP", "GND",
                     "~{LOAD}", "ENT", "QD", "QC", "QB", "QA", "RCO", "VCC"),
    "74HC166": names("SER", "A", "B", "C", "D", "CLKINH", "CLK", "GND",
                     "~{CLR}", "E", "F", "G", "QH", "H", "SH/~{LD}", "VCC"),
    "74HC4040": names("Q11", "Q5", "Q4", "Q6", "Q3", "Q2", "Q1", "GND",
                      "Q0", "CLK", "MR", "Q8", "Q7", "Q9", "Q10", "VCC"),
    "74HC157": names("S", "1A", "1B", "1Y", "2A", "2B", "2Y", "GND",
                     "3Y", "3B", "3A", "4Y", "4B", "4A", "~{G}", "VCC"),
    "27C256": names("VPP", "A12", "A7", "A6", "A5", "A4", "A3", "A2", "A1", "A0", "D0", "D1", "D2", "GND",
                    "D3", "D4", "D5", "D6", "D7", "~{CE}", "A10", "~{OE}", "A11", "A9", "A8", "A13", "A14", "VCC"),
    "62256": names("A14", "A12", "A7", "A6", "A5", "A4", "A3", "A2", "A1", "A0", "D0", "D1", "D2", "GND",
                   "D3", "D4", "D5", "D6", "D7", "~{CE}", "A10", "~{OE}", "A11", "A9", "A8", "A13", "~{WE}", "VCC"),
    "SST39SF010A": names("NC", "A16", "A15", "A12", "A7", "A6", "A5", "A4", "A3", "A2", "A1", "A0",
                         "DQ0", "DQ1", "DQ2", "GND", "DQ3", "DQ4", "DQ5", "DQ6", "DQ7", "~{CE}",
                         "A10", "~{OE}", "A11", "A9", "A8", "A13", "A14", "NC", "~{WE}", "VCC"),
    "AS6C1008": names("NC", "A16", "A14", "A12", "A7", "A6", "A5", "A4", "A3", "A2", "A1", "A0",
                      "DQ0", "DQ1", "DQ2", "GND", "DQ3", "DQ4", "DQ5", "DQ6", "DQ7", "~{CE1}",
                      "A10", "~{OE}", "A11", "A9", "A8", "A13", "~{WE}", "CE2", "A15", "VCC"),
    "OSC_DIP14": {1: "EN/NC", 7: "GND", 8: "OUT", 14: "VCC"},
    "DS1813": names("~{RST}", "VCC", "GND"),
    "R": names("~", "~"),
    "C": names("~", "~"),
    "CP": names("+", "-"),
    "LED": names("K", "A"),
    "SW_Push": names("1", "2"),
    "Jumper": names("1", "2"),
    "SW_DIP_x08": {i: str(i) for i in range(1, 17)},
    "BarrelJack": names("+5V", "GND", "SW"),
}

# 68000 DIP-64 : broche -> signal (brochage Motorola)
CPU_DIP = {
    1: "D4", 2: "D3", 3: "D2", 4: "D1", 5: "D0", 6: "~{AS}", 7: "~{UDS}", 8: "~{LDS}",
    9: "R/~{W}", 10: "~{DTACK}", 11: "~{BG}", 12: "~{BGACK}", 13: "~{BR}", 14: "VCC",
    15: "CLK", 16: "GND", 17: "~{HALT}", 18: "~{RESET}", 19: "~{VMA}", 20: "E",
    21: "~{VPA}", 22: "~{BERR}", 23: "~{IPL2}", 24: "~{IPL1}", 25: "~{IPL0}",
    26: "FC2", 27: "FC1", 28: "FC0", 49: "VCC", 50: "A21", 51: "A22", 52: "A23", 53: "GND",
    54: "D15", 55: "D14", 56: "D13", 57: "D12", 58: "D11", 59: "D10", 60: "D9", 61: "D8",
    62: "D7", 63: "D6", 64: "D5",
}
for k in range(1, 21):
    CPU_DIP[28 + k] = "A%d" % k

# Correspondance DIP-64 -> PLCC-68 (voir la doc)
def dip_to_plcc(p):
    if p <= 16:
        return p
    if p <= 28:
        return p + 2
    if p <= 49:
        return p + 3
    if p <= 52:
        return p + 3
    if p == 53:
        return 56
    return p + 4

CPU_PLCC = {dip_to_plcc(p): s for p, s in CPU_DIP.items()}
CPU_PLCC.update({17: "GND", 57: "GND", 18: "NC", 31: "NC"})
PIN_NAMES["MC68000_DIP64"] = dict(CPU_DIP)
PIN_NAMES["MC68000_PLCC68"] = {p: ("NC" if s == "NC" else s) for p, s in CPU_PLCC.items()}

# Net de chaque signal du 68000
CPU_NET = {s: s for s in CPU_DIP.values()}
CPU_NET.update({
    "CLK": "CLK8", "~{HALT}": "~{RESET}", "~{BG}": "NC", "~{VMA}": "NC", "E": "NC",
    "FC0": "NC", "FC1": "NC", "FC2": "NC",
})

# ---------------------------------------------------------------- composants
COMPONENTS = []

def add(ref, sym, value, fp, group, nets):
    pins = PIN_NAMES[sym]
    assert set(nets) == set(pins), (ref, sorted(set(pins) ^ set(nets)))
    COMPONENTS.append(dict(ref=ref, sym=sym, value=value, fp=fp, group=group, nets=dict(nets)))

def mem_addr(chip, base_pins, src):
    """Lignes d'adresse : broche nommée Ak -> net src(k)."""
    out = {}
    for p, n in PIN_NAMES[chip].items():
        if n.startswith("A") and n[1:].isdigit():
            out[p] = src(int(n[1:]))
    return out

def data_pins(chip, src):
    out = {}
    for p, n in PIN_NAMES[chip].items():
        if n.startswith("D") and n[1:].isdigit():
            out[p] = src(int(n[1:]))
        if n.startswith("DQ"):
            out[p] = src(int(n[2:]))
    return out

def power(chip, nets):
    for p, n in PIN_NAMES[chip].items():
        if n == "VCC":
            nets[p] = "VCC"
        if n == "GND":
            nets[p] = "GND"
    return nets

# --- Processeur
add("U1", "MC68000_DIP64", "MC68000P8 (DIP) - un seul CPU", DIP.format(n=64, w="22.86"), "cpu",
    {p: CPU_NET[s] for p, s in CPU_DIP.items()})
add("U29", "MC68000_PLCC68", "MC68HC000FN (PLCC) - un seul CPU", "Package_LCC:PLCC-68_THT-Socket", "cpu",
    {p: ("NC" if s == "NC" else CPU_NET.get(s, s)) for p, s in CPU_PLCC.items()})
add("X1", "OSC_DIP14", "8 MHz", "Oscillator:Oscillator_DIP-14", "cpu",
    {1: "NC", 7: "GND", 8: "CLK8", 14: "VCC"})
add("U12", "DS1813", "DS1813-5", "Package_TO_SOT_THT:TO-92_Inline", "cpu",
    {1: "~{RESET}", 2: "VCC", 3: "GND"})
add("SW8", "SW_Push", "RESET", "Button_Switch_THT:SW_PUSH_6mm_H5mm", "cpu", {1: "~{RESET}", 2: "GND"})
for i, sig in enumerate(["~{BGACK}", "~{BR}", "~{BERR}", "~{VPA}", "~{IPL2}", "~{IPL1}", "~{IPL0}"]):
    add("R%d" % (10 + i), "R", "10k", "Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal",
        "cpu", {1: "VCC", 2: sig})

# --- ROM / RAM
for ref, half in (("U2", "H"), ("U3", "L")):
    off = 8 if half == "H" else 0
    n = mem_addr("27C256", None, lambda k: "A%d" % (k + 1))
    n.update(data_pins("27C256", lambda k, o=off: "D%d" % (k + o)))
    n.update({1: "VCC", 20: "~{Y0}", 22: "~{RD}"})
    add(ref, "27C256", "27C256 ROM " + ("haute" if half == "H" else "basse"), DIP.format(n=28, w="15.24"),
        "mem", power("27C256", n))
for ref, half in (("U4", "H"), ("U5", "L")):
    off = 8 if half == "H" else 0
    n = mem_addr("62256", None, lambda k: "A%d" % (k + 1))
    n.update(data_pins("62256", lambda k, o=off: "D%d" % (k + o)))
    n.update({20: "~{RAMH}" if half == "H" else "~{RAML}", 22: "~{RD}", 27: "R/~{W}"})
    add(ref, "62256", "62256 RAM " + ("haute" if half == "H" else "basse"), DIP.format(n=28, w="15.24"),
        "mem", power("62256", n))

# --- Logique de colle
add("U6", "74HC138", "74HC138", DIP.format(n=16, w="7.62"), "glue", {
    1: "A21", 2: "A22", 3: "A23", 4: "~{AS}", 5: "GND", 6: "VCC", 7: "NC", 8: "GND",
    9: "NC", 10: "NC", 11: "~{Y4}", 12: "NC", 13: "~{Y2}", 14: "~{Y1}", 15: "~{Y0}", 16: "VCC"})
add("U7", "74HC32", "74HC32", DIP.format(n=14, w="7.62"), "glue", {
    1: "~{Y1}", 2: "~{UDS}", 3: "~{RAMH}", 4: "~{Y1}", 5: "~{LDS}", 6: "~{RAML}", 7: "GND",
    8: "~{IOL}", 9: "~{Y2}", 10: "~{LDS}", 11: "IOWR", 12: "~{IOL}", 13: "R/~{W}", 14: "VCC"})
add("U8", "74HC04", "74HC04", DIP.format(n=14, w="7.62"), "glue", {
    1: "R/~{W}", 2: "~{RD}", 3: "~{CPUWR}", 4: "~{VOE}", 5: "DOT2", 6: "CHCLK", 7: "GND",
    8: "NC", 9: "GND", 10: "NC", 11: "GND", 12: "NC", 13: "GND", 14: "VCC"})
add("U9", "74HC21", "74HC21", DIP.format(n=14, w="7.62"), "glue", {
    1: "~{Y0}", 2: "~{Y1}", 3: "NC", 4: "~{Y2}", 5: "~{Y4}", 6: "~{DTACK}", 7: "GND",
    8: "NC", 9: "GND", 10: "GND", 11: "NC", 12: "GND", 13: "GND", 14: "VCC"})

# --- Entrées / sorties
n = {1: "GND", 11: "IOWR", 10: "GND", 20: "VCC"}
n.update({2 + i: "D%d" % i for i in range(8)})
n.update({19 - i: "LEDQ%d" % i for i in range(8)})
add("U10", "74HC574", "74HC574 LED", DIP.format(n=20, w="7.62"), "io", n)
n = {1: "~{IOL}", 19: "~{RD}", 9: "VBL", 10: "GND", 20: "VCC"}
n.update({2 + i: "SW%d" % (i + 1) for i in range(7)})
n.update({18 - i: "D%d" % i for i in range(8)})
add("U11", "74HC541", "74HC541 entrées", DIP.format(n=20, w="7.62"), "io", n)
for i in range(8):
    add("R%d" % (20 + i), "R", "330", "Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal",
        "io", {1: "LEDQ%d" % i, 2: "LEDA%d" % i})
    add("D%d" % (1 + i), "LED", "LED %d" % i, "LED_THT:LED_D3.0mm", "io", {1: "GND", 2: "LEDA%d" % i})
sw = {i: ("SW%d" % i if i <= 7 else "NC") for i in range(1, 9)}
sw.update({17 - i: ("GND" if i <= 7 else "NC") for i in range(1, 9)})
add("SW1", "SW_DIP_x08", "Interrupteurs SW1-SW7",
    "Button_Switch_THT:SW_DIP_SPSTx08_Slide_9.78x22.5mm_W7.62mm_P2.54mm", "io", sw)
for i in range(7):
    add("R%d" % (30 + i), "R", "10k", "Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal",
        "io", {1: "VCC", 2: "SW%d" % (i + 1)})

# --- Vidéo : horloges et compteurs
add("X2", "OSC_DIP14", "25.175 MHz", "Oscillator:Oscillator_DIP-14", "vid",
    {1: "NC", 7: "GND", 8: "PCLK", 14: "VCC"})
add("U13", "74HC163", "74AC163", DIP.format(n=16, w="7.62"), "vid", {
    1: "VCC", 2: "PCLK", 3: "GND", 4: "GND", 5: "GND", 6: "GND", 7: "VCC", 8: "GND",
    9: "VCC", 10: "VCC", 11: "NC", 12: "DOT2", 13: "DOT1", 14: "DOT0", 15: "NC", 16: "VCC"})
add("U14", "74AC10", "74AC10", DIP.format(n=14, w="7.62"), "vid", {
    1: "DOT0", 2: "DOT1", 3: "GND", 4: "GND", 5: "GND", 6: "NC", 7: "GND", 8: "NC",
    9: "GND", 10: "GND", 11: "GND", 12: "~{PE}", 13: "DOT2", 14: "VCC"})
add("U15", "74HC166", "74HC166", DIP.format(n=16, w="7.62"), "vid", {
    1: "GND", 2: "VD0", 3: "VD1", 4: "VD2", 5: "VD3", 6: "GND", 7: "PCLK", 8: "GND",
    9: "VCC", 10: "VD4", 11: "VD5", 12: "VD6", 13: "PIX", 14: "VD7", 15: "~{PE}", 16: "VCC"})
add("U16", "74HC163", "74HC163 H bas", DIP.format(n=16, w="7.62"), "vid", {
    1: "~{HCLR}", 2: "CHCLK", 3: "GND", 4: "GND", 5: "GND", 6: "GND", 7: "VCC", 8: "GND",
    9: "VCC", 10: "VCC", 11: "VA3", 12: "VA2", 13: "VA1", 14: "VA0", 15: "HRCO", 16: "VCC"})
add("U17", "74HC163", "74HC163 H haut", DIP.format(n=16, w="7.62"), "vid", {
    1: "~{HCLR}", 2: "CHCLK", 3: "GND", 4: "GND", 5: "GND", 6: "GND", 7: "VCC", 8: "GND",
    9: "VCC", 10: "HRCO", 11: "NC", 12: "VA6", 13: "VA5", 14: "VA4", 15: "NC", 16: "VCC"})
q = {9: 0, 7: 1, 6: 2, 5: 3, 3: 4, 2: 5, 4: 6, 13: 7, 12: 8, 14: 9}
n = {p: "VA%d" % (7 + b) for p, b in q.items()}
n.update({10: "~{HSYNC}", 11: "VRST", 15: "NC", 1: "NC", 8: "GND", 16: "VCC"})
add("U18", "74HC4040", "74HC4040", DIP.format(n=16, w="7.62"), "vid", n)

# --- Vidéo : PROM de timing
n = mem_addr("SST39SF010A", None, lambda k: "VA%d" % k)
n.update(data_pins("SST39SF010A", lambda k: "T%d" % k))
n.update({1: "NC", 30: "NC", 22: "GND", 24: "GND", 31: "VCC"})
add("U19", "SST39SF010A", "SST39SF010A timing", DIP.format(n=32, w="15.24"), "vid", power("SST39SF010A", n))
n = {1: "GND", 11: "CHCLK", 10: "GND", 20: "VCC"}
n.update({2 + i: "T%d" % i for i in range(8)})
n.update({19: "~{HSYNC}", 18: "~{VSYNC}", 17: "VIS", 16: "~{HCLR}", 15: "VRST", 14: "VBL", 13: "NC", 12: "NC"})
add("U20", "74HC574", "74HC574 timing", DIP.format(n=20, w="7.62"), "vid", n)

# --- Vidéo : multiplexeurs, SRAM, tampon
for k in range(4):
    a = 4 * k
    n = {1: "~{Y4}", 15: "GND", 8: "GND", 16: "VCC",
         2: "A%d" % (a + 1), 3: "VA%d" % a, 4: "MA%d" % a,
         5: "A%d" % (a + 2), 6: "VA%d" % (a + 1), 7: "MA%d" % (a + 1),
         11: "A%d" % (a + 3), 10: "VA%d" % (a + 2), 9: "MA%d" % (a + 2),
         14: "A%d" % (a + 4), 13: "VA%d" % (a + 3), 12: "MA%d" % (a + 3)}
    add("U%d" % (21 + k), "74HC157", "74HC157", DIP.format(n=16, w="7.62"), "vid", n)
n = mem_addr("AS6C1008", None, lambda k: "MA%d" % k)
n.update(data_pins("AS6C1008", lambda k: "VD%d" % k))
n.update({1: "NC", 2: "GND", 22: "GND", 30: "VCC", 24: "~{VOE}", 29: "~{VWE}"})
add("U25", "AS6C1008", "AS6C1008-55", DIP.format(n=32, w="15.24"), "vid", power("AS6C1008", n))
n = {1: "~{RD}", 19: "~{VCPU}", 10: "GND", 20: "VCC"}
n.update({2 + i: "D%d" % i for i in range(8)})
n.update({18 - i: "VD%d" % i for i in range(8)})
add("U26", "74HC245", "74HC245", DIP.format(n=20, w="7.62"), "vid", n)
add("U27", "74HC32", "74HC32", DIP.format(n=14, w="7.62"), "vid", {
    1: "~{Y4}", 2: "~{LDS}", 3: "~{VCPU}", 4: "~{Y4}", 5: "R/~{W}", 6: "~{CPUWR}", 7: "GND",
    8: "~{VWE}", 9: "~{CPUWR}", 10: "~{LDS}", 11: "NC", 12: "GND", 13: "GND", 14: "VCC"})
add("U28", "74HC08", "74HC08", DIP.format(n=14, w="7.62"), "vid", {
    1: "PIX", 2: "VIS", 3: "VID", 4: "VID", 5: "JR", 6: "RED", 7: "GND",
    8: "GRN", 9: "VID", 10: "JG", 11: "BLU", 12: "VID", 13: "JB", 14: "VCC"})

# --- Vidéo : sortie
RFP = "Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal"
for ref, val, a, b in (("R1", "470", "RED", "VGA_R"), ("R2", "470", "GRN", "VGA_G"), ("R3", "470", "BLU", "VGA_B"),
                       ("R4", "100", "~{HSYNC}", "VGA_HS"), ("R5", "100", "~{VSYNC}", "VGA_VS"),
                       ("R6", "10k", "VCC", "JR"), ("R7", "10k", "VCC", "JG"), ("R8", "10k", "VCC", "JB")):
    add(ref, "R", val, RFP, "out", {1: a, 2: b})
for ref, net in (("JP1", "JR"), ("JP2", "JG"), ("JP3", "JB")):
    add(ref, "Jumper", "Couper " + {"JR": "rouge", "JG": "vert", "JB": "bleu"}[net],
        "Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical", "out", {1: net, 2: "GND"})
PIN_NAMES["DE15_HD"] = {0: "SHIELD", 1: "R", 2: "G", 3: "B", 4: "ID2", 5: "GND", 6: "R_GND", 7: "G_GND",
                        8: "B_GND", 9: "KEY", 10: "SYNC_GND", 11: "ID0", 12: "ID1", 13: "HSYNC",
                        14: "VSYNC", 15: "ID3"}
add("J1", "DE15_HD", "VGA",
    "Connector_Dsub:DSUB-15-HD_Female_Horizontal_P2.29x1.98mm_EdgePinOffset3.03mm_Housed_MountingHolesOffset4.94mm",
    "out", {0: "GND", 1: "VGA_R", 2: "VGA_G", 3: "VGA_B", 4: "NC", 5: "GND", 6: "GND", 7: "GND", 8: "GND",
            9: "NC", 10: "GND", 11: "NC", 12: "NC", 13: "VGA_HS", 14: "VGA_VS", 15: "NC"})

# --- Alimentation et découplage
add("J2", "BarrelJack", "5V regule", "Connector_BarrelJack:BarrelJack_Horizontal", "pwr",
    {1: "VCC", 2: "GND", 3: "GND"})
add("C1", "CP", "47u", "Capacitor_THT:CP_Radial_D5.0mm_P2.00mm", "pwr", {1: "VCC", 2: "GND"})
add("C2", "CP", "47u", "Capacitor_THT:CP_Radial_D5.0mm_P2.00mm", "pwr", {1: "VCC", 2: "GND"})

DECOUPLED = [c["ref"] for c in COMPONENTS if c["ref"].startswith(("U", "X"))]
for i, ref in enumerate(DECOUPLED):
    add("C%d" % (10 + i), "C", "100n", "Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P5.00mm", "dec",
        {1: "VCC", 2: "GND"})
DECOUPLING_FOR = {"C%d" % (10 + i): ref for i, ref in enumerate(DECOUPLED)}

POWER_OUT_SYMBOLS = {"BarrelJack"}


def nets():
    out = {}
    for c in COMPONENTS:
        for p, n in c["nets"].items():
            if n != "NC":
                out.setdefault(n, []).append((c["ref"], str(p)))
    return out


if __name__ == "__main__":
    N = nets()
    print(len(COMPONENTS), "composants,", len(N), "nets")
    for n, m in sorted(N.items()):
        if len(m) < 2:
            print("net a une seule broche :", n, m)
