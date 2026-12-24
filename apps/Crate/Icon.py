"""Crate: an open wooden archive crate with brass fixtures and tabbed files."""
from herbarium import *


def parts():
    return []


SPEC = Spec(
    name="Crate", tile=TILES["bark"],
    main="#8A847A", main2="#C0BAB1", main3="#66615A", accent=ACCENTS["ochre"], muted="#D5D0C7",
    parts=parts,
    tools=(Tool("crate", 512, 512, 0),),
    relief={},
    print=Print(plate="Crate.jpg", crop=(250, 100, 1000), erase=[(1150, 120, 290, 90)],
                plant=("Quercus suber", "cork oak")),
)
