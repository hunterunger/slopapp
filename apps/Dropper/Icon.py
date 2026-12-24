"""Dropper: a glass pipette lifting spruce pigment from a matching paint swatch."""
from herbarium import *


def parts():
    return [
        Part("chip0", rect(128, 96, 224, 192, 24), "main2", 1, on="surface"),
        Part("chip1", rect(128, 352, 224, 192, 24), "main", 1, on="surface"),
        Part("chip2", rect(128, 608, 224, 192, 24), "accent", 1, on="surface"),
        Part("chip3", rect(128, 864, 224, 192, 24), "main3", 1, on="surface"),
        Part("strip", rect(64, -64, 352, 1152, 64), "surface", 2),
    ]


SPEC = Spec(
    name="Dropper", tile=TILES["blush"],
    main="#C98F86", main2="#E2C2B8", main3="#8E5A52", accent=ACCENTS["spruce"], muted="#F2E7E1",
    parts=parts,
    tools=(
        Tool("pipette", 320, 672, 45),
    ),
    relief={
        "chip0": ("ink", 15, 4),
        "chip1": ("ink", 15, 4),
        "chip2": ("ink", 15, 4),
        "chip3": ("ink", 15, 4),
        "strip": ("paper", 16, 7),
    },
    print=Print(plate="Dropper.jpg", crop=(300, 300, 1100), erase=[(800, 280, 620, 180)],
                plant=("Digitalis purpurea", "foxglove")),
)
