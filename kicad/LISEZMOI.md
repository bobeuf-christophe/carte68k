# Projet KiCad de la carte 68000 + VGA TTL (ébauche v0.1)

Projet KiCad 7 (s'ouvre aussi dans KiCad 8 et 9). Le schéma et le PCB sont générés depuis
`gen/netlist.py`, qui reprend broche par broche les connexions de la documentation.

| Fichier | Contenu |
| --- | --- |
| `carte68k.kicad_pro` | Projet à ouvrir dans KiCad |
| `carte68k.kicad_sch` | Schéma A0, un symbole par circuit, nets par étiquettes |
| `carte68k.kicad_sym`, `sym-lib-table` | Bibliothèque de symboles du projet |
| `carte68k.kicad_pcb` | PCB 4 couches 238 × 198 mm, composants placés, **non routé** |
| `carte68k_schema.pdf`, `carte68k_pcb.png` | Aperçus |
| `gen/` | Générateurs : `netlist.py`, `gen_sch.py`, `gen_pcb.py`, `check_net.py` |

## Schéma câblé, symboles standard KiCad (v0.3)
Le schéma utilise les symboles de la bibliothèque standard de KiCad : portes logiques dessinées
(chaque 74HC32, 74HC08, 74HC04, 74HC21, 74AC10 est découpé en portes A, B, C... plus une unité
d'alimentation), 74xx, 27C256, SST39SF010, 62256, 628128, 68000, oscillateurs, connecteurs.
Seuls le DS1813 et la flash en TSOP-32 gardent un symbole du projet (`carte68k.kicad_sym`).

Il est réparti sur 8 feuilles ouvertes depuis la feuille racine `carte68k.kicad_sch` :
`processeur`, `memoire`, `decodage`, `entrees_sorties`, `video_timing`, `video_memoire`,
`sortie_vga`, `alimentation`. Chaque broche est reliée par un fil à la ligne de son signal ;
les bus (A, D, VA, MA, VD, T) forment des faisceaux de lignes parallèles, nommées à gauche.
Un signal présent sur plusieurs feuilles porte une étiquette globale.
Générateur : `gen/gen_sch_std.py`. Netlist vérifié identique à la source : 166 nets, 0 écart.

## Vérifications faites
- Le netlist exporté du schéma par `kicad-cli` est identique à `netlist.py` : 166 nets, 0 écart.
- Les 781 pastilles du PCB portent le net attendu.
- DRC du PCB : seulement les 387 connexions à router, 2 recouvrements de sérigraphie et 1 liaison thermique à reprendre.
- Pas de contrôle ERC : il n'existe pas dans `kicad-cli` 7. Le lancer dans KiCad.

## PCB
- 4 couches : F.Cu et B.Cu pour les signaux, In1.Cu = plan GND, In2.Cu = plan VCC.
  Toutes les alimentations sont donc déjà reliées par les plans.
- Pistes 0,25 mm, isolement 0,2 mm, vias 0,7/0,35 mm (classe « Alim » 0,6 mm prévue pour VCC et GND).
- Un 100 nF au-dessus de chaque circuit, prise VGA sur le bord bas, jack 5 V sur le bord gauche.
- U1 (DIP-64) et U29 (support PLCC-68) sont câblés en parallèle : n'en monter qu'un.

## À faire avant fabrication
1. Ouvrir le PCB et remplir les zones (touche B).
2. Router (à la main, ou avec Freerouting via l'export Specctra DSN).
   Commencer par la partie 25 MHz : X2, U13, U14, U15, avec des pistes courtes.
3. Ajouter des trous de fixation et resserrer le placement si besoin.
4. Lancer ERC et DRC dans KiCad, puis vérifier les empreintes réelles (support PLCC, jack, prise VGA).

## Régénérer
```
cd gen
python3 gen_sch.py            # schéma + bibliothèque
/usr/bin/python3 gen_pcb.py   # PCB (Python de KiCad, module pcbnew)
```
Attention : régénérer le PCB écrase le placement et le routage faits à la main.
