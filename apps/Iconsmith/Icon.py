"""Iconsmith: a sharpened yellow cedar pencil over an app icon construction drawing."""
from herbarium import *


def parts():
    grid = (ring(416, 480, 256, H)
            + stroke("M416,192 V768 M128,480 H704", H))
    star = ('<path fill="#FFF" stroke="#FFF" stroke-width="32" stroke-linejoin="round" '
            'd="M416 288 L480 416 H608 L512 512 L544 640 L416 576 L288 640 '
            'L320 512 L224 416 H352 Z"/>')
    return [
        Part("star", star, "main", 1, on="base"),
        Part("guides", grid, "muted", 1, on="base"),
        Part("tile", rect(96, 160, 640, 640, 160), "base", 2, on="tile"),
    ]


SPEC = Spec(
    name="Iconsmith", tile=TILES["lingonberry"],
    main="#A8443A", main2="#CE9A91", main3="#843D35", accent=ACCENTS["ochre"], muted="#CEADA3",
    dark={"muted": "#B09188"},
    parts=parts,
    tools=(
        Tool("pencil", 320, 896, 45),
    ),
    relief={
        "star": ("lacquer", 32, 12),
        "guides": ("ink", 19, 3),
        "tile": ("paper", 21, 18),
    },
    print=Print(plate="Iconsmith.jpg", crop=(100, 100, 1100),
                erase=[(90, 100, 110, 800), (220, 200, 100, 80), (940, 560, 260, 520)],
                plant=("Rosa × centifolia", "cabbage rose")),
)
