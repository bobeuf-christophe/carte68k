# Carte 68000 + VGA TTL : version CMS compacte (ébauche v0.1)

Même schéma que la version traversante (`../kicad`), avec des boîtiers CMS et un PCB de
**107,9 × 89,2 mm**, soit environ 40 % de la surface de la version traversante (238 × 198 mm).
Le PCB est placé sur les deux faces mais **pas routé**.

| Fichier | Contenu |
| --- | --- |
| `carte68k_cms.kicad_pro` / `.kicad_sch` / `.kicad_pcb` | Projet KiCad |
| `carte68k_cms_schema.pdf` | Schéma |
| `carte68k_cms_dessus.png`, `carte68k_cms_dessous.png` | Placement face avant, face arrière (vue en miroir) |
| `../kicad/gen/netlist_cms.py`, `gen_pcb_cms.py` | Générateurs |

## Schéma câblé, symboles standard KiCad (v0.3)
Le schéma utilise les symboles de la bibliothèque standard de KiCad : portes logiques dessinées
(chaque 74HC32, 74HC08, 74HC04, 74HC21, 74AC10 est découpé en portes A, B, C... plus une unité
d'alimentation), 74xx, 27C256, SST39SF010, 62256, 628128, 68000, oscillateurs, connecteurs.
Seuls le DS1813 et la flash en TSOP-32 gardent un symbole du projet (`carte68k.kicad_sym`).

Il est réparti sur 8 feuilles ouvertes depuis la feuille racine `carte68k_cms.kicad_sch` :
`processeur`, `memoire`, `decodage`, `entrees_sorties`, `video_timing`, `video_memoire`,
`sortie_vga`, `alimentation`. Chaque broche est reliée par un fil à la ligne de son signal ;
les bus (A, D, VA, MA, VD, T) forment des faisceaux de lignes parallèles, nommées à gauche.
Un signal présent sur plusieurs feuilles porte une étiquette globale.
Générateur : `gen/gen_sch_std.py`. Netlist vérifié identique à la source : 166 nets, 0 écart.

## Boîtiers
| Fonction | Composant | Boîtier |
| --- | --- | --- |
| CPU | MC68HC000FN8 (CMOS) | PLCC-68 soudé directement |
| ROM programme | 2× SST39SF010A, 128 Ko chacune | PLCC-32 sur **support** (reprogrammables) |
| PROM de timing | SST39SF010A | TSOP-32 8 × 14 mm, programmée avant soudure |
| RAM programme | 2× CY62256NLL-55SNXI | SOIC-28 300 mil |
| Mémoire vidéo | AS6C1008-55SIN | SOP-32 450 mil |
| Logique 74HC / 74AC | 21 circuits | TSSOP-14 / 16 / 20 |
| Oscillateurs 8 et 25,175 MHz | modèles 5 V | 5,0 × 3,2 mm, 4 plots |
| Reset | DS1813R-5 | SOT-23 |
| Passifs, LED | | 0603 (1206 pour 10 µF et fusible) |
| Alimentation | USB-C (alimentation seule), 5,1 kΩ sur CC1/CC2, fusible réarmable 500 mA | |
| Restent traversants | prise VGA DE-15, supports PLCC-32 | |

Différences avec la version traversante :
- Plus d'emplacement DIP-64 : seulement le 68000 en PLCC-68.
- Les ROM passent à 128 Ko chacune (A15, A16 des flashs sur A16, A17 du 68000) : **256 Ko de ROM**.
- Les cavaliers de couleur sont des ponts à souder (JP1-JP3).
- Les 100 nF et les tirages R10-R16, R30-R36 sont **au dos**, sous les circuits.

## Vérifications faites
- Netlist du schéma (kicad-cli) = `netlist_cms.py` : 166 nets, 0 écart.
- Les 738 pastilles du PCB portent le net attendu.
- DRC : seulement les connexions à router (499) et des recouvrements de sérigraphie. Aucun chevauchement de composants.

## À vérifier avant fabrication
- Brochage SOT-23 du DS1813 (pris identique au TO-92 : 1 = RST, 2 = VCC, 3 = GND).
- Appariement des plots du DIP-switch Omron A6H (pris comme 1↔16, 2↔15…).
- Disponibilité des 74AC163 / 74AC10 en TSSOP (sinon passer en SOIC-14/16).
- Le placement est très serré : le routage sur 2 couches de signaux peut demander
  d'agrandir la carte de 10 à 15 %, ou de passer à 6 couches.
- Partie 25 MHz (X2, U13, U14, U15) à router en premier, pistes courtes.
