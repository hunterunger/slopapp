"""Zones: a world clock with a curved meridian grid and three hands."""
from herbarium import *


def parts():
    return [Part("face", disc(512, 512, 352), "base", 2)]


SPEC = Spec(
    name="Zones", tile=TILES["mist"],
    main="#9FB3C2", main2="#F6CF82", main3="#5F7180", accent=ACCENTS["clay"], muted="#9CB6BD",
    dark={"main3": "#607485", "main2": "#EEC378"},
    parts=parts,
    tools=(Tool("clock", 512, 512, 0),),
    relief={"face": ("paper", 36, 8)},
    print=Print(plate="Zones.jpg", crop=(200, 150, 1000), on="face",
                erase=[(1120, 1040, 80, 110), (200, 540, 90, 140), (200, 960, 110, 190), (200, 170, 40, 100)],
                plant=("Illicium verum", "star anise")),
)
