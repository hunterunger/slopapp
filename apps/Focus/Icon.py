"""Focus: A blown glass timer with turned wood caps and falling sand."""
from herbarium import *


def parts():
    return []


SPEC = Spec(
    name="Focus", tile=TILES["dusk"],
    main="#46597A", main2="#9EA4B1", main3="#3F4C62", accent=ACCENTS["clay"], muted="#CDD2DB",
    parts=parts,
    tools=(Tool("hourglass", 512, 512, 0),),
    relief={},
    print=Print(plate="Focus.jpg", crop=(300, 420, 880), erase=[(1080, 1200, 100, 100), (1150, 420, 30, 880)],
                plant=("Lavandula angustifolia", "lavender")),
)
