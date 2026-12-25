# Margarita y Don José cactus pots

Two small 3D printed pots for a cactus, each with a flower-shaped saucer: Margarita with a daisy in
her hair, Don José with a hat and a moustache, and a heart between them. Designed in Autodesk Fusion
with Python scripts. By [Youngermaster](https://github.com/Youngermaster) (Juan Manuel Young Hoyos).

![V2 with a cactus](v2/photos/cactus.jpg)

| | V1, the couple | V2, round |
| --- | --- | --- |
| Shape | two heads side by side holding a name sign | tapered round pot, faces on a fluted wall |
| Made for | painting by hand | one colour of filament |
| Outside size | 99 x 59 x 71 mm | 100 mm across the mouth, 85 mm high |
| Status | **modelled, not printed yet** | **printed**, with a cactus living in it |
| Files | [`v1/`](v1/) | [`v2/`](v2/) |
| Printables | [Couple planter](https://www.printables.com/model/1977525) | [Round pot](https://www.printables.com/model/1977458) |

## V2, round

| As printed | Flower and heart painted |
| --- | --- |
| ![In the hand](v2/photos/in-hand.jpg) | ![Painted](v2/photos/painted.jpg) |

| Piece | Size | Time | PETG |
| --- | --- | --- | --- |
| `v2/stl/maceta_redonda.stl` (pot) | 100 x 101 x 85 mm | 3 h 40 min | 90 g |
| `v2/stl/platico_redondo.stl` (saucer) | 100 x 100 x 8 mm | 36 min | 22 g |

Inside: 93 mm across the mouth, 82 mm deep, five 7 mm drain holes. The faces are smooth on a grooved
wall, so they can be read in a single dark colour.

## V1, the couple

![V1](v1/renders/tres-cuartos.png)

| Piece | Size | Time | PETG |
| --- | --- | --- | --- |
| `v1/stl/maceta.stl` (pot) | 99 x 59 x 71 mm | 3 h 13 min | 70 g |
| `v1/stl/platico.stl` (saucer) | 122 x 80 x 8 mm | 39 min | 25 g |

Inside: about 93 x 46 mm and 60 mm deep, five 6 mm drain holes. The colours, cactus and soil in the
pictures are only an example: the pot prints in one colour and the details are raised for painting.

## Printing

- 0.2 mm layers, 3 walls, 15 % gyroid infill, **no supports**. The files are already in position.
- Times and weights come from OrcaSlicer for a Creality Ender-3 V3 KE.
- PETG handles water and sun better than PLA. If it strings, dry the filament first.
- Paint: acrylic on the raised details.

## Changing it

The Fusion designs are in `v1/model/` and `v2/model/`. The names are set at the top of
[`v1/fusion/build_pot.py`](v1/fusion/build_pot.py) (`TEXT`), which V2 also uses for its helpers, so
keep both folders together. The main sizes are User Parameters.

## En español

Dos macetas pequeñas para un cactus, con un platico en forma de flor. La **V1** es una pareja que
sostiene un letrero con sus nombres, pensada para pintarla (todavía no se ha impreso). La **V2** es
redonda y pensada para un solo color; es la de las fotos. Se imprimen sin soportes, en PETG, con capa
de 0,2 mm, 3 paredes y 15 % de relleno giroide.

## Licence

[Creative Commons Attribution 4.0](https://creativecommons.org/licenses/by/4.0/). Designed with the
help of AI (Claude) driving Autodesk Fusion.
