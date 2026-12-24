"""Dictate: A suspended broadcast microphone with a woven grille and brass pivots."""
from herbarium import *


def parts():
    return []


SPEC = Spec(
    name="Dictate", tile=TILES["lichen"],
    main="#6E7252", main2="#CFCFB3", main3="#848765", accent=ACCENTS["ochre"], muted="#C9CCAA",
    parts=parts,
    tools=(Tool("microphone", 512, 512, 0),),
    relief={},
    print=Print(plate="Dictate.jpg", crop=(320, 560, 960),
                erase=[(880, 720, 190, 190), (1070, 560, 230, 380), (1040, 940, 260, 230), (1150, 1330, 130, 150),
                       (1030, 1480, 220, 60), (600, 1430, 50, 50)],
                plant=("Althaea officinalis", "marsh mallow")),
)
