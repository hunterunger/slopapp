"""Devkit: a forged combination wrench crossed with an amber-handled flathead screwdriver."""
from herbarium import *


def parts():
    # The sage impression and both freestanding tools fill the tile.
    return []


SPEC = Spec(
    name="Devkit", tile=TILES["slate"],
    main="#59626B", main2="#A7A9AA", main3="#4C5258", accent=ACCENTS["ochre"], muted="#9AA3AB",
    parts=parts,
    tools=(
        Tool("wrench", 800, 800, -45),
        Tool("screwdriver", 160, 864, 45),
    ),
    relief={},
    print=Print(plate="Devkit.jpg", crop=(365, 411, 913),
                erase=[(1152, 913, 148, 388), (1164, 833, 68, 91), (1141, 570, 126, 137),
                       (1187, 422, 80, 80), (354, 1221, 103, 114)],
                plant=("Salvia officinalis", "sage")),
)
