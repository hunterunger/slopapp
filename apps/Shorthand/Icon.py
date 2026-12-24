"""Shorthand: a typewriter with an expansion key and a half-typed line."""
from herbarium import *


TILE = TILES["sloe"]


def parts():
    return [Part("card", rect(160, 96, 704, 448, 32), "base", 2)]


SPEC = Spec(
    name="Shorthand",
    tile=TILE,
    main=TILE,
    main2=mix(TILE, BIRCH, 0.5),
    main3=mix(TILE, CHAR, 0.3),
    accent=ACCENTS["ochre"],
    muted=mix(TILE, BIRCH, 0.7),
    parts=parts,
    tools=(Tool("typewriter", 512, 512, 0),),
    relief={"card": ("paper", 36, 6)},
    print=Print(plate="Shorthand.jpg", crop=(420, 380, 640), on="card",
                plant=("Rosmarinus officinalis", "rosemary")),
)
