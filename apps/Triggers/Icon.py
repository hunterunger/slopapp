"""Triggers: a lightning keycap suspended over its spring and switch."""
from herbarium import *


TILE = TILES["bilberry"]


def parts():
    return []


SPEC = Spec(
    name="Triggers",
    tile=TILE,
    main=TILE,
    main2=mix(TILE, BIRCH, 0.5),
    main3=mix(TILE, CHAR, 0.3),
    accent=ACCENTS["lingonberry"],
    muted=mix(TILE, BIRCH, 0.6),
    parts=parts,
    tools=(Tool("switch", 512, 512, 0),),
    relief={},
    print=Print(plate="Triggers.jpg", crop=(720, 2180, 1200),
                erase=[(730, 2500, 160, 220), (1330, 3290, 100, 100), (1880, 2620, 60, 340)],
                plant=("Aconitum napellus", "monkshood")),
)
