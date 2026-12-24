"""Awake: a porcelain cup of coffee with a milk rosetta on a floral saucer."""
from herbarium import *


def parts():
    return [Part("saucer", disc(512, 512, 448), "main2", 2)]


SPEC = Spec(
    name="Awake", tile=TILES["rosewood"],
    main="#C98F86", main2="#D9A79E", main3="#8E5A52", accent=ACCENTS["lingonberry"], muted="#E6D7CF",
    light={"ink": WALNUT}, dark={"ink": "#2E241C"},
    parts=parts,
    tools=(Tool("latte", 512, 512, 0),),
    relief={},
    print=Print(plate="Awake.jpg", crop=(80, 100, 1200), erase=[(1000, 60, 375, 140), (0, 1050, 280, 500)],
                on="saucer",
                plant=("Coffea arabica", "coffee")),
)
