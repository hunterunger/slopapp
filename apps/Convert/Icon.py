"""Convert: a film reel with two brass conversion arrows."""
from herbarium import *


def parts():
    return []


SPEC = Spec(
    name="Convert", tile=TILES["rust"],
    main="#9A5A36", main2="#C8A58F", main3="#6F4831", accent=ACCENTS["ochre"], muted="#DAC3B3",
    parts=parts,
    tools=(Tool("reel", 512, 512, 0),),
    relief={},
    print=Print(plate="Convert.jpg", crop=(300, 180, 900),
                erase=[(1000, 140, 400, 330), (1140, 470, 60, 190), (1185, 540, 40, 450), (290, 980, 170, 110), (330, 820, 60, 60),
                       (950, 280, 70, 70), (1030, 462, 110, 40)],
                plant=("Theobroma cacao", "cacao")),
)
