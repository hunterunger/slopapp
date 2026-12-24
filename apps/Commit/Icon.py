"""Commit: a fork in a polished metal track with raised commit markers."""
from herbarium import *


def parts():
    return []


SPEC = Spec(
    name="Commit", tile=TILES["heather"],
    main="#8C7EA0", main2="#C9BFD6", main3="#5F5274", accent=ACCENTS["ochre"], muted="#C3B8D2",
    parts=parts,
    tools=(Tool("branch", 512, 512, 0),),
    relief={},
    print=Print(plate="Commit.jpg", crop=(330, 450, 1050), erase=[(1080, 450, 320, 300)],
                mask=cut(rect(0, 0, 1024, 1024),
                         rect(0, 0, 288, 256) + rect(0, 256, 64, 256) + rect(0, 576, 128, 288)
                         + rect(704, 256, 256, 96) + rect(608, 896, 128, 128)
                         + rect(192, 896, 32, 32), "figures"),
                plant=("Quercus petraea", "sessile oak")),
)
