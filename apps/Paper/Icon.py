"""Paper: a fountain pen finishing a line of ink on a folded sheet of flax paper."""
from herbarium import *


def parts():
    sheet = rpoly([(-64, 128), (640, 128), (896, 384), (896, 1088), (-64, 1088)], 32)
    flap = rpoly([(640, 128), (896, 384), (640, 384)], 32)
    lines = pill(128, 256, 320, 64) + pill(128, 384, 448, 64)
    flourish = stroke("M128,672 C240,480 128,800 272,656 Q320,592 384,576", H)
    return [
        Part("ink", flourish, "main3", 1, on="surface"),
        Part("lines", lines, "main2", 1, on="surface"),
        Part("flap", flap, "muted", 1),
        Part("sheet", sheet, "surface", 2, on="tile"),
    ]


SPEC = Spec(
    name="Paper", tile=TILES["sage"],
    main="#8EA58B", main2="#B3C1AE", main3="#26483D", accent=ACCENTS["clay"], muted="#DDE3D6",
    dark={"main3": "#92AD97"},
    parts=parts,
    tools=(
        Tool("fountain_pen", 384, 576, 135),
    ),
    relief={
        "ink": ("ink", 16, 2),
        "lines": ("ink", 16, 4),
        "flap": ("paper", 30, 8),
        "sheet": ("paper", 17, 7),
    },
    print=Print(plate="Paper.jpg", crop=(450, 60, 950), on="sheet", clear=["lines", "ink"],
                plant=("Linum usitatissimum", "flax")),
)
