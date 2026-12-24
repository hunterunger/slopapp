"""Clips: a spring clipboard holding the latest snippets on peppermint paper."""
from herbarium import *


def parts():
    return [Part("sheet", rect(128, 192, 768, 960, 64), "surface", 2)]


SPEC = Spec(
    name="Clips", tile=TILES["ochre"],
    main="#B9473B", main2="#E9D2A6", main3="#8E6A2C", accent=ACCENTS["lingonberry"], muted="#E2C58E",
    dark={"main": "#B9473B"},
    parts=parts,
    tools=(Tool("clipboard", 512, 512, 0),),
    relief={"sheet": ("paper", 36, 5)},
    print=Print(plate="Clips.jpg", crop=(260, 470, 940), erase=[(1080, 400, 320, 520)],
                on="sheet",
                mask=cut(rect(128, 192, 768, 960, 128), rect(832, 256, 96, 288), "figure"),
                plant=("Mentha × piperita", "peppermint")),
)
