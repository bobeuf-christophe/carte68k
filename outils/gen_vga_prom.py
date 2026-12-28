# gen_vga_prom.py : adresse = V0-V9 (bits 7-16) + H0-H6 (bits 0-6)
rom = bytearray(131072)
for v in range(1024):
    for h in range(128):
        hsync_n = 0 if 82 <= h <= 93 else 1
        vsync_n = 0 if 490 <= v <= 491 else 1
        vis     = 1 if (h < 80 and v < 480) else 0
        hclr_n  = 0 if (h == 98 or h >= 100) else 1   # >= 100 : démarrage
        vrst    = 1 if v >= 525 else 0
        vbl     = 1 if v >= 480 else 0
        rom[(v << 7) | h] = (hsync_n | vsync_n << 1 | vis << 2 | hclr_n << 3
                             | vrst << 4 | vbl << 5 | 0xC0)
open("rom/vga_timing.bin", "wb").write(rom)
