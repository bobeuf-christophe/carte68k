# -*- coding: utf-8 -*-
"""Netlist de la version CMS compacte de la carte 68000 + VGA TTL.

Mêmes fonctions que netlist.py (version traversante), avec :
- 68000 en PLCC-68 soudé (MC68HC000FN), plus d'emplacement DIP-64 ;
- ROM : 2x SST39SF010A sur supports PLCC-32 (128 Ko chacune, 256 Ko au total) ;
- PROM de timing : SST39SF010A en TSOP-32, programmée avant soudure ;
- RAM : 62256 en SOIC-28 300 mil, mémoire vidéo AS6C1008 en SOP-32 450 mil ;
- logique en TSSOP, passifs et LED en 0603, oscillateurs 5 x 3,2 mm ;
- alimentation 5 V par USB-C (alimentation seule) avec fusible réarmable.
"""
import netlist as BASE

PIN_NAMES = dict(BASE.PIN_NAMES)
PIN_NAMES["OSC_SMD4"] = {1: "EN", 2: "GND", 3: "OUT", 4: "VCC"}
PIN_NAMES["SST39SF010A_TSOP32"] = BASE.names(
    "A11", "A9", "A8", "A13", "A14", "NC", "~{WE}", "VCC", "NC", "A16", "A15", "A12", "A7", "A6", "A5", "A4",
    "A3", "A2", "A1", "A0", "DQ0", "DQ1", "DQ2", "GND", "DQ3", "DQ4", "DQ5", "DQ6", "DQ7", "~{CE}", "A10", "~{OE}")
PIN_NAMES["USB_C_PWR"] = {"A1": "GND", "A4": "VBUS", "A5": "CC1", "A6": "D+", "A7": "D-", "A8": "SBU1",
                          "A9": "VBUS", "A12": "GND", "B1": "GND", "B4": "VBUS", "B5": "CC2", "B6": "D+",
                          "B7": "D-", "B8": "SBU2", "B9": "VBUS", "B12": "GND", "S1": "SHIELD"}
PIN_NAMES["Polyfuse"] = BASE.names("1", "2")
PIN_NAMES["PWR_FLAG"] = {1: "~"}

POWER_OUT_SYMBOLS = {"PWR_FLAG"}
COMPONENTS = []

TSSOP = {14: "Package_SO:TSSOP-14_4.4x5mm_P0.65mm", 16: "Package_SO:TSSOP-16_4.4x5mm_P0.65mm",
         20: "Package_SO:TSSOP-20_4.4x6.5mm_P0.65mm"}
R0603 = "Resistor_SMD:R_0603_1608Metric"
C0603 = "Capacitor_SMD:C_0603_1608Metric"


def add(ref, sym, value, fp, group, nets, side="top", virtual=False):
    pins = PIN_NAMES[sym]
    assert set(nets) == set(pins), (ref, sorted(set(map(str, pins)) ^ set(map(str, nets))))
    COMPONENTS.append(dict(ref=ref, sym=sym, value=value, fp=fp, group=group, nets=dict(nets),
                           side=side, virtual=virtual))


def by_name(sym, f):
    """nets d'après le nom des broches : f(nom) -> net ou None."""
    out = {}
    for p, n in PIN_NAMES[sym].items():
        v = f(n)
        if v is not None:
            out[p] = v
    return out


def addr_data(sym, a_src, d_src):
    def f(n):
        if n in ("VCC", "GND"):
            return n
        if n == "NC":
            return "NC"
        if n.startswith("A") and n[1:].isdigit():
            return a_src(int(n[1:]))
        if n.startswith("DQ"):
            return d_src(int(n[2:]))
        if n.startswith("D") and n[1:].isdigit():
            return d_src(int(n[1:]))
        return None
    return by_name(sym, f)


# ------------------------------------------------------------ processeur
cpu = {p: ("NC" if s in ("NC", "A18", "A19", "A20") else BASE.CPU_NET.get(s, s)) for p, s in BASE.CPU_PLCC.items()}
add("U1", "MC68000_PLCC68", "MC68HC000FN8", "Package_LCC:PLCC-68_24.2x24.2mm_P1.27mm", "cpu", cpu)
add("X1", "OSC_SMD4", "8 MHz 5V", "Oscillator:Oscillator_SMD_EuroQuartz_XO53-4Pin_5.0x3.2mm", "cpu",
    {1: "VCC", 2: "GND", 3: "CLK8", 4: "VCC"})
add("U12", "DS1813", "DS1813R-5", "Package_TO_SOT_SMD:SOT-23", "cpu", {1: "~{RESET}", 2: "VCC", 3: "GND"})
add("SW8", "SW_Push", "RESET", "Button_Switch_SMD:SW_SPST_PTS810", "cpu", {1: "~{RESET}", 2: "GND"})
for i, sig in enumerate(["~{BGACK}", "~{BR}", "~{BERR}", "~{VPA}", "~{IPL2}", "~{IPL1}", "~{IPL0}"]):
    add("R%d" % (10 + i), "R", "10k", R0603, "cpu", {1: "VCC", 2: sig}, side="bottom")

# ------------------------------------------------------------ ROM / RAM
for ref, off, nm in (("U2", 8, "haute"), ("U3", 0, "basse")):
    n = addr_data("SST39SF010A", lambda k: "A%d" % (k + 1), lambda k, o=off: "D%d" % (k + o))
    n.update({22: "~{Y0}", 24: "~{RD}", 31: "VCC"})
    add(ref, "SST39SF010A", "SST39SF010A ROM " + nm, "Package_LCC:PLCC-32_THT-Socket", "mem", n)
for ref, off, cs in (("U4", 8, "~{RAMH}"), ("U5", 0, "~{RAML}")):
    n = addr_data("62256", lambda k: "A%d" % (k + 1), lambda k, o=off: "D%d" % (k + o))
    n.update({20: cs, 22: "~{RD}", 27: "R/~{W}"})
    add(ref, "62256", "CY62256NLL-55SNXI", "Package_SO:SOIC-28W_7.5x17.9mm_P1.27mm", "mem", n)

# ------------------------------------------------------------ logique, E/S, vidéo : mêmes nets
SMD_FP = {
    "U6": TSSOP[16], "U7": TSSOP[14], "U8": TSSOP[14], "U9": TSSOP[14], "U10": TSSOP[20], "U11": TSSOP[20],
    "U13": TSSOP[16], "U14": TSSOP[14], "U15": TSSOP[16], "U16": TSSOP[16], "U17": TSSOP[16], "U18": TSSOP[16],
    "U20": TSSOP[20], "U21": TSSOP[16], "U22": TSSOP[16], "U23": TSSOP[16], "U24": TSSOP[16],
    "U25": "Package_SO:SSOP-32_11.305x20.495mm_P1.27mm", "U26": TSSOP[20], "U27": TSSOP[14], "U28": TSSOP[14],
}
base = {c["ref"]: c for c in BASE.COMPONENTS}
for ref in ("U6", "U7", "U8", "U9", "U10", "U11"):
    c = base[ref]
    add(ref, c["sym"], c["value"], SMD_FP[ref], "glue" if ref in ("U6", "U7", "U8", "U9") else "io", c["nets"])
for i in range(8):
    add("R%d" % (20 + i), "R", "330", R0603, "io", base["R%d" % (20 + i)]["nets"])
    add("D%d" % (1 + i), "LED", "LED %d" % i, "LED_SMD:LED_0603_1608Metric", "io", base["D%d" % (1 + i)]["nets"])
add("SW1", "SW_DIP_x08", "Interrupteurs SW1-SW7",
    "Button_Switch_SMD:SW_DIP_SPSTx08_Slide_Omron_A6H-8101_W6.15mm_P1.27mm", "io", base["SW1"]["nets"])
for i in range(7):
    add("R%d" % (30 + i), "R", "10k", R0603, "io", base["R%d" % (30 + i)]["nets"], side="bottom")

add("X2", "OSC_SMD4", "25.175 MHz 5V", "Oscillator:Oscillator_SMD_EuroQuartz_XO53-4Pin_5.0x3.2mm", "vid",
    {1: "VCC", 2: "GND", 3: "PCLK", 4: "VCC"})
for ref in ("U13", "U14", "U15", "U16", "U17", "U18"):
    c = base[ref]
    add(ref, c["sym"], c["value"], SMD_FP[ref], "vid", c["nets"])
n = addr_data("SST39SF010A_TSOP32", lambda k: "VA%d" % k, lambda k: "T%d" % k)
n.update(by_name("SST39SF010A_TSOP32", lambda nm: {"~{CE}": "GND", "~{OE}": "GND", "~{WE}": "VCC"}.get(nm)))
add("U19", "SST39SF010A_TSOP32", "SST39SF010A-70 TSOP timing", "Package_SO:TSOP-I-32_12.4x8mm_P0.5mm", "vid", n)
for ref in ("U20", "U21", "U22", "U23", "U24", "U25", "U26", "U27", "U28"):
    c = base[ref]
    add(ref, c["sym"], c["value"] if ref != "U25" else "AS6C1008-55SIN", SMD_FP[ref], "vid", c["nets"])

for ref in ("R1", "R2", "R3", "R4", "R5", "R6", "R7", "R8"):
    c = base[ref]
    add(ref, "R", c["value"], R0603, "out", c["nets"])
for ref in ("JP1", "JP2", "JP3"):
    c = base[ref]
    add(ref, "Jumper", c["value"], "Jumper:SolderJumper-2_P1.3mm_Open_Pad1.0x1.5mm", "out", c["nets"])
add("J1", "DE15_HD", "VGA", base["J1"]["fp"], "out", base["J1"]["nets"])

# ------------------------------------------------------------ alimentation USB-C
usb = {p: "NC" for p in PIN_NAMES["USB_C_PWR"]}
usb.update({"A4": "VBUS", "A9": "VBUS", "B4": "VBUS", "B9": "VBUS", "A1": "GND", "A12": "GND",
            "B1": "GND", "B12": "GND", "S1": "GND", "A5": "CC1", "B5": "CC2"})
add("J2", "USB_C_PWR", "USB-C alim 5V", "Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12", "pwr", usb)
add("F1", "Polyfuse", "500mA reamorcable", "Fuse:Fuse_1206_3216Metric", "pwr", {1: "VBUS", 2: "VCC"})
add("R40", "R", "5.1k", R0603, "pwr", {1: "CC1", 2: "GND"})
add("R41", "R", "5.1k", R0603, "pwr", {1: "CC2", 2: "GND"})
add("C1", "C", "10u", "Capacitor_SMD:C_1206_3216Metric", "pwr", {1: "VCC", 2: "GND"})
add("C2", "C", "10u", "Capacitor_SMD:C_1206_3216Metric", "pwr", {1: "VCC", 2: "GND"})
add("#FLG1", "PWR_FLAG", "PWR_FLAG", "", "pwr", {1: "VCC"}, virtual=True)
add("#FLG2", "PWR_FLAG", "PWR_FLAG", "", "pwr", {1: "GND"}, virtual=True)

DECOUPLED = [c["ref"] for c in COMPONENTS if c["ref"].startswith(("U", "X"))]
DECOUPLING_FOR = {}
for i, ref in enumerate(DECOUPLED):
    add("C%d" % (10 + i), "C", "100n", C0603, "dec", {1: "VCC", 2: "GND"}, side="bottom")
    DECOUPLING_FOR["C%d" % (10 + i)] = ref


def nets():
    out = {}
    for c in COMPONENTS:
        if c["virtual"]:
            continue
        for p, n in c["nets"].items():
            if n != "NC":
                out.setdefault(n, []).append((c["ref"], str(p)))
    return out


if __name__ == "__main__":
    N = nets()
    real = [c for c in COMPONENTS if not c["virtual"]]
    print(len(real), "composants,", len(N), "nets")
    for n, m in sorted(N.items()):
        if len(m) < 2:
            print("net a une seule broche :", n, m)
