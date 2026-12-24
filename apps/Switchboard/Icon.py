"""Switchboard: two interlocking links below the browser controls."""
from herbarium import *


def parts():
    return []


SPEC = Spec(
    name="Switchboard", tile=TILES["fjord"],
    main="#5D7E9A", main2="#B8C8D5", main3="#3E5870", accent=ACCENTS["ochre"], muted="#93ABBE",
    dark={"main3": "#425E79"},
    parts=parts,
    tools=(Tool("chain", 512, 512, 0),),
    relief={},
    print=Print(plate="Switchboard.jpg", crop=(380, 450, 1000),
                plant=("Humulus lupulus", "hops")),
)
