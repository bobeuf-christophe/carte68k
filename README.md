# Carte d’étude 68000 avec sortie VGA en logique TTL

28 décembre 2026 (mis à jour le 1er janvier 2027)

## Vue d’ensemble

La carte associe un 68000 à 8 MHz, 64 Ko de ROM, 64 Ko de RAM, 8 LED, 7 interrupteurs et une sortie VGA 640 × 480 monochrome à 60 Hz. La vidéo est entièrement en logique 74HC/74AC, sans FPGA ni microcontrôleur. La carte compte 28 circuits intégrés.

![Les mêmes compteurs adressent la PROM de timing et la mémoire vidéo](docs/schema_bloc.png)

Les compteurs H et V donnent une seule adresse vidéo. Elle sert à la fois à lire les synchros dans la PROM et les pixels dans la SRAM. Le processeur prend la place des compteurs pendant ses accès à la mémoire vidéo.

## Plan mémoire

Le 74HC138 découpe l’espace de 16 Mo en 8 blocs de 2 Mo à partir de A21–A23. Chaque circuit se répète en miroir dans tout son bloc.

| Bloc | Sortie du 138 | Adresses | Contenu |
| --- | --- | --- | --- |
| 0 | /Y0 | `$000000`–`$1FFFFF` | ROM 64 Ko (2× 27C256), vecteurs de reset en `$000000` |
| 1 | /Y1 | `$200000`–`$3FFFFF` | RAM 64 Ko (2× 62256) |
| 2 | /Y2 | `$400000`–`$5FFFFF` | E/S à `$400001` : LED en écriture, interrupteurs + VBL en lecture |
| 3 | /Y3 | `$600000`–`$7FFFFF` | Libre (extension) |
| 4 | /Y4 | `$800000`–`$9FFFFF` | Mémoire vidéo 64 Ko, octets impairs `$800001`–`$81FFFF` |
| 5–7 | /Y5–/Y7 | `$A00000`–`$FFFFFF` | Libres |

La mémoire vidéo est sur D0–D7 : un octet vidéo toutes les deux adresses. Une ligne d’écran occupe 128 octets vidéo, dont 80 visibles, soit 256 adresses du processeur. L’octet qui contient le pixel (x, y) est à l’adresse :

```latex
A = \mathrm{800001_{16}} + 2 \times (128 \times y + \lfloor x / 8 \rfloor)
```

Le pixel est le bit 7 − (x mod 8) : le bit 7 est le pixel de gauche. Un bit à 1 allume le pixel.

Un accès à un bloc libre bloque le processeur, car personne ne répond /DTACK et il n’y a pas d’erreur de bus.

## Processeur, horloge et reset

U1 est un MC68000 en DIP-64 à 8 MHz (MC68000P8, ou MC68HC000 en CMOS). X1 est un oscillateur 8 MHz en boîtier 4 broches (1 = NC, 7 = GND, 8 = sortie, 14 = +5 V). U12 est un DS1813 en TO-92 (1 = /RST, 2 = VCC, 3 = GND) : il tient le reset au moins 150 ms à la mise sous tension et sert aussi d’anti-rebond pour le bouton.

| Broche U1 | Signal | Connexion |
| --- | --- | --- |
| 14, 49 | VCC | +5 V |
| 16, 53 | GND | Masse |
| 15 | CLK | X1.8 |
| 18, 17 | /RESET, /HALT | Reliées ensemble à U12.1 et au bouton reset (vers la masse) |
| 6 | /AS | U6.4 |
| 7 | /UDS | U7.1 |
| 8 | /LDS | U7.5, U7.10, U27.2, U27.10 |
| 9 | R/W | U8.1, U4.27, U5.27, U7.13, U27.5 |
| 10 | /DTACK | U9.6 |
| 13, 12, 22, 21 | /BR, /BGACK, /BERR, /VPA | 10 kΩ vers +5 V |
| 23, 24, 25 | /IPL2, /IPL1, /IPL0 | 10 kΩ vers +5 V |
| 11, 19, 20 | /BG, /VMA, E | Non connectées |
| 26, 27, 28 | FC2, FC1, FC0 | Non connectées |
| 29–48 | A1–A20 | Bus d’adresses (A1 = 29 … A20 = 48, dans l’ordre) |
| 50, 51, 52 | A21, A22, A23 | U6.1, U6.2, U6.3 |
| 5, 4, 3, 2, 1, 64, 63, 62 | D0–D7 | Bus de données bas |
| 61, 60, 59, 58, 57, 56, 55, 54 | D8–D15 | Bus de données haut |

Comme /HALT est relié à /RESET, il ne faut pas utiliser l’instruction RESET : elle redémarrerait le processeur.

## 68000 en DIP-64 ou en PLCC-68

La carte porte les deux empreintes côte à côte, câblées sur les mêmes pistes : on monte soit un 68000 en DIP-64, soit un 68000 en PLCC-68 sur son support. Jamais les deux à la fois. Le reste du schéma ne change pas, car les deux boîtiers ont les mêmes signaux.

| Signaux | Broches DIP-64 | Broches PLCC-68 |
| --- | --- | --- |
| D4, D3, D2, D1, D0 | 1–5 | 1–5 |
| /AS, /UDS, /LDS, R/W, /DTACK | 6–10 | 6–10 |
| /BG, /BGACK, /BR | 11–13 | 11–13 |
| VCC | 14, 49 | 14, 52 |
| CLK | 15 | 15 |
| GND | 16, 53 | 16, 17, 56, 57 |
| /HALT, /RESET, /VMA, E, /VPA, /BERR | 17–22 | 19–24 |
| /IPL2, /IPL1, /IPL0 | 23–25 | 25–27 |
| FC2, FC1, FC0 | 26–28 | 28–30 |
| A1–A20 | 29–48 | 32–51 |
| A21, A22, A23 | 50–52 | 53–55 |
| D15–D8 | 54–61 | 58–65 |
| D7, D6, D5 | 62–64 | 66–68 |
| Non connectées | — | 18, 31 |

Règles de câblage :

- Chaque signal relie la broche DIP et la broche PLCC de la même ligne du tableau. Les listes restent dans le même ordre : A1 = DIP 29 = PLCC 32, A2 = DIP 30 = PLCC 33, et ainsi de suite.
- Les quatre masses (16, 17, 56, 57) et les deux VCC (14, 52) du PLCC sont toutes reliées. Un condensateur de 100 nF va au plus près de chaque paire VCC/GND des deux empreintes.
- La broche 31 du PLCC reste en l’air : selon l’errata de Motorola, elle porte A0 sur les versions qui en ont une, comme le 68HC001.
- La broche 1 du PLCC est au milieu d’un côté, et non dans un coin. Le support traversant porte un détrompeur : sur la sérigraphie, marquer « une seule puce » entre les deux empreintes.
- À 8 MHz, les pistes en double ne posent pas de problème si les deux empreintes sont proches l’une de l’autre.

Puces possibles en PLCC : MC68000FN8, FN10 ou FN12, ou MC68HC000FN8 à FN20 en CMOS, qui consomme beaucoup moins. Il faut ajouter à la nomenclature un support PLCC-68 traversant. Le quartz reste à 8 MHz quelle que soit la vitesse de la puce.

Sources du brochage PLCC : [errata du manuel M68000 (NXP)](https://www.nxp.jp/docs/en/reference-manual/MC68000UMAD.pdf), qui corrige les broches 13, 14 et 31, et le symbole MC68000\_PLCC68 de l’adaptateur [Amiga-A600-68k-PLCC2DIP](https://github.com/LemaruX/Amiga-A600-68k-PLCC2DIP), dont le brochage DIP correspond à celui de ce document.

## ROM et RAM du programme

Quatre circuits de 32 Ko forment deux mots de 16 bits. U2 (ROM) et U4 (RAM) sont la moitié haute, sur D8–D15, aux adresses paires. U3 (ROM) et U5 (RAM) sont la moitié basse, sur D0–D7, aux adresses impaires. Le 68000 n’a pas de broche A0 : sa ligne A1 va sur A0 des mémoires.

| Signal mémoire | Broche 27C256 (U2, U3) | Broche 62256 (U4, U5) | Relier à |
| --- | --- | --- | --- |
| A0–A7 | 10, 9, 8, 7, 6, 5, 4, 3 | 10, 9, 8, 7, 6, 5, 4, 3 | A1–A8 du 68000 |
| A8, A9, A10, A11 | 25, 24, 21, 23 | 25, 24, 21, 23 | A9, A10, A11, A12 |
| A12, A13 | 2, 26 | 2, 26 | A13, A14 |
| A14 | 27 | 1 | A15 |
| D0–D7 | 11, 12, 13, 15, 16, 17, 18, 19 | 11, 12, 13, 15, 16, 17, 18, 19 | D8–D15 (U2, U4) ou D0–D7 (U3, U5) |
| /CE | 20 | 20 | ROM : /Y0 (U6.15). RAM haute : U7.3. RAM basse : U7.6 |
| /OE | 22 | 22 | /RD (U8.2) |
| /WE | — | 27 | R/W (U1.9) |
| VPP | 1 | — | +5 V |
| VCC, GND | 28, 14 | 28, 14 | +5 V, masse |

Pour programmer les ROM, on coupe le binaire en deux fichiers : les octets pairs pour U2, les octets impairs pour U3. Avec srec\_cat : `srec_cat prog.bin -binary -split 2 0 -o haute.bin -binary` puis la même commande avec `-split 2 1` pour basse.bin.

Une écriture d’un seul octet ne sélectionne que la RAM concernée, car /UDS et /LDS entrent dans ses /CE.

## Décodage d’adresses et logique de colle

Toutes les zones décodées répondent sans état d’attente : /DTACK passe à 0 dès qu’une sortie du 74HC138 est active. Il faut donc des mémoires de 150 ns ou plus rapides.

U6 (74HC138) : A (1) = A21, B (2) = A22, C (3) = A23, /G2A (4) = /AS, /G2B (5) = masse, G1 (6) = +5 V. Sorties utilisées : /Y0 (15), /Y1 (14), /Y2 (13), /Y4 (11). Les sorties /Y3 (12), /Y5 (10), /Y6 (9) et /Y7 (7) restent libres.

| Circuit | Porte (broches) | Entrées | Sortie | Rôle |
| --- | --- | --- | --- | --- |
| U7 74HC32 | 1, 2 → 3 | /Y1, /UDS | /CE RAM haute | U4.20 |
| U7 74HC32 | 4, 5 → 6 | /Y1, /LDS | /CE RAM basse | U5.20 |
| U7 74HC32 | 9, 10 → 8 | /Y2, /LDS | /IOL | U11.1 et U7.12 |
| U7 74HC32 | 12, 13 → 11 | /IOL, R/W | Horloge LED | U10.11 |
| U8 74HC04 | 1 → 2 | R/W | /RD | /OE des ROM et RAM, U11.19, U26.1 |
| U8 74HC04 | 3 → 4 | /CPUWR (U27.6) | /VOE | U25.24 (vidéo) |
| U8 74HC04 | 5 → 6 | DOT2 (U13.12) | CHCLK | Horloge octet (vidéo) |
| U9 74HC21 | 1, 2, 4, 5 → 6 | /Y0, /Y1, /Y2, /Y4 | /DTACK | U1.10 |

Entrées inutilisées à la masse : U8.9, U8.11, U8.13, et U9.9, U9.10, U9.12, U9.13.

Le 74HC21 remplace le 74HC11 de la version sans vidéo, car /DTACK doit maintenant combiner quatre sélections.

## Entrées et sorties

Le port est à l’adresse `$400001` : une écriture allume les 8 LED, une lecture renvoie 7 interrupteurs et le signal VBL de la vidéo.

**U10 74HC574, sorties LED.** D0–D7 (2–9) = D0–D7 du 68000. CLK (11) = U7.11 : le front montant à la fin de l’écriture mémorise l’octet. /OE (1) = masse. Q0–Q7 (19 → 12) vont chacune vers une LED par une résistance de 330 Ω, cathode à la masse. VCC 20, GND 10.

**U11 74HC541, entrées.** /OE1 (1) = /IOL (U7.8), /OE2 (19) = /RD (U8.2). A1–A7 (2–8) reçoivent les interrupteurs SW1–SW7, avec une résistance de 10 kΩ vers +5 V et l’interrupteur vers la masse. A8 (9) reçoit VBL (U20.14). Y1–Y8 (18 → 11) = D0–D7. VCC 20, GND 10.

| Bit lu en `$400001` | Source |
| --- | --- |
| 0–6 | Interrupteurs SW1–SW7 (0 = fermé) |
| 7 | VBL : 1 pendant le retour de trame, lignes 480 à 524 |

## Sortie VGA : principe

La carte affiche une image monochrome de 640 × 480 pixels à 60 Hz, le mode VGA standard que tous les écrans reconnaissent. L’image occupe 38 400 octets dans une SRAM de 128 Ko, dont 64 Ko servent.

**Horloges.** Un oscillateur de 25,175 MHz donne l’horloge pixel. Un 74AC163 la divise par 8 : chaque groupe de 8 pixels est un « octet », cadencé par CHCLK à 3,147 MHz.

**Compteurs.** Deux 74HC163 comptent les octets d’une ligne, de 0 à 99 (H0–H6). Un 74HC4040 compte les lignes, de 0 à 524 (V0–V9). Leurs sorties forment l’adresse vidéo : H0–H6 en bits 0–6 et V0–V8 en bits 7–15. Chaque ligne commence donc tous les 128 octets, ce qui évite toute multiplication.

**PROM de timing.** Au lieu d’une dizaine de portes de décodage, une mémoire flash de 128 Ko reçoit H0–H6 et V0–V9 et donne directement les signaux de synchronisation. Un 74HC574 les recopie à chaque front de CHCLK, ce qui supprime les parasites. C’est la méthode des cartes d’arcade de l’époque. Le fichier à programmer est produit par le script de la section Programme de test.

| Sortie du 574 | Actif quand | Rôle |
| --- | --- | --- |
| Q0 /HSYNC | 0 pour H = 82 à 93 | Synchro ligne, et horloge du compteur de lignes |
| Q1 /VSYNC | 0 pour V = 490 et 491 | Synchro trame |
| Q2 VIS | 1 pour H < 80 et V < 480 | Zone visible |
| Q3 /HCLR | 0 pour H = 98 | Remise à 0 synchrone des 74HC163, qui comptent donc 0 à 99 |
| Q4 VRST | 1 pour V ≥ 525 | Remise à 0 du 4040, pendant environ 300 ns |
| Q5 VBL | 1 pour V ≥ 480 | Bit 7 du port d’entrée |

| Timing | Visible | Palier avant | Synchro | Palier arrière | Total |
| --- | --- | --- | --- | --- | --- |
| Horizontal (octets de 8 pixels) | 80 | 2 | 12 | 6 | 100 = 31,47 kHz |
| Vertical (lignes) | 480 | 10 | 2 | 33 | 525 = 59,94 Hz |

**Pixels.** À chaque fin d’octet, le 74HC166 charge l’octet lu dans la SRAM, puis le sort bit par bit au rythme de l’horloge pixel, bit 7 en premier. Un 74HC08 combine le pixel avec VIS et l’envoie sur R, V et B par des résistances de 470 Ω. Trois cavaliers choisissent la couleur : blanc, vert, ambre, etc.

**Décalage d’un octet.** L’octet de la colonne c est lu pendant que le compteur vaut c, puis affiché pendant que le compteur vaut c + 1. Les sorties du 574 ont exactement le même retard, donc l’image et les synchros restent alignées.

**Partage avec le processeur.** Quatre 74HC157 choisissent l’adresse de la SRAM. Au repos, ils prennent l’adresse vidéo. Quand /Y4 passe à 0, ils prennent A1–A16 du 68000, et un 74HC245 relie la SRAM à D0–D7. Le processeur n’attend jamais. En contrepartie, l’affichage montre quelques pixels parasites pendant ses accès, comme la « neige » des premières cartes CGA. Pour l’éviter, on écrit pendant que VBL vaut 1.

## Sortie VGA : fonctionnement en schémas

La vidéo tient en trois rythmes emboîtés : le pixel (39,7 ns), l’octet de 8 pixels (317,8 ns) et la ligne de 100 octets (31,78 µs). Le schéma montre qui fabrique quoi, puis les chronogrammes montrent les signaux à chacune de ces échelles.

### Le chemin du signal

![Les compteurs H et V adressent à la fois la PROM des synchros et la SRAM des pixels](docs/video_chemin.png)

En haut, les compteurs lisent la PROM, dont le registre tire les synchros et VIS. En bas, les mêmes compteurs lisent la SRAM, octet par octet : le 74HC166 envoie les 8 pixels un par un, et la porte ET les éteint hors de la zone visible. Quand le 68000 accède à la mémoire vidéo (/Y4 à 0), les multiplexeurs prennent son adresse A1–A16 et le 74HC245 relie ses données.

### Un octet, pixel par pixel

![Le 74HC166 charge un octet quand /PE vaut 0, au front qui termine chaque groupe de 8 pixels](docs/video_chrono_octet.png)

Le compteur U13 avance à chaque pixel. Au 8e pixel (DOT = 7), /PE passe à 0 : au front suivant, le 74HC166 prend l’octet que la SRAM présente depuis environ 95 ns, et CHCLK fait avancer le compteur H. La SRAM a donc presque tout l’octet suivant, 8 × 39,7 = 318 ns, pour lire la nouvelle adresse.

### Une ligne

![Une ligne dure 100 octets, soit 31,78 µs : 80 visibles, puis 20 de retour dont 12 de synchro](docs/video_chrono_ligne.png)

Pendant les 80 premiers octets, VIS vaut 1 et les pixels sortent. Pendant les 20 suivants, la sortie reste noire : l’écran ramène son spot à gauche, guidé par l’impulsion de /HSYNC. Le compteur H est remis à 0 par /HCLR juste après le 100e octet.

### Une image

![Une image dure 525 lignes, 16,68 ms](docs/video_chrono_image.png)

Le compteur de lignes avance à chaque /HSYNC. Après 480 lignes visibles, VBL passe à 1, puis /VSYNC renvoie le spot en haut de l’écran pendant 2 lignes. VBL est le bon moment pour dessiner : c’est pour cela qu’il arrive sur le bit 7 du port d’entrée.

## Sortie VGA : connexions broche par broche

Noms des bus : VA0–VA16 = adresse vidéo (compteurs), MA0–MA15 = adresse de la SRAM vidéo (sortie des 157), VD0–VD7 = données de la SRAM vidéo. Toutes les entrées non citées des circuits partiellement utilisés vont à la masse.

### Horloges et compteurs

| Circuit | Broche | Signal | Relier à |
| --- | --- | --- | --- |
| X2 oscillateur 25,175 MHz | 8 / 14 / 7 | Sortie / VCC / GND | U13.2 et U15.7 / +5 V / masse |
| U13 74AC163 (pixels) | 2 | CLK | X2.8 |
| U13 | 1, 7, 9, 10 | /CLR, ENP, /LOAD, ENT | +5 V |
| U13 | 3, 4, 5, 6 | A–D | Masse |
| U13 | 14, 13, 12 | QA, QB, QC = DOT0, DOT1, DOT2 | U14.1, U14.2, et U14.13 + U8.5 |
| U14 74AC10 | 1, 2, 13 → 12 | NAND des trois DOT = /PE | U15.15 |
| U15 74HC166 | 2, 3, 4, 5, 10, 11, 12, 14 | A–H | VD0–VD7 (H = VD7 sort en premier) |
| U15 | 7 / 15 / 13 | CLK / SH-LD / QH | X2.8 / /PE / PIX vers U28.1 |
| U15 | 1, 6 / 9 | SER, CLK INH / /CLR | Masse / +5 V |
| U16 74HC163 (H bas) | 2 / 1 | CLK / /CLR | CHCLK (U8.6) / /HCLR (U20.16) |
| U16 | 7, 9, 10 / 3–6 | ENP, /LOAD, ENT / A–D | +5 V / masse |
| U16 | 14, 13, 12, 11 / 15 | QA–QD / RCO | VA0–VA3 / U17.10 |
| U17 74HC163 (H haut) | 2 / 1 / 10 | CLK / /CLR / ENT | CHCLK / /HCLR / U16.15 |
| U17 | 7, 9 / 3–6 | ENP, /LOAD / A–D | +5 V / masse |
| U17 | 14, 13, 12 | QA, QB, QC | VA4, VA5, VA6 |
| U18 74HC4040 (lignes) | 10 / 11 | CLK (front descendant) / MR | /HSYNC (U20.19) / VRST (U20.15) |
| U18 | 9, 7, 6, 5, 3, 2, 4, 13, 12, 14 | Q0–Q9 | VA7–VA16 |

### PROM de timing

| Circuit | Broche | Signal | Relier à |
| --- | --- | --- | --- |
| U19 SST39SF010A | 12, 11, 10, 9, 8, 7, 6, 5 | A0–A7 | VA0–VA7 |
| U19 | 27, 26, 23, 25, 4, 28, 29, 3, 2 | A8–A16 | VA8–VA16 |
| U19 | 13, 14, 15, 17, 18, 19, 20, 21 | DQ0–DQ7 | U20.2–U20.9 |
| U19 | 22, 24 / 31 / 32, 16 | /CE, /OE / /WE / VCC, GND | Masse / +5 V / +5 V, masse |
| U20 74HC574 | 11 / 1 | CLK / /OE | CHCLK / masse |
| U20 | 19 | Q0 = /HSYNC | U18.10, et R4 100 Ω vers J1.13 |
| U20 | 18 | Q1 = /VSYNC | R5 100 Ω vers J1.14 |
| U20 | 17 / 16 / 15 / 14 | Q2 VIS / Q3 /HCLR / Q4 VRST / Q5 VBL | U28.2 / U16.1 et U17.1 / U18.11 / U11.9 |

### Mémoire vidéo et accès du processeur

| Circuit | Broche | Signal | Relier à |
| --- | --- | --- | --- |
| U21–U24 74HC157 | 1 / 15 | S / /G | /Y4 (U6.11) / masse |
| U21–U24 | 2, 5, 11, 14 | Entrées A des 4 portes | CPU : A1–A4 (U21), A5–A8 (U22), A9–A12 (U23), A13–A16 (U24) |
| U21–U24 | 3, 6, 10, 13 | Entrées B des 4 portes | VA0–VA3, VA4–VA7, VA8–VA11, VA12–VA15 |
| U21–U24 | 4, 7, 9, 12 | Sorties Y | MA0–MA3, MA4–MA7, MA8–MA11, MA12–MA15 |
| U25 AS6C1008 | 12, 11, 10, 9, 8, 7, 6, 5 | A0–A7 | MA0–MA7 |
| U25 | 27, 26, 23, 25, 4, 28, 3, 31 | A8–A15 | MA8–MA15 |
| U25 | 2 / 22 / 30 | A16 / /CE1 / CE2 | Masse / masse / +5 V |
| U25 | 13, 14, 15, 17, 18, 19, 20, 21 | DQ0–DQ7 | VD0–VD7 |
| U25 | 24 / 29 / 32, 16 | /OE / /WE / VCC, GND | /VOE (U8.4) / /VWE (U27.8) / +5 V, masse |
| U26 74HC245 | 1 / 19 | DIR / /OE | /RD (U8.2) / /VCPU (U27.3) |
| U26 | 2–9 / 18–11 | A1–A8 / B1–B8 | D0–D7 du 68000 / VD0–VD7 |
| U27 74HC32 | 1, 2 → 3 | /Y4, /LDS | /VCPU |
| U27 | 4, 5 → 6 | /Y4, R/W | /CPUWR vers U27.9 et U8.3 |
| U27 | 9, 10 → 8 | /CPUWR, /LDS | /VWE |

### Étage de sortie et connecteur

| Circuit | Broche | Signal | Relier à |
| --- | --- | --- | --- |
| U28 74HC08 | 1, 2 → 3 | PIX, VIS | VID vers U28.4, U28.9, U28.12 |
| U28 | 4, 5 → 6 | VID, JR | Rouge : R1 470 Ω vers J1.1 |
| U28 | 9, 10 → 8 | VID, JG | Vert : R2 470 Ω vers J1.2 |
| U28 | 12, 13 → 11 | VID, JB | Bleu : R3 470 Ω vers J1.3 |
| JR, JG, JB | — | Choix de la couleur | 10 kΩ vers +5 V ; cavalier vers la masse = couleur coupée |
| J1 DE-15 femelle | 1, 2, 3 / 13, 14 | R, V, B / HSYNC, VSYNC | Voir ci-dessus |
| J1 | 5, 6, 7, 8, 10 / 4, 9, 11, 12, 15 | Masses / non utilisées | Masse / non connectées |

Sans cavalier, l’image est blanche. Avec un cavalier sur JB seul, elle est jaune (ambre) ; avec JR et JB, elle est verte.

## Nomenclature

La carte compte 28 circuits intégrés : 12 pour l’ordinateur et 16 pour la vidéo.

| Repère | Composant | Qté | Remarque |
| --- | --- | --- | --- |
| U1 | MC68000P8 (ou MC68HC000P8), DIP-64 | 1 | Processeur |
| U2, U3 | 27C256-150 ou plus rapide | 2 | ROM haute et basse |
| U4, U5 | 62256-70 | 2 | RAM programme |
| U6 | 74HC138 | 1 | Décodage |
| U7, U27 | 74HC32 | 2 | OU |
| U8 | 74HC04 | 1 | Inverseurs |
| U9 | 74HC21 | 1 | /DTACK |
| U10, U20 | 74HC574 | 2 | LED, registre de timing |
| U11 | 74HC541 | 1 | Entrées |
| U12 | DS1813-5 | 1 | Reset |
| U13 | 74AC163 | 1 | Compteur pixels, famille AC pour les 25 MHz |
| U14 | 74AC10 | 1 | Chargement du registre à décalage |
| U15 | 74HC166 | 1 | Registre à décalage |
| U16, U17 | 74HC163 | 2 | Compteur horizontal |
| U18 | 74HC4040 | 1 | Compteur de lignes |
| U19 | SST39SF010A-70 (ou 27C010) | 1 | PROM de timing 128 Ko |
| U21–U24 | 74HC157 | 4 | Multiplexeurs d’adresse |
| U25 | AS6C1008-55 (128 K × 8) | 1 | Mémoire vidéo |
| U26 | 74HC245 | 1 | Tampon de données vidéo |
| U28 | 74HC08 | 1 | Sortie pixels |
| X1 | Oscillateur 8 MHz, 4 broches | 1 | Processeur |
| X2 | Oscillateur 25,175 MHz, 4 broches | 1 | Pixels |
| J1 | DE-15 femelle haute densité | 1 | VGA |
| R1–R3 | 470 Ω | 3 | R, V, B |
| R4, R5 | 100 Ω | 2 | Synchros |
| R | 10 kΩ | 17 | 7 tirages du 68000, 7 interrupteurs, 3 cavaliers |
| R | 330 Ω | 8 | LED |
| D1–D8 | LED 3 mm | 8 | Port de sortie |
| SW1–SW7 | Interrupteurs DIP | 7 | Port d’entrée |
| SW8 | Bouton poussoir | 1 | Reset |
| JR, JG, JB | Cavaliers 2 broches | 3 | Couleur |
| C | 100 nF céramique | 30 | Un par circuit, au plus près des broches d’alimentation |
| C | 47 µF 10 V | 2 | Entrée d’alimentation et zone vidéo |
| — | Supports DIP | 28 | Surtout pour les ROM et la PROM |

Alimentation : 5 V régulés, 1 A. Le 68000 NMOS consomme à lui seul environ 300 mA.

## Programme de test et contenu de la PROM

### Fichier de la PROM de timing

Ce script Python produit `vga_timing.bin` (128 Ko) à programmer dans U19. Une simulation des compteurs et du registre, lancée depuis un état de départ quelconque, donne bien 100 octets par ligne et 525 lignes par image.

```python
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
open("vga_timing.bin", "wb").write(rom)
```

### Programme 68000

Le programme efface la mémoire vidéo, trace un cadre au bord de l’écran 640 × 480, puis recopie les interrupteurs sur les LED. Si le cadre est entier, les quatre bords de l’image et le compte des lignes sont bons. Il s’assemble avec vasm (`vasmm68k_mot -Fbin`).

```asm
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
```

## Points à vérifier et limites

Le schéma n’a pas encore été monté. Seuls le contenu de la PROM et l’enchaînement des compteurs ont été simulés.

- **Partie à 25 MHz.** Entre deux fronts de l’horloge pixel, il n’y a que 40 ns. /PE doit passer du 74AC163 au 74HC166 via le 74AC10 dans ce délai. Il faut donc garder des pistes courtes, utiliser des 74AC là où c’est indiqué, et placer U13, U14, U15 et X2 côte à côte.
- **Neige.** Chaque accès du processeur à la mémoire vidéo fait apparaître quelques pixels parasites. Pour une image propre, il faut écrire pendant que VBL vaut 1 (environ 1,4 ms par image).
- **Bord gauche.** VIS sort du 574 environ 30 ns après le premier pixel de la ligne, donc la moitié du premier pixel peut être éteinte. Si c’est gênant, on peut ajouter une bascule 74HC74 cadencée à 25 MHz sur VID.
- **Démarrage.** Les compteurs démarrent dans un état quelconque. La PROM les remet à 0 en une ligne et une image au plus.
- **Zones libres.** Un accès hors des blocs 0, 1, 2 et 4 bloque le 68000, faute de /DTACK. Le bouton reset le débloque.
- **Écrans LCD.** 640 × 480 à 60 Hz est reconnu partout. Si l’image est décalée ou floue, utiliser le réglage automatique de l’écran.
- **Extension couleur.** En gardant les mêmes compteurs et la même PROM, on pourrait afficher 320 × 240 en 16 couleurs (4 bits par pixel, même taille de mémoire). Il faudrait remplacer le 74HC166 par un registre et un multiplexeur de quartets.

## Fichiers du dépôt

```
README.md               cette documentation
docs/schema_bloc.png    schéma bloc
docs/video_*.png        chemin du signal vidéo et chronogrammes (octet, ligne, image)
outils/gen_vga_prom.py  génère rom/vga_timing.bin (à programmer dans U19)
outils/sim_timing.py    simulation des compteurs et de la PROM (vérifie 525 lignes)
logiciel/test_vga.s     programme de test 68000 (vasmm68k_mot -Fbin)
rom/vga_timing.bin      contenu de la PROM de timing, 128 Ko
kicad/                  projet KiCad traversant : schéma, PCB 4 couches 238 × 198 mm placé non routé
kicad_cms/              projet KiCad CMS compact : PCB 4 couches 108 × 89 mm double face, placé non routé
```
