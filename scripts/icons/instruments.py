"""Freestanding tools for the Blender icon studio. Dimensions use the 1024-unit artboard.

For hand tools local +Y runs from the working end toward the handle. Centred
instruments point north. Cross sections are in the XZ plane, with the camera
looking down -Z. Each model has its own placement in Icon.py.
"""

from math import cos, pi, radians, sin, sqrt
from random import Random

from objects import OBJECTS
from workbench import Model, arc, bpy, brass, circle, colour, finish, rectangle, steel


def pencil(m):
    """A sharpened cedar core meets a six-sided lacquer barrel along six scallops."""
    z = 92
    lead = finish("Graphite", "242427", 0.31, 0.37, grain=0.14)
    wood = finish("Incense cedar", "EDB77B", 0.55, grain=0.34, stretch=(0.72, 0.045, 0.72))
    paint = finish("Yellow enamel", m.accent, 0.31, coat=0.26, grain=0.055)
    cap = finish("Rubber eraser", "CF6554", 0.54, grain=0.19)
    silver = steel()
    r = 74

    def hexagon(y, radius, a):
        # Intersect the cone left by the sharpener with the flat sides.
        facet = (a + pi / 6) % (pi / 3) - pi / 6
        edge = radius * cos(pi / 6) / cos(facet)
        return (y if y != 212 else y * edge / r), edge

    m.turn("Graphite point", [(0, 1.8), (4, 3.5), (58, 20.5)], lead, z)
    m.turn(
        "Shaved wood",
        [(54, 19), (112, 39), (170, 59.4), (212, r)],
        wood,
        z,
        shape=lambda y, r, a: hexagon(y, r, a) if y == 212 else (y, r),
        caps=False,
    )
    m.turn("Hexagonal pencil", [(212, r), (222, r), (615, r)], paint, z, shape=hexagon, caps=False)
    m.turn("Ferrule", [(601, 72), (605, 76), (610, 77), (694, 77), (699, 75), (701, 69)], silver, z)
    for y in (610, 620, 678, 688):
        m.band(y, 80, 6, silver, z)
    m.turn("Eraser", [(698, 68), (755, 68), (764, 66), (770, 60), (774, 51), (775, 43)], cap, z)


def fountain_pen(m):
    gold = brass()
    lacquer = finish("Clay lacquer", m.accent, 0.24, coat=0.4, grain=0.045)
    ebonite = finish("Polished ebonite", "22232A", 0.25, coat=0.25)
    ink = finish("Nib slit", "231B17", 0.42)

    # The gently arched nib has a fine writing point, broad shoulders and a narrow heel.
    def width(y):
        if y < 190:
            return 4 + 97 * (y / 190) ** 1.66
        if y < 203:
            return 101 + 3 * sin((y - 190) * pi / 13)
        return 101 - 29 * (1 - (1 - (y - 203) / 103) ** 2)

    def dome(x, y):
        return 24 + 0.37 * y - 0.0031 * x * x

    path = [i * 2 for i in range(154)]
    cols = 49
    verts, faces = [], []
    for y in path:
        w = width(y)
        for i in range(cols):
            x = w * (2 * i / (cols - 1) - 1)
            verts.append((x, y, dome(x, y)))
        if y:
            for i in range(len(verts) - 2 * cols, len(verts) - cols - 1):
                faces.append((i, i + 1, i + cols + 1, i + cols))
    obj = m.solid("Gold nib", verts, faces, gold, smooth=True)
    obj.modifiers.new("Nib thickness", "SOLIDIFY").thickness = 9
    rim = obj.modifiers.new("Polished edge", "BEVEL")
    rim.width, rim.segments = 3, 4
    # Cut the breather through the metal so the dark ink feed shows behind it.
    m.cut(obj, circle(0, 166, 19), 40, 141, gold)
    m.wire("Slit", [(0, 0, 24), (0, 149, dome(0, 149))], 4.5, ink)
    for sign in (-1, 1):
        pts = []
        for y in range(112, 289, 2):
            x = sign * (width(y) - 18)
            pts.append((x, y, dome(x, y)))
        m.wire("Engraved shoulder", pts, 2.7, ink)
    feed = m.turn("Feed", [(110, 17), (207, 55), (311, 64)], ebonite, 0, depth=0.42)
    for vertex in feed.data.vertices:
        vertex.co.z += 17 + 0.23 * vertex.co.y
    m.turn(
        "Grip",
        [(288, 79), (292, 88), (305, 89), (326, 80), (355, 77), (400, 82), (431, 92), (453, 92)],
        ebonite,
        86,
        depth=0.72,
    )
    m.band(292, 92, 18, gold, 86, 0.72)
    m.band(422, 94, 11, gold, 86, 0.72)
    m.band(442, 98, 19, gold, 86, 0.72)
    m.turn("Barrel", [(458, 94), (466, 99), (960, 99)], lacquer, 86, depth=0.72)


def pipette(m):
    rubber = finish("Spruce rubber", m.accent, 0.39, grain=0.12)
    black = finish("Vulcanised cuff", "232E31", 0.34, grain=0.075)
    glass = finish("Borosilicate", "F0FBFF", 0.075, glass=0.95, coat=0.18)
    tint = finish("Spruce dye", "0D8573", 0.14, coat=0.44)
    z = 88
    # Return along the inner wall to leave an open bore and a rounded glass lip.
    tube = m.turn(
        "Drawn glass",
        [
            (0, 18),
            (3, 22),
            (32, 24),
            (44, 28),
            (109, 57),
            (124, 61),
            (146, 62),
            (423, 62),
            (423, 51),
            (143, 51),
            (125, 50),
            (112, 47),
            (43, 17),
            (32, 14),
            (2, 13),
        ],
        glass,
        z,
        closed=True,
    )
    # Allow the studio light to reach the dye through the clear glass.
    tube.visible_shadow = False
    m.turn(
        "Pigment",
        [(1, 12), (35, 13), (46, 17), (111, 46), (128, 49), (260, 49), (270, 49), (267, 43), (264, 31), (261, 1)],
        tint,
        z,
    )
    m.turn(
        "Drop",
        [
            (-128, 1),
            (-126, 14),
            (-120, 25),
            (-111, 34),
            (-99, 40),
            (-86, 42),
            (-72, 41),
            (-57, 35),
            (-32, 19),
            (-18, 13),
            (-7, 12),
            (7, 12),
        ],
        tint,
        z,
    )
    for i in range(6):
        end = 0.32 if i % 2 else -0.13
        m.wire(
            "Graduation",
            [(62 * sin(a), 150 + 39 * i, z + 62 * cos(a)) for a in (end + j * (1.2 - end) / 20 for j in range(21))],
            3.2,
            black,
        )
    silver = steel()
    m.turn("Ferrule", [(380, 68), (384, 80), (391, 85), (421, 85)], silver, z, depth=0.84)
    m.band(393, 87, 9, silver, z, depth=0.84)
    m.turn(
        "Cuff",
        [(412, 88), (416, 110), (422, 120), (432, 124), (453, 124), (463, 119), (467, 108), (468, 77)],
        black,
        z,
        depth=0.69,
    )
    m.turn(
        "Squeeze bulb",
        [
            (463, 78),
            (478, 83),
            (497, 99),
            (520, 115),
            (545, 125),
            (573, 130),
            (618, 130),
            (656, 126),
            (687, 115),
            (713, 99),
            (735, 76),
            (748, 51),
            (756, 29),
            (759, 1),
        ],
        rubber,
        z,
        depth=0.67,
    )


def wrench(m):
    steel_face = finish("Forged nickel", "DFE4E5", 0.32, 0.69, grain=0.16, stretch=(1, 0.07, 1))
    forged = finish("Recessed shank", "9BA7AF", 0.41, 0.6, grain=0.14, stretch=(1, 0.12, 1))
    # Offset the jaws on the shank so the wrench can be flipped in a tight space.
    head = [
        *arc(0, 0, 164, 240, 124),
        (-79, 139),
        (-73, 130),
        (-73, 14),
        (-69, 3),
        (-37, -20),
        (37, -20),
        (69, 3),
        (73, 14),
        (73, 130),
        (79, 139),
        *arc(0, 0, 164, 56, -33),
    ]
    a = radians(-12)
    head = [(x * cos(a) - y * sin(a), 766 + x * sin(a) + y * cos(a)) for x, y in head]
    outline = [
        (-69, 112),
        (-60, 145),
        (-55, 260),
        (-55, 501),
        (-59, 555),
        (-69, 592),
        (-85, 621),
        *head,
        (85, 620),
        (66, 587),
        (57, 550),
        (55, 523),
        (55, 260),
        (60, 145),
        (69, 112),
        *arc(0, 0, 119, 50, -230, 56),
    ]
    socket = [(r * cos(i * pi / 12), r * sin(i * pi / 12)) for i, r in enumerate([62, 74] * 12)]
    body = m.plate("Combination wrench", outline, 3, 49, steel_face, 6, socket)
    body.modifiers["Rounded edges"].use_clamp_overlap = False
    slot = [*arc(0, 137, 31, 180, 360, 12), *arc(0, 589, 31, 0, 180, 12)]
    m.cut(body, slot, 36, 82, steel_face)
    m.plate("Brushed inset", slot, 34, 37, forged, 1)


def screwdriver(m):
    chrome = steel()
    grip = finish("Amber handle", m.accent, 0.26, coat=0.35, grain=0.066)
    black = finish("Rubber overmould", "262427", 0.36, grain=0.13)
    bit = finish("Tool steel", "717882", 0.32, 0.8)
    z = 86
    # A thin blade flares out from the round shank. Keep the ground faces planar.
    verts = [
        (x * w, y, z + h * t)
        for y, w, h in [(0, 46, 6), (24, 46, 10), (58, 42, 16), (112, 29, 24), (131, 27, 25)]
        for x, t in [(-1, 1), (1, 1), (1, -1), (-1, -1)]
    ]
    faces = [(i + j, i + (j + 1) % 4, i + (j + 1) % 4 + 4, i + j + 4) for i in range(0, 16, 4) for j in range(4)]
    faces.extend([(3, 2, 1, 0), (16, 17, 18, 19)])
    tip = m.solid("Ground blade", verts, faces, chrome, 4)
    tip.data.materials.append(bit)
    for f in tip.data.polygons[:4]:
        f.material_index = 1
    m.turn("Shank", [(92, 21), (110, 30), (126, 35), (143, 36), (590, 36)], chrome, z)
    m.turn("Bolster", [(540, 42), (544, 55), (550, 58), (614, 58)], black, z)
    m.band(553, 60, 14, chrome, z)
    m.turn(
        "Finger guard",
        [(580, 68), (585, 93), (595, 102), (614, 102), (625, 94), (640, 76), (672, 71), (698, 82)],
        black,
        z,
        depth=0.79,
    )
    m.band(599, 104, 14, grip, z, 0.79)

    def flute(y, r, angle):
        strength = max(0, min(1, (y - 689) / 50, (935 - y) / 54))
        return y, r - 16 * strength * max(0, cos(angle * 6)) ** 1.5

    profile = [
        (668, 73),
        (683, 82),
        (698, 93),
        (713, 102),
        (736, 111),
        (765, 114),
        (865, 114),
        (891, 113),
        (911, 109),
        (930, 102),
        (948, 88),
        (961, 66),
        (968, 43),
        (971, 1),
    ]
    m.turn("Fluted grip", profile, grip, z, shape=flute, depth=0.73, segments=144)
    for i in range(6):
        # Rounded rubber inserts follow the crown of each flute.
        a = i * pi / 3
        insert = m.turn(
            "Grip insert",
            [(710, 1), (715, 13), (725, 21), (739, 24), (893, 24), (907, 22), (917, 15), (923, 1)],
            black,
            0,
            segments=32,
            depth=0.72,
        )
        for v in insert.data.vertices:
            x, y, h = v.co
            r = 100 + h - 0.00084 * (y - 816) ** 2
            v.co = (r * sin(a) + x * cos(a), y, z + 0.73 * (r * cos(a) - x * sin(a)))


def ruler(m):
    maple = finish("Maple", "EAC789", 0.36, grain=0.20, stretch=(0.77, 0.018, 0.5), coat=0.13)
    red = finish("Red enamel", m.accent, 0.26, 0.18, coat=0.36)
    ink = finish("Inlaid graduations", "302B26", 0.48)
    gold = brass()
    m.plate("Rule", rectangle(-152, -840, 152, 840), 2, 38, maple, 8)
    m.plate("Cutting edge", rectangle(133, -840, 158, 840), 3, 39, gold, 4)
    for i in range(-19, 20):
        major = i % 5 == 0
        y = i * 36
        w, length = (9, 119) if major else (4, 57)
        m.plate("Division", rectangle(-145, y - w, -145 + length, y + w), 36, 38.5, ink, 0.6)
        if major:
            number = bpy.data.curves.new("Scale", "FONT")
            number.body = str(4 + i // 5)
            number.align_x, number.align_y = "CENTER", "CENTER"
            number.size = 86
            number.offset = 1.4
            text = m.add("Imprint", number, ink)
            text.location = (28, y, 38.5)
            text.rotation_euler.z = pi / 2

    # The slider bridges the scale, leaving the divisions visible through the sight.
    frame = rectangle(-189, -113, 198, 113, 32)
    window = rectangle(-145, -69, 95, 69, 15)
    m.plate("Enamel sliding index", frame, 44, 84, red, 10, window)
    for x in (-172, 177):
        m.plate("Guide", rectangle(x - 16, -92, x + 16, 92), 3, 58, red, 6)
    m.wire("Index hairline", [(-149, 0, 58), (-15, 0, 58)], 4, red)
    m.plate("Pointer", [(107, 23), (107, -23), (79, 0)], 57, 76, gold, 2)
    # The adjustment knob turns across the lower edge.
    stem = m.turn("Stem", [(188, 28), (222, 28)], gold, 42)
    stem.rotation_euler.z = -pi / 2
    knob = m.turn(
        "Knurled lock",
        [(207, 47), (210, 56), (215, 60), (250, 60), (255, 55), (259, 47)],
        gold,
        42,
        depth=0.67,
        segments=192,
        shape=lambda y, r, a: (y, r + (2.9 * cos(48 * a) if 215 <= y <= 250 else 0)),
    )
    knob.rotation_euler.z = -pi / 2
    m.plate("Pin", circle(148, 0, 29), 80, 91, gold, 4)
    m.plate("Slot", rectangle(144, -23, 152, 23, 3), 90, 92, ink, 0.6)


def camera(m):
    black = finish("Black anodised alloy", "262532", 0.28, 0.7, grain=0.09)
    nickel = finish("Champagne nickel", "E8D8BC", 0.24, 0.75, grain=0.085)
    gold = brass()
    rubber = finish("Grip rubber", "292727", 0.39, grain=0.15)
    ivory = finish("Flash diffuser", "FFF7E1", 0.27, coat=0.22)
    ruby = finish("Index enamel", "E95136", 0.18, coat=0.5)
    blue = finish("Coated optics", "C3DCFD", 0.075, glass=1.0)
    # A recessed shutter release and a ribbed flash window.
    m.plate("Shutter socket", rectangle(-369, 391, -143, 584, 40), 1, 29, black, 10)
    m.plate("Shutter release", rectangle(-355, 409, -157, 572, 29), 18, 56, gold, 16)
    for x in range(-329, -178, 13):
        m.plate("Shutter knurl", rectangle(x, 428, x + 5, 552, 2), 52, 58, gold, 1)
    m.plate("Flash mount", rectangle(150, 272, 375, 395, 35), 2, 30, black, 9)
    m.plate("Reflector", rectangle(162, 284, 363, 383, 27), 18, 42, nickel, 6)
    m.plate("Flash", rectangle(171, 293, 354, 374, 18), 37, 54, ivory, 7)
    for x in range(187, 348, 11):
        m.wire("Prism", [(x, 302, 54), (x, 365, 54)], 4, ivory)

    def lens(name, profile, material, **kwargs):
        return m.dial(name, 0, -32, profile, material, **kwargs)

    lens("Lens seat", [(11, 327), (16, 342), (33, 344), (42, 336), (44, 318)], black)
    lens(
        "Bayonet",
        [(38, 329), (44, 335), (54, 335), (61, 328), (64, 284), (63, 248), (35, 241)],
        nickel,
        closed=True,
    )
    lens(
        "Focus ring",
        [(58, 304), (67, 313), (103, 313), (110, 306), (116, 281), (116, 272), (109, 262), (72, 260)],
        rubber,
        closed=True,
        segments=640,
        shape=lambda z, r, a: (z + 3 * cos(128 * a) if z == 110 else z, r + 2 * cos(128 * a) if r >= 304 else r),
    )
    lens("Brass stripe", [(109, 279), (113, 284), (119, 281), (120, 270), (112, 266)], gold, closed=True)
    lens(
        "Filter mount",
        [(43, 264), (113, 269), (121, 265), (124, 256), (124, 233), (117, 222), (82, 210), (46, 210)],
        black,
        closed=True,
    )
    for r in [233, 242, 251]:
        lens("Stray light baffle", [(123, r + 3), (126, r), (123, r - 3)], black, closed=True)
    m.dial("Alignment dot", 0, 262, [(115, 12), (119, 13), (124, 9), (125, 1)], ruby)
    # Each leaf shares its curved edge with the next. Together they leave an octagonal pupil.
    pupil = finish("Pupil", "040317", 0.56)
    pupil.node_tree.nodes.get("Principled BSDF").inputs["Specular IOR Level"].default_value = 0
    lens("Optical chamber", [(44, 219), (53, 219)], pupil)
    colours = ["225773", "428990", "264F6E", "102C4D", "1C153A", "313161", "493C79", "164362"]
    for i, code in enumerate(colours):

        def seam(j, k):
            r = 91 + k * 136
            a = j * pi / 4 + 0.99 * k - 0.23 * k * k
            return r * cos(a), r * sin(a) - 32

        path = [seam(i, k / 20) for k in range(21)] + [seam(i + 1, k / 20) for k in range(20, -1, -1)]
        m.plate("Iris blade", path, 54, 64, finish("Blued metal", code, 0.34, 0.48), 3.2)
    # The rear face is almost flat. The front is a shallow spherical segment.
    glass = lens(
        "Front element",
        [(74, 1), (74, 198), (76, 213), (86, 218)]
        + [(160 - 70 * (r / 210) ** 2, r) for r in range(210, 0, -5)]
        + [(160, 1)],
        blue,
        segments=192,
    )
    glass.visible_shadow = False


def microphone(m):
    chrome = finish("Warm nickel", "E9E5DC", 0.25, 0.72, grain=0.08, stretch=(0.07, 1, 0.08))
    dark = finish("Acoustic lining", "1F2623", 0.7, grain=0.26)
    wire = finish("Woven steel", "899088", 0.37, 0.76)
    shell = finish("Lichen enamel", "757C53", 0.26, 0.14, coat=0.35, grain=0.08)
    gold = brass()
    amber = finish("Amber jewel", m.accent, 0.19, coat=0.35)
    bsdf = amber.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Emission Color"].default_value = colour("FF930A")
    bsdf.inputs["Emission Strength"].default_value = 0.56
    # A U-shaped bracket, a turned stem, and two adjustable pivot pins.
    m.turn("Stand", [(-580, 61), (-425, 61), (-396, 65), (-379, 76), (-362, 76)], chrome, 89)
    m.band(-440, 67, 18, gold, 89)
    yoke = [
        *arc(0, -22, 369, 180, 360, 64),
        *arc(335, 101, 34, 0, 180),
        *arc(0, -22, 301, 360, 180, 64),
        *arc(-335, 101, 34, 0, 180),
    ]
    m.plate("Suspension", yoke, 44, 140, chrome, 17)
    for side in (-1, 1):
        for label, profile, material in [
            ("Pivot", [(203, 38), (310, 38)], chrome),
            ("Washer", [(243, 51), (249, 55), (267, 55), (273, 51)], dark),
            ("Nut", [(365, 36), (374, 49), (395, 49), (401, 44), (404, 32)], gold),
        ]:
            pivot = m.turn(label, profile, material, 103)
            pivot.rotation_euler.z = -side * pi / 2
            pivot.location.y = 53
        m.dial("Screw", 335 * side, 53, [(137, 24), (142, 27), (150, 23), (152, 16)], gold)
        m.plate("Screw slot", rectangle(335 * side - 17, 49, 335 * side + 17, 57, 3), 150, 153, dark, 1)
    z, depth = 162, 0.70
    m.turn(
        "Microphone case",
        [
            (-244, 1),
            (-240, 65),
            (-228, 111),
            (-210, 144),
            (-183, 179),
            (-151, 202),
            (-108, 219),
            (-63, 225),
            (6, 225),
            (23, 218),
        ],
        shell,
        z,
        depth=depth,
    )
    m.band(2, 229, 23, gold, z, depth)
    m.dial("Lamp socket", 0, -103, [(299, 62), (313, 67), (321, 65), (328, 58), (328, 49)], dark)
    m.dial("Bezel", 0, -103, [(321, 57), (326, 60), (336, 54), (338, 44)], gold)
    m.dial("On air", 0, -103, [(336, 42), (343, 44), (355, 37), (362, 23), (365, 1)], amber)

    def radius(y):
        return 211 * sqrt(max(0, 1 - (max(0, y - 215) / 194) ** 2))

    # Twist two sets of fine wires in opposite directions over the curved windscreen.
    m.turn("Windscreen", [(y, radius(y)) for y in range(16, 404, 3)], dark, z, depth=depth)
    for direction in (-1, 1):
        for i in range(82):
            pts = []
            for y in range(20, 398, 4):
                a = 2 * pi * i / 82 + direction * y / 214
                r = radius(y) + 2
                pts.append((r * sin(a), y, z + depth * r * cos(a)))
            m.wire("Grille weave", pts, 2.2, wire)
    for y in [25, 94, 163, 232, 301, 366]:
        profile = [
            (y + d, radius(y + d) + r)
            for d, r in [(-7, 1), (-5, 11), (0, 18), (8, 20), (21, 20), (29, 17), (34, 10), (36, 1)]
        ]
        m.turn("Grille rib", profile, chrome, z, depth=depth)
    m.turn("Crown", [(393, 89), (399, 77), (405, 53), (409, 1)], chrome, z, depth=depth)
    # The central bridge follows the crown of the capsule.
    verts, faces = [], []
    for y in range(22, 407, 3):
        h = z + depth * (radius(y) + 20)
        for x, t in [(-23, 9), (23, 9), (23, -20), (-23, -20)]:
            verts.append((x, y, h + t))
        if y > 22:
            base = len(verts) - 8
            for j in range(4):
                a, b = base + j, base + (j + 1) % 4
                faces.append((a, b, b + 4, a + 4))
    faces.extend([(3, 2, 1, 0), tuple(range(len(verts) - 4, len(verts)))])
    bridge = m.solid("Bridge", verts, faces, chrome, 5)
    bridge.modifiers["Rounded edges"].use_clamp_overlap = False


def hourglass(m):
    z, depth = 206, 0.69
    glass = finish("Hand blown glass", "F5FBFF", 0.035, glass=1.0, coat=0.12)
    wood = finish("Lacquered cherry", "BC7649", 0.32, grain=0.22, stretch=(0.028, 0.62, 0.12), coat=0.19)
    trim = finish("End grain", "864828", 0.36, grain=0.19, stretch=(0.03, 0.57, 0.12))
    gold = brass()
    sand = finish("Terracotta sand", m.accent, 0.72, grain=0.52, stretch=(0.7, 0.7, 0.7))
    bsdf = sand.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Emission Color"].default_value = colour("FF9B24")
    bsdf.inputs["Emission Strength"].default_value = 0.16
    glitter = finish("Sunlit grains", "F4AA62", 0.52, grain=0.35)
    for sign in (-1, 1):

        def cap(name, profile, mat, sign=sign):
            rings = sorted((y * sign, r) for y, r in profile)
            m.turn(name, rings, mat, z, depth=0.66, segments=144)

        cap("Foot", [(315, 252), (318, 279), (326, 290), (343, 290)], gold)
        cap("Shoulder", [(331, 292), (337, 309), (354, 316), (361, 327)], trim)
        cap(
            "Turned end",
            [(351, 335), (355, 347), (363, 356), (376, 360), (412, 360), (426, 354), (435, 341), (439, 318)],
            wood,
        )
        cap("Inlaid brass", [(404, 359), (406, 362), (416, 362), (419, 356)], gold)
    for x in [-317, 317]:
        post = m.turn(
            "Stanchion",
            [
                (-359, 28),
                (-333, 28),
                (-329, 24),
                (-318, 22),
                (-312, 24),
                (-303, 24),
                (-298, 17),
                (298, 17),
                (303, 24),
                (312, 24),
                (318, 22),
                (329, 24),
                (333, 28),
                (359, 28),
            ],
            gold,
            z,
        )
        post.location.x = x
    # Two continuous glass walls meet at an open waist. Keep the pour inside the bore.
    half = [
        (0, 26),
        (13, 28),
        (30, 38),
        (47, 56),
        (78, 98),
        (128, 172),
        (162, 214),
        (195, 244),
        (225, 263),
        (258, 274),
        (284, 276),
        (310, 272),
        (332, 261),
    ]
    outer = [(-y, r) for y, r in half[:0:-1]] + half
    inner = [(y, r - 14) for y, r in reversed(outer)]
    bulb = m.turn("Hourglass", outer + inner, glass, z, depth=depth, closed=True, segments=192)
    bulb.visible_shadow = False
    m.turn(
        "Upper reservoir",
        [(0, 9)]
        + [(y, r - 18) for y, r in half[1:9]]
        + [(226, 237), (226, 209), (225, 155), (223, 93), (220, 59), (213, 28), (204, 3)],
        sand,
        z,
        depth=depth,
        segments=144,
    )
    m.turn(
        "Sand pile",
        [
            (-333, 237),
            (-311, 249),
            (-299, 247),
            (-290, 236),
            (-245, 172),
            (-196, 106),
            (-154, 49),
            (-134, 19),
            (-131, 4),
        ],
        sand,
        z,
        depth=depth,
        segments=144,
    )
    m.turn("Stream", [(-145, 10), (-81, 9), (-26, 10), (12, 11)], sand, z, depth=depth)
    # A seeded scatter keeps the stream and the grains on the sloping surface reproducible.
    rng = Random(19)
    verts, faces = [], []
    for i in range(1050):
        if i < 180:
            y = rng.uniform(-151, 8)
            x, h = rng.gauss(0, 6 - y * 0.011), rng.uniform(-6, 9)
        else:
            r, a = rng.uniform(17, 235), rng.uniform(-1.5, 1.5)
            x, h = r * sin(a), r * cos(a) * depth
            y = -121 - 0.718 * r + rng.gauss(0, 2.5)
        s = rng.uniform(0.9, 3.2)
        n = len(verts)
        verts.extend(
            [
                (x + s, y, z + h),
                (x, y + s, z + h),
                (x - s, y, z + h),
                (x, y - s, z + h),
                (x, y, z + h + s),
                (x, y, z + h - s),
            ]
        )
        for k in range(4):
            j = (k + 1) % 4
            faces.extend([(n + k, n + j, n + 4), (n + j, n + k, n + 5)])
    m.solid("Loose sand", verts, faces, glitter)


MODELS = {
    **OBJECTS,
    "pencil": pencil,
    "fountain_pen": fountain_pen,
    "pipette": pipette,
    "wrench": wrench,
    "screwdriver": screwdriver,
    "ruler": ruler,
    "camera": camera,
    "microphone": microphone,
    "hourglass": hourglass,
}


def build(model, x, y, angle, accent, **options):
    MODELS[model](Model(model, x, y, angle, accent), **options)
