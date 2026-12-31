# -*- coding: utf-8 -*-
"""Symbole de la bibliothèque standard KiCad utilisé pour chaque type de composant.
None = symbole du projet (bibliothèque carte68k), faute d'équivalent standard."""
STD = {
    "74HC32": ("74xx", "74LS32"), "74HC08": ("74xx", "74LS08"), "74HC04": ("74xx", "74HC04"),
    "74HC21": ("74xx", "74LS21"), "74AC10": ("74xx", "74LS10"), "74HC138": ("74xx", "74HC138"),
    "74HC574": ("74xx", "74LS574"), "74HC541": ("74xx", "74LS541"), "74HC245": ("74xx", "74HC245"),
    "74HC163": ("74xx", "74LS163"), "74HC166": ("74xx", "74LS166"), "74HC4040": ("4xxx", "4040"),
    "74HC157": ("74xx", "74LS157"), "27C256": ("Memory_EPROM", "27C256"), "62256": ("Memory_RAM", "HM62256BLP"),
    "SST39SF010A": ("Memory_Flash", "SST39SF010"), "AS6C1008": ("Memory_RAM", "628128_DIP32_SSOP32"),
    "MC68000_DIP64": ("CPU_NXP_68000", "68000D"), "MC68000_PLCC68": ("CPU_NXP_68000", "MC68000FN"),
    "OSC_DIP14": ("Oscillator", "ACO-xxxMHz"), "R": ("Device", "R"), "C": ("Device", "C"),
    "CP": ("Device", "C_Polarized"), "LED": ("Device", "LED"), "SW_Push": ("Switch", "SW_Push"),
    "SW_DIP_x08": ("Switch", "SW_DIP_x08"), "Jumper": ("Jumper", "Jumper_2_Open"),
    "BarrelJack": ("Connector", "Barrel_Jack_Switch"), "DE15_HD": ("Connector", "DE15_Receptacle_HighDensity_MountingHoles"),
    "Polyfuse": ("Device", "Polyfuse"), "PWR_FLAG": ("power", "PWR_FLAG"),
    "USB_C_PWR": ("Connector", "USB_C_Receptacle_USB2.0_16P"),
    "DS1813": None, "OSC_SMD4": ("Oscillator", "ASE-xxxMHz"), "SST39SF010A_TSOP32": None,
}
