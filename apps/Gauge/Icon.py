"""Gauge: a calibrated dashboard meter with a red pointer on a dandelion dial."""
from herbarium import *


TILE = TILES["tarn"]


def parts():
    return [Part("face", disc(512, 512, 352), "surface", 2)]


SPEC = Spec(
    name="Gauge",
    tile=TILE,
    main=TILE,
    main2=mix(TILE, BIRCH, 0.5),
    main3=mix(TILE, CHAR, 0.3),
    accent=ACCENTS["lingonberry"],
    muted=mix(TILE, BIRCH, 0.7),
    parts=parts,
    tools=(Tool("gauge", 512, 512, 0),),
    relief={"face": ("paper", 36, 8)},
    print=Print(plate="Gauge.jpg", crop=(130, 330, 1050), on="face",
                erase=[(1000, 780, 110, 140)],
                plant=("Taraxacum officinale", "dandelion")),
)
