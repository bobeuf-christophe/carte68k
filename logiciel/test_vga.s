VRAM    equ   $800001          ; octet vidéo 0 (adresses impaires)
LIGNE   equ   256              ; 128 octets vidéo = 256 adresses
IO      equ   $400001

        org   0
        dc.l  $00210000        ; pile en haut de la RAM
        dc.l  start            ; PC au reset

        org   $400
start:  lea   VRAM,a0          ; efface les 64 Ko de vidéo
        move.w #$FFFF,d0
efface: clr.b (a0)
        addq.l #2,a0
        dbra  d0,efface

        lea   VRAM,a0          ; lignes du haut et du bas
        lea   VRAM+LIGNE*479,a1
        moveq #79,d0
horiz:  move.b #$FF,(a0)
        move.b #$FF,(a1)
        addq.l #2,a0
        addq.l #2,a1
        dbra  d0,horiz

        lea   VRAM,a0          ; colonnes de gauche et de droite
        lea   VRAM+2*79,a1
        move.w #479,d0
vert:   or.b  #$80,(a0)
        or.b  #$01,(a1)
        lea   LIGNE(a0),a0
        lea   LIGNE(a1),a1
        dbra  d0,vert

boucle: move.b IO,d0           ; bit 7 = VBL
        move.b d0,IO
        bra.s boucle
