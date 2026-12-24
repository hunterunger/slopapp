"""Specimen: a cast brass lowercase a mounted on a letterpress block."""
from herbarium import *


def parts():
    return []


SPEC = Spec(
    name="Specimen", tile=TILES["juniper"],
    main="#2F4F57", main2="#92A0A0", main3="#2F454A", accent=ACCENTS["ochre"], muted="#6F8A8E",
    parts=parts,
    tools=(Tool("typeblock", 512, 512, -9),),
    relief={},
    print=Print(plate="Specimen.jpg", crop=(313, 507, 943), flip=True,
                erase=[(306, 436, 141, 295), (1072, 483, 189, 153), (1108, 695, 153, 354),
                       (1214, 1061, 47, 106), (1214, 1273, 47, 177)],
                plant=("Alcea rosea", "hollyhock")),
)
