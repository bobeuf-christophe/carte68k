rom=open("rom/vga_timing.bin","rb").read()
# simulate: register q latched at each CHCLK from rom[addr]; h 163 clears when q.hclr_n==0; v counts on falling /hsync, async reset when q.vrst
h,v=57,700; q=0xFF; lines=0; hs_falls=0; frames=[]; cnt=0
prev_hs=1; vs_prev=1; t=0; last=None
for step in range(800*525*3):
    d=rom[(v<<7)|h]
    # edge: counter updates using current q, register latches d
    h = 0 if not (q>>3)&1 else (h+1)&127
    q=d
    hs=q&1
    if prev_hs==1 and hs==0: v=(v+1)&1023
    prev_hs=hs
    if (q>>4)&1: v=0
    vs=(q>>1)&1
    if vs_prev==1 and vs==0:
        if last is not None: frames.append(step-last)
        last=step
    vs_prev=vs
print(frames, [f/100 for f in frames])
