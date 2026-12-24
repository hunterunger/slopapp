"""The other desktop objects in the herbarium. Dimensions in 1024-unit tile space."""

from math import cos, fsum, pi, radians, sin, sqrt
from random import Random

from workbench import arc, bpy, brass, circle, finish, rectangle, steel


def enamel(colour):
    return finish("Baked enamel", colour, 0.26, 0.13, coat=0.28, grain=0.08)


def cream():
    return finish("Porcelain", "FFF4DF", 0.21, coat=0.28, grain=0.038)


def dark():
    return finish("Blackened steel", "29272A", 0.32, 0.48, grain=0.08)


def timber(colour):
    return finish("Oiled wood", colour, 0.39, grain=0.27, stretch=(0.021, 0.79, 0.54), coat=0.12)


def box(m, name, x, y, w, h, bottom, top, mat, radius=0, bevel=0):
    return m.plate(name, rectangle(x - w / 2, y - h / 2, x + w / 2, y + h / 2, radius), bottom, top, mat, bevel)


def band(m, x, y, z, r, tube, mat):
    profile = [(z + tube * sin(i * pi / 16), r + tube * cos(i * pi / 16)) for i in range(32)]
    return m.dial("Rolled edge", x, y, profile, mat, closed=True, segments=160)


def stud(m, x, y, z, r, mat):
    return m.dial(
        "Rivet",
        x,
        y,
        [(z, r * 0.91), (z + 0.12 * r, r), (z + 0.28 * r, r * 0.94), (z + 0.41 * r, r * 0.70), (z + 0.5 * r, 1)],
        mat,
        segments=48,
    )


def screw(m, x, y, z, r, mat, ink, angle=0):
    stud(m, x, y, z, r, mat)
    slot = box(m, "Slot", 0, 0, r * 1.42, r * 0.24, z + r * 0.38, z + r * 0.52, ink, r * 0.09, 0.8)
    slot.location.xy = x, y
    slot.rotation_euler.z = radians(angle)


def legend(m, text, x, y, z, size, mat, weight=0):
    data = bpy.data.curves.new("Lettering", "FONT")
    data.body, data.align_x, data.align_y = text, "CENTER", "CENTER"
    data.size, data.offset = size, weight
    data.extrude, data.bevel_depth = 0.25, 0.35
    label = m.add("Lettering", data, mat)
    label.location = x, y, z
    return label


def bezel(m, paint, trim, ink):
    m.dial(
        "Case",
        0,
        0,
        [(4, 391), (10, 411), (26, 424), (47, 424), (61, 414), (64, 398), (64, 351), (23, 342), (1, 346)],
        ink,
        closed=True,
        segments=192,
    )
    m.dial(
        "Milled bezel",
        0,
        0,
        [
            (51, 413),
            (61, 417),
            (75, 413),
            (84, 402),
            (86, 377),
            (85, 359),
            (78, 344),
            (65, 338),
            (28, 338),
            (23, 348),
        ],
        paint,
        closed=True,
        segments=240,
    )
    band(m, 0, 0, 68, 411, 7, trim)
    band(m, 0, 0, 73, 345, 8, trim)
    band(m, 0, 0, 54, 336, 5, ink)


def pointer(m, angle, points, z, mat, b=4):
    obj = m.plate("Hand", points, z, z + 13, mat, b)
    obj.rotation_euler.z = -radians(angle)
    return obj


def gauge(m):
    ink, nickel, gold = dark(), steel(), brass()
    red, green = enamel("D43D2F"), enamel("19494C")
    bezel(m, green, nickel, ink)
    for a in range(45, 360, 90):
        screw(m, 380 * cos(radians(a)), 380 * sin(radians(a)), 84, 21, gold, ink, a - 25)
    for i in range(41):
        a = 214 - 6.2 * i
        major = i % 5 == 0
        mark = box(
            m, "Graduation", 0, 272 if major else 287, 15 if major else 6, 69 if major else 39, 35, 40, ink, 2, 1
        )
        mark.rotation_euler.z = radians(a - 90)
    for i, mat in enumerate([green, green, green, red]):
        a = 214 - 62 * i
        m.plate("Enamel scale", [*arc(0, 0, 325, a, a - 60, 40), *arc(0, 0, 299, a - 60, a, 40)], 38, 46, mat, 2)
    for i in range(5):
        a = radians(214 - 62 * i)
        legend(m, str(i * 25), 183 * cos(a), 183 * sin(a), 38, 62, ink, 1.6)
    legend(m, "%", 0, -180, 38, 94, green, 1.6)
    pointer(m, 40, [(-33, -111), (33, -111), (27, 99), (6, 280), (0, 299), (-6, 280), (-27, 99)], 60, red)
    pointer(m, 40, [(-36, -115), (36, -115), (30, -69), (-30, -69)], 72, ink)
    m.dial("Pivot", 0, 0, [(41, 54), (78, 61), (91, 57), (96, 44)], ink)
    band(m, 0, 0, 95, 41, 5, gold)
    stud(m, 0, 0, 92, 30, gold)


def clock(m):
    ink, gold = dark(), brass()
    navy = enamel("223953")
    red = enamel("CF502D")
    water = finish("Globe graticule", "5B95AB", 0.39, 0.21)
    bezel(m, navy, gold, ink)
    # Latitudes and meridians curve behind the hands on the engraved face.
    for i in (-2, -1, 0, 1, 2):
        path = []
        for k in range(-60, 61):
            t = k * pi / 120
            path.append((315 * cos(t) * sin(i * pi / 6), 315 * sin(t), 37))
        m.wire("Meridian", path, 7, water)
    for y in (-222, -118, 0, 118, 222):
        span = sqrt(315**2 - y * y)
        m.wire("Parallel", [(span * k / 40, y + 18 * (1 - (k / 40) ** 2), 37) for k in range(-40, 41)], 7, water)
    band(m, 0, 0, 39, 314, 8, water)
    for i in range(60):
        major = i % 5 == 0
        mark = box(
            m,
            "Hour" if major else "Minute",
            0,
            377,
            26 if major else 6,
            49 if major else 17,
            81,
            98 if major else 88,
            gold if major else cream(),
            2,
            2,
        )
        mark.rotation_euler.z = i * pi / 30
    for angle, length, w, z in [(-55, 213, 34, 65), (47, 296, 26, 87)]:
        pointer(m, angle, [(-w, -43), (w, -43), (w, length - 32), (0, length), (-w, length - 32)], z, ink)
        pointer(
            m,
            angle,
            [(-w * 0.46, 68), (w * 0.46, 68), (w * 0.46, length - 43), (0, length - 25), (-w * 0.46, length - 43)],
            z + 8,
            gold,
            2,
        )
    pointer(m, 155, [(-7, -84), (7, -84), (5, 305), (-5, 305)], 113, red, 2)
    band(m, 0, 0, 125, 42, 12, gold)
    stud(m, 0, 0, 121, 38, red)


def pour(mat):
    """Mix fine foam with crema by bending the successive pours around the stem."""
    import numpy as np

    n = 768
    y, x = np.mgrid[-270 : 270 : n * 1j, -270 : 270 : n * 1j]
    x = x + 0.12 * y + 3 * np.sin(0.043 * y) + 2 * np.sin(0.074 * x + 0.04 * y)
    y = y - 0.1 * x + 2.7 * np.sin(0.056 * x + 0.02 * y)
    d = np.hypot(x, y)
    x = np.abs(x)
    v = y - 0.0026 * x * x - 0.27 * x + 3 * np.sin(0.096 * x + 0.012 * y)
    milk = np.zeros_like(x)
    clamp = lambda a: np.clip(a, 0, 1)
    for i in range(5):
        t = x / (198 - 19 * i - 1.7 * i * i)
        dist = v + 175 - 49 * i - (t**4) * 23
        width = np.sqrt(clamp(1 - t**3)) * (20 + 4 * np.sin(i + 6 * t))
        milk = np.maximum(milk, clamp((width - np.abs(dist)) / 3) * clamp((1 - t) * 50))
        milk = np.maximum(milk, 0.53 * clamp(1 - np.abs(dist + width + 5) / 3.5) * clamp((1 - t) * 8))
    # Heart-shaped finish and the narrow pull through its centre.
    u = x / 86
    cap = 137 + 49 * np.sqrt(clamp(1 - (2 * u - 1) ** 2))
    point = 49 + 85 * (1 - np.sqrt(clamp(1 - u**1.3)))
    heart = clamp((cap - y) / 5) * clamp((y - point) / 6) * clamp((1 - u) * 28)
    milk = np.maximum(milk, heart)
    milk = np.maximum(milk, clamp(1 + (y + 195) * 0.055 - x) * clamp((y + 208) / 17) * clamp((126 - y) / 48))
    milk *= clamp((212 - d) / 16)
    swirl = np.sin(0.14 * v + 0.9 * np.sin(x * 0.071) + np.sin(0.08 * y))
    edge = clamp((d - 185) / 70)
    base = 0.86 + 0.055 * swirl + 0.055 * np.cos(v * 0.34) + edge * (0.8 + 0.21 * np.sin(d * 0.33))
    milk *= 0.90 + 0.06 * np.cos(v * 0.2) + 0.04 * swirl
    pixels = np.ones((n, n, 4), np.float32)
    for k, (brown, white) in enumerate(zip([0.40, 0.132, 0.041], [1, 0.87, 0.62])):
        pixels[:, :, k] = brown * base * (1 - milk) + white * milk
    pixels[:, :, :3] *= 1 + np.random.default_rng(42).normal(0, 0.049, (n, n, 1))
    art = bpy.data.images.new("Poured milk", n, n, float_buffer=True)
    art.pixels.foreach_set(pixels.ravel())
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    tex = nodes.new("ShaderNodeTexImage")
    tex.image = art
    # The coffee is turned on its side to face the lens. Map its X and -Z across the cup.
    mapping = nodes.new("ShaderNodeMapping")
    mapping.inputs["Rotation"].default_value.x = pi / 2
    mapping.inputs["Location"].default_value.y = 1
    links.new(nodes.new("ShaderNodeTexCoord").outputs["Generated"], mapping.inputs["Vector"])
    links.new(mapping.outputs[0], tex.inputs["Vector"])
    links.new(tex.outputs["Color"], nodes.get("Principled BSDF").inputs["Base Color"])


def latte(m):
    china, gold = cream(), brass()
    coffee = finish("Roast", "80411F", 0.26, grain=0.27, coat=0.22, stretch=(0.28, 0.28, 0.26))
    crema = finish("Crema", "C2834A", 0.48, grain=0.37)
    foam = finish("Microfoam", "FFF0CD", 0.51, grain=0.20)
    pour(coffee)
    x = -52
    # The handle passes behind the lip. It has an open centre and a fine gold line.
    handle = (
        [(207, 88, 84), (302, 95, 81)]
        + [(313 + 99 * cos(t * pi / 50), 95 * sin(t * pi / 50), 80) for t in range(25, -26, -1)]
        + [(207, -88, 84)]
    )
    m.wire("Handle", handle, 37, china)
    m.wire("Gilding", [(a, b, z + 36) for a, b, z in handle], 3.4, gold)
    m.dial(
        "Thrown cup",
        x,
        0,
        [
            (16, 188),
            (26, 224),
            (51, 262),
            (89, 289),
            (124, 299),
            (145, 299),
            (155, 293),
            (158, 278),
            (149, 267),
            (134, 263),
            (50, 246),
            (38, 200),
            (38, 1),
        ],
        china,
        segments=192,
    )
    band(m, x, 0, 156, 284, 5, gold)
    band(m, x, 0, 152, 292, 3, enamel(m.accent))
    m.dial(
        "Coffee", x, 0, [(91, 255), (122, 267), (127, 262), (126, 242), (124, 230), (124, 1)], coffee, segments=192
    )
    ring = [
        (x + (246 + 4 * sin(7 * a)) * cos(a), (246 + 4 * sin(7 * a)) * sin(a), 125)
        for a in (2 * pi * i / 200 for i in range(201))
    ]
    m.wire("Crema", ring, 7, crema)
    rng = Random(73)
    for k in range(164):
        a, r = rng.uniform(0, 2 * pi), rng.uniform(229, 259)
        m.dial(
            "Coffee bubble",
            x + r * cos(a),
            r * sin(a),
            [(124, rng.uniform(2, 7)), (130, 1)],
            foam if k % 4 == 0 else crema,
            segments=10,
        )


def paper(m, x, y, w, h, z, colour, tilt=0):
    page = box(m, "Paper", 0, 0, w, h, z, z + 9, finish("Flax paper", colour, 0.64, grain=0.12), 22, 3)
    page.location.xy = x, y
    page.rotation_euler.z = radians(tilt)
    return page


def crossbar(m, x, y, z, profile, mat):
    obj = m.turn("Roller", profile, mat, z)
    obj.rotation_euler.z = -pi / 2
    obj.location.xy = x, y
    return obj


def clipboard(m):
    chrome, black, red = steel(), dark(), enamel(m.accent)
    manila = finish("Manila", "B2925F", 0.5, grain=0.09)
    # The backplate is anchored to the leather above the stack.
    box(m, "Backplate", 0, 251, 496, 152, 39, 60, chrome, 36, 9)
    m.plate("Hanging loop", rectangle(-99, 281, 99, 428, 55), 14, 70, chrome, 11, rectangle(-54, 332, 54, 391, 26))
    box(m, "Jaw", 0, 217, 565, 149, 48, 111, red, 36, 24)
    box(m, "Rolled lip", 0, 150, 556, 31, 90, 116, red, 13, 7)
    crossbar(m, 0, 298, 105, [(-269, 25), (-262, 33), (262, 33), (269, 25)], chrome)
    for side in (-1, 1):
        x = side * 201
        crossbar(m, x, 298, 105, [(-44, 34), (-42, 41), (42, 41), (44, 34)], red)
        screw(m, x, 217, 112, 21, chrome, black, -18)
    coil = [(i * 1.8 - 99, 298 + 38 * cos(i * pi / 5), 105 + 38 * sin(i * pi / 5)) for i in range(111)]
    m.wire("Spring", coil, 8, black)
    for i in range(3):
        y = 25 - 164 * i
        colour = red if i == 0 else manila
        box(m, "Snippet tab", -213, y, 91, 107, 37, 52, colour, 16, 6)
        for j, w in enumerate([380, 269 - 39 * i]):
            box(m, "Snippet", w / 2 - 114, y + 24 - 51 * j, w, 27, 36, 42, colour, 12, 2)
    for y in [-58, -221]:
        box(m, "Divider", 0, y, 534, 4, 36, 38, manila)


def ledger(m):
    ink, gold, black = finish("Printer's ink", "383337", 0.58), brass(), dark()
    red = enamel(m.accent)
    saddle = finish("Calf binding", "7E4B30", 0.54, grain=0.29)
    box(m, "Buckle", 0, 288, 769, 121, 37, 61, saddle, 24, 9)
    for x in range(-285, 286, 114):
        band(m, x, 272, 64, 27, 5, gold)
        m.dial("Eyelet", x, 272, [(61, 23), (64, 23)], black)
        path = [
            (x, 272 + 127 * sin(a), 61 + 73 * sin(2 * a) - 39 * sin(a)) for a in (pi * i / 72 for i in range(37))
        ]
        m.wire("Wire binding", path, 14, gold)
        stud(m, x, 400, 18, 23, black)
    for y in [178, 14, -167, -357]:
        box(m, "Ruling", 0, y, 746, 3, 36, 37, finish("Faint rule", "BBAE93", 0.56))
    box(m, "Margin", -207, -135, 4, 722, 36, 37, finish("Margin", "C88B7E", 0.61))
    # Right aligned figures are set in individual columns so the decimal places line up.
    for digits, y, mat in [("128", 98, ink), ("46", -69, ink), ("174", -273, red)]:
        for i, ch in enumerate(reversed(digits)):
            legend(m, ch, 225 - i * 133, y, 39, 176, mat, 3.1)
    box(m, "Add", -218, -65, 132, 35, 37, 52, ink, 10, 5)
    box(m, "Add", -218, -65, 35, 132, 37, 52, ink, 10, 5)
    box(m, "Sum rule", 0, -161, 591, 13, 36, 40, ink, 5, 1)


def typewriter(m):
    nickel, black, gold = steel(), dark(), brass()
    violet = enamel("56374E")
    key = enamel(m.accent)
    linen = cream()
    for i, w in enumerate([472, 362, 228]):
        box(m, "Typed line", w / 2 - 242, 312 - i * 89, w, 32, 36, 40, violet, 12, 1)
    box(m, "Cursor", 6, 133, 13, 63, 36, 43, key, 4, 1)
    box(m, "Typewriter body", 0, -313, 1180, 614, 1, 57, violet, 84, 35)
    crossbar(
        m,
        0,
        26,
        95,
        [(-457, 32), (-441, 48), (-379, 48), (-371, 57), (371, 57), (379, 48), (441, 48), (457, 32)],
        black,
    )
    for x in [-425, 425]:
        crossbar(m, x, 26, 95, [(-35, 52), (-28, 68), (28, 68), (35, 52)], nickel)
        for i in range(-2, 3):
            crossbar(m, x + i * 10, 26, 95, [(-3, 67), (0, 71), (3, 67)], black)
    crossbar(m, 0, -39, 132, [(-397, 11), (-389, 15), (389, 15), (397, 11)], nickel)
    for x in [-242, 242]:
        crossbar(m, x, -39, 132, [(-43, 21), (-37, 31), (37, 31), (43, 21)], black)
    m.plate("Paper guide", [(-81, -74), (81, -74), (45, 26), (-45, 26)], 153, 173, gold, 7)
    box(m, "Index", 0, -14, 9, 43, 172, 175, black)
    # Surround a wide expansion key with two enamel typewriter keys.
    for x, letter in [(-409, "A"), (409, "S")]:
        m.dial("Key top", x, -266, [(51, 118), (90, 129), (116, 119), (122, 97)], black)
        band(m, x, -266, 119, 111, 12, nickel)
        legend(m, letter, x, -266, 123, 145, linen, 1.2)
    for w, h, r, z, mat in [(501, 300, 112, 95, black), (487, 285, 106, 126, gold), (449, 251, 89, 145, key)]:
        box(m, "Expansion key", 0, -265, w, h, 60, z, mat, r, 14)
    for x in [-76, 76]:
        m.plate(
            "Chevron",
            [(x - 70, -186), (x - 10, -186), (x + 69, -265), (x - 10, -344), (x - 70, -344), (x + 6, -265)],
            144,
            154,
            black,
            4,
        )
    box(m, "Space", 0, -514, 643, 119, 54, 101, black, 49, 20)


def wastebasket(m):
    porcelain, gold, ink = cream(), brass(), dark()
    mint = finish("Sage enamel", "BBCEBD", 0.29, 0.16, coat=0.24)
    paper(m, 146, 172, 261, 325, 25, "F9F0DD", -16)
    paper(m, 172, 123, 300, 304, 39, "F4CE87", -29)
    for y in [261, 214, 167]:
        line = box(m, "File contents", 0, 0, 123, 16, 36, 40, ink, 6, 1)
        line.location.xy = 195 + (y - 200) * 0.28, y
        line.rotation_euler.z = radians(-16)
    for label, w, h, r, depth, mat in [
        ("Application", 392, 392, 83, 115, enamel(m.accent)),
        ("Remove", 247, 67, 31, 137, porcelain),
    ]:
        obj = box(m, label, 0, 0, w, h, 57 if depth == 115 else 112, depth, mat, r, 18 if depth == 115 else 9)
        obj.location.xy = -57, 189
        obj.rotation_euler.z = radians(16)
    # Roll the upper edge toward the viewer so the files enter behind the front wall.
    m.plate("Inside", [(x, y * 0.19) for x, y in circle(0, 0, 341, 144)], 5, 27, ink, 8)
    z = 170
    flutes = lambda y, r, a: (y, r - 31 * max(0, cos(16 * a)) ** 2 * max(0, min(1, (y + 384) / 33, (-y - 51) / 30)))
    m.turn(
        "Fluted enamel",
        [
            (-410, 220),
            (-405, 245),
            (-391, 257),
            (-379, 260),
            (-363, 264),
            (-338, 266),
            (-104, 304),
            (-84, 308),
            (-58, 311),
            (-39, 314),
            (-13, 324),
        ],
        porcelain,
        z,
        shape=flutes,
        depth=0.47,
        segments=280,
    )
    m.band(-406, 265, 26, mint, z, 0.48)
    m.turn(
        "Rolled lip",
        [(-44, 320), (-37, 354), (-20, 372), (10, 374), (30, 359), (37, 333)],
        porcelain,
        z,
        depth=0.53,
    )
    m.band(-26, 374, 12, gold, z, 0.533)
    for x, y, r in [(-358, 202, 64), (-308, 308, 30)]:
        m.plate(
            "Gleam",
            [(x + r * cos(a) ** 3, y + r * sin(a) ** 3) for a in (i * pi / 32 for i in range(64))],
            15,
            37,
            gold,
            3,
        )


def crate(m):
    charcoal = enamel("383B3D")
    oak, ash, gold, black = timber("C08246"), timber("D9A367"), brass(), dark()
    box(m, "Interior", 0, -178, 784, 451, 2, 21, timber("533121"), 27, 10)
    box(m, "Back rail", 0, 15, 778, 88, 16, 37, oak, 14, 9)
    paper(m, 124, 105, 410, 422, 41, "F5E8CA", -12)
    paper(m, 158, 112, 390, 412, 54, "FFFAED", -17)
    for j in range(3):
        stroke = box(m, "Text", 0, 0, 170, 17, 64, 66, finish("Graphite", "90887C"), 6, 1)
        stroke.location.xy = 203 - j * 12, 227 - j * 41
        stroke.rotation_euler.z = radians(-17)
    folder = m.plate(
        "Manila folder",
        [
            (-230, -230),
            (-230, 166),
            (-221, 185),
            (-205, 190),
            (-64, 190),
            (-37, 181),
            (-7, 137),
            (201, 137),
            (221, 128),
            (229, 109),
            (229, -230),
        ],
        78,
        95,
        finish("File stock", "F1BF57", 0.48, grain=0.13),
        8,
    )
    folder.rotation_euler.z = radians(10)
    folder.location.xy = -121, 207
    for j, mat in enumerate([enamel("DA9233"), enamel(m.accent)]):
        obj = box(m, "Folder face", 0, 0, 469, 279, 94 + j * 12, 106 + j * 12, mat, 19, 5)
        obj.location.xy = -117, 138 - 13 * j
        obj.rotation_euler.z = radians(10)
    tag = box(m, "Tab", 0, 0, 148, 30, 96, 109, cream(), 8, 2)
    tag.location.xy = -276, 334
    tag.rotation_euler.z = radians(10)
    for i, y in enumerate([9, -144, -297]):
        box(m, "Oak slat", 0, y, 816, 140, 121, 187, ash if i == 0 else oak, 14, 12)
    for x in [-337, 337]:
        box(m, "Corner strap", x, -147, 85, 467, 118, 208, charcoal, 16, 9)
        for y in [7, -145, -294]:
            screw(m, x, y, 208, 22, gold, black, (x + y) % 112 - 56)
    # A small recessed handhold and brass label holder.
    box(m, "Handhold", 0, 10, 274, 73, 185, 191, black, 35, 2)
    m.plate(
        "Label frame", rectangle(-168, -213, 168, -77, 13), 186, 208, gold, 6, rectangle(-126, -182, 126, -106, 9)
    )
    box(m, "Card", 0, -144, 261, 81, 187, 193, cream(), 4, 1)
    for x in [-145, 145]:
        stud(m, x, -145, 207, 10, black)
    for y in [-161, -130]:
        box(m, "Label", 0, y, 161 if y == -130 else 114, 11, 193, 196, black, 4, 1)


def switch(m):
    purple, ink = enamel("6F6B9B"), dark()
    gold, ivory, red = brass(), cream(), enamel(m.accent)
    for x in [-139, 139]:
        box(m, "Switch contact", x, -341, 56, 147, 19, 54, gold, 12, 8)
    box(m, "Bottom housing", 0, -211, 476, 231, 6, 66, purple, 46, 20)
    box(m, "Socket", 0, -158, 412, 140, 67, 89, ink, 21, 7)
    box(m, "Plunger", 0, -54, 128, 190, 88, 141, red, 12, 8)
    for side in [-1, 1]:
        box(m, "Latch", side * 208, -209, 67, 108, 62, 99, ivory, 12, 6)
    coil = [(142 * cos(a), -207 + 10 * a, 152 + 84 * sin(a)) for a in (i * pi / 40 for i in range(370))]
    m.wire("Return spring", coil, 18, gold)
    box(m, "Switch flange", 0, -257, 542, 83, 70, 176, purple, 16, 11)
    # Stacked, tapering profiles create the front skirt and dished keycap.
    box(m, "Skirt", 0, 130, 638, 399, 108, 222, finish("ABS", "C8BBAE", 0.34), 75, 30)
    box(m, "Face", 0, 187, 627, 416, 203, 275, ivory, 84, 30)
    bolt = [(61, 362), (-161, 150), (-39, 150), (-70, 8), (166, 236), (37, 236)]
    m.plate("Lightning", bolt, 270, 306, red, 9)


def chain(m):
    silver, gold, ink = steel(), brass(), dark()
    blue = enamel("1D405E")
    box(m, "Browser bar", 0, 451, 1190, 300, 3, 38, blue, 18, 14)
    box(m, "Lower rim", 0, 302, 1180, 22, 13, 42, ink, 5, 7)
    for x, c in [(-353, "CE5E46"), (-243, "E8B442"), (-133, "70AB83")]:
        stud(m, x, 398, 38, 47, ink)
        stud(m, x, 398, 57, 36, enamel(c))
    box(m, "Address well", 164, 398, 441, 97, 37, 53, ink, 47, 7)
    box(m, "Address bar", 164, 398, 419, 75, 50, 61, cream(), 36, 5)
    # Tilt the links in opposite directions so each passes through the other.
    for side, mat in [(1, silver), (-1, gold)]:
        loop = [*arc(0, 132, 122, 0, 180, 64), *arc(0, -132, 122, 180, 360, 64)]
        path = []
        for x, v in loop:
            y = v + side * 166
            path.append((0.90 * (x + y) / sqrt(2), 0.90 * (y - x) / sqrt(2) - 106, 136 + 0.61 * x * side))
        link = m.wire("Forged link", path, 51, mat)
        link.data.splines[0].use_cyclic_u = True


def branch(m):
    nickel, gold = steel(), brass()
    violet, ivory = enamel("54456B"), cream()
    # A polished main track and a brass offshoot meet inside the lower commit.
    m.turn("Main branch", [(-264, 55), (258, 55)], nickel, 72).location.x = -184
    path = []
    for j in range(101):
        t = j / 100
        x = -184 + 396 * (3 * t * t - 2 * t**3)
        y = -251 + 470 * (1.48 * t - 1.7 * t * t + 1.22 * t**3)
        path.append((x, y, 72))
    m.wire("Offshoot", path, 54, gold)
    for x, y, mat in [(-184, -251, nickel), (-184, 258, nickel), (212, 219, gold)]:
        m.dial(
            "Socket", x, y, [(12, 111), (25, 125), (103, 125), (132, 118), (141, 96), (141, 81)], mat, segments=120
        )
        band(m, x, y, 131, 103, 11, ivory)
        m.dial("Inset", x, y, [(139, 91), (148, 89), (155, 81), (156, 67)], violet)
        stud(m, x, y, 154, 59, ivory if mat == nickel else enamel(m.accent))


def reel(m):
    ink, gold, nickel = dark(), brass(), steel()
    front = finish("Satin aluminium", "CCD1D4", 0.34, 0.68, grain=0.09, stretch=(0.04, 1, 0.08))
    m.dial("Film", 0, 0, [(11, 259), (21, 275), (51, 275), (63, 268)], ink, segments=160)
    for r in range(117, 253, 15):
        band(m, 0, 0, 64, r, 3, finish("Film edge", "524743", 0.4, 0.29))
    plate = m.plate("Spool", circle(0, 0, 282, 160), 72, 114, front, 9)
    for i in range(5):
        a = 2 * pi * i / 5 + pi / 2
        m.cut(plate, circle(185 * cos(a), 185 * sin(a), 70), 52, 144, front)
        stud(m, 154 * cos(a + pi / 5), 154 * sin(a + pi / 5), 114, 10, ink)
    band(m, 0, 0, 115, 273, 8, nickel)
    m.dial("Hub", 0, 0, [(109, 102), (127, 108), (137, 102), (143, 84)], ink)
    band(m, 0, 0, 141, 90, 5, gold)
    m.plate("Play", [(-31, -57), (62, 0), (-31, 57)], 142, 164, cream(), 8)
    for turn in [0, 180]:
        shape = [
            *arc(0, 0, 415, 178, 40, 80),
            (367, 307),
            (379, 93),
            (237, 199),
            *arc(0, 0, 348, 40, 178, 80),
            *list(arc(-381, 13, 33.5, -2, -182, 18))[1:-1],
        ]
        arrow = m.plate("Conversion arrow", shape, 22, 85, gold, 13)
        arrow.modifiers["Rounded edges"].use_clamp_overlap = False
        arrow.rotation_euler.z = radians(turn)


def press(m):
    ink, steelwork, gold = dark(), steel(), brass()
    red = enamel(m.accent)
    # The scenic print is a stack of coloured paper, cut from farthest to nearest.
    box(m, "Photograph", 0, 0, 722, 403, 6, 53, cream(), 43, 16)
    box(m, "Sky", 0, 1, 631, 315, 49, 58, finish("Sky", "9CCADB", 0.5), 18, 3)
    m.dial("Sun", 157, 66, [(57, 66), (63, 69), (72, 67), (76, 62)], red)
    slate = enamel("37666B")
    m.plate(
        "Far mountains",
        [
            (-315, -136),
            (-151, -12),
            (-47, -84),
            (75, 44),
            (200, -64),
            (265, -17),
            (315, -52),
            (315, -148),
            (-315, -148),
        ],
        58,
        81,
        enamel("5B9085"),
        4,
    )
    m.plate(
        "Near mountains",
        [(-315, -143), (-315, -67), (-125, 124), (87, -88), (166, -20), (315, -144), (307, -156), (-302, -156)],
        80,
        99,
        slate,
        4,
    )
    m.plate("Snow", [(-220, 28), (-125, 123), (-33, 28), (-94, 53), (-126, 24), (-161, 52)], 97, 106, cream(), 3)
    # The arrows act on the jaws of the press.
    for sign in (-1, 1):
        y = sign * 232
        box(m, "Press pad", 0, sign * 204, 555, 26, 13, 50, ink, 9, 5)
        box(m, "Jaw", 0, y, 625, 58, 18, 86, steelwork, 19, 10)
        for x in [-253, 253]:
            screw(m, x, y, 86, 17, gold, ink, -23)
        arrow = [
            (-65, 428),
            (65, 428),
            (65, 355),
            (144, 355),
            (151, 340),
            (13, 215),
            (-13, 215),
            (-151, 340),
            (-144, 355),
            (-65, 355),
        ]
        m.plate("Compression", [(x, sign * y) for x, y in arrow], 68, 135, red, 13)


def contour(start, *segments):
    """Sample cubic outlines of cast letters and the original stacked mark."""
    shape = [start]
    for curve in segments:
        if len(curve) == 2:
            shape.append(curve)
            continue
        points = [shape[-1], curve[0:2], curve[2:4], curve[4:6]]
        for j in range(1, 21):
            t = j / 20
            weights = [(1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t**3]
            # These coordinates are part of the launcher's photo fingerprint. Built-in
            # sum changed its floating-point algorithm between Python 3.9 and 3.12.
            shape.append(tuple(fsum(w * p[k] for w, p in zip(weights, points)) for k in range(2)))
    if shape[0] == shape[-1]:
        shape.pop()
    return shape


def typeblock(m):
    bronze = finish("Cast brass", "F5BC59", 0.27, 0.59, grain=0.075, stretch=(0.05, 0.84, 0.3))
    black = dark()
    face = enamel("214D50")
    box(m, "End grain", 0, -40, 620, 682, 5, 76, timber("9A5C34"), 59, 20)
    box(m, "Boxwood", 0, -4, 622, 679, 65, 107, timber("CC9055"), 58, 16)
    box(m, "Chase", 0, 21, 580, 591, 102, 128, black, 33, 12)
    box(m, "Face", 0, 20, 556, 567, 121, 145, face, 26, 10)
    for y in [-220, 251]:
        box(m, "Guide", 0, y, 514, 7, 144, 148, bronze, 3, 1)
    # A two-storey serif a with a ball terminal and an open tail.
    outline = contour(
        (-133, 83),
        (-240, 82, -200, 218, -30, 218),
        (72, 218, 137, 182, 137, 92),
        (137, -119),
        (137, -169, 172, -160, 196, -123),
        (213, -140),
        (182, -215, 74, -226, 45, -155),
        (-94, -259, -209, -178, -195, -85),
        (-187, -6, -100, 26, 39, 51),
        (39, 114),
        (39, 205, -100, 207, -128, 171),
        (-61, 164, -67, 83, -133, 83),
    )
    counter = contour((39, 11), (-57, -7, -92, -44, -92, -95), (-92, -157, -23, -179, 39, -122))
    letter = m.plate("Letterpress a", outline, 142, 212, bronze, 9, counter)
    letter.modifiers["Rounded edges"].use_clamp_overlap = False
    for x in [-208, 208]:
        screw(m, x, -292, 107, 17, black, bronze, -15)
    box(m, "Type nick", 0, -301, 211, 21, 106, 111, black, 9, 2)


def stack(m, front, back):
    # Exact outlines from the owner's mark, including its separate lower crescent.
    gold = brass()
    tile = finish("Birch veneer", "FFF0CF", 0.33, grain=0.15, stretch=(0.04, 0.73, 0.18), coat=0.16)
    m.plate("Gilded lower layer", back, 4, 26, gold)
    # Loft the curved brass face between the two sides of the crescent.
    # Its bevel tapers to zero at each tip, where a fixed edge radius would fold.
    import numpy as np

    tip = min((i for i, (x, y) in enumerate(back) if x < 0), key=lambda i: -back[i][1])

    def sample(points):
        xy = np.array(points)
        u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(xy, axis=0), axis=1))]
        ts = np.linspace(0, u[-1], 301)
        return np.column_stack([np.interp(ts, u, column) for column in xy.T])

    outer = sample(back[: tip + 1])
    inner = sample(back[:1] + back[: tip - 1 : -1])
    verts, faces = [], []
    for i, (a, b) in enumerate(zip(outer, inner)):
        rise = min(31, np.linalg.norm(b - a) * 0.50)
        for j in range(33):
            t = j * pi / 32
            x, y = (a + b + (a - b) * cos(t)) / 2
            verts.append((x, y, 25.8 + rise * sin(t) ** 0.72))
            if i and j:
                n = len(verts) - 1
                faces.append((n - 34, n - 33, n, n - 1))
    m.solid("Crescent", verts, faces, gold, smooth=True)

    def layer(name, zoom, offset, z, h, mat, b):
        path = [(x * zoom, 73 + (y - 73) * zoom + offset) for x, y in front]
        obj = m.plate(name, path, z, z + h, mat, b)
        obj.modifiers["Rounded edges"].use_clamp_overlap = False

    layer("Ochre binding", 1, -22, 26, 38, enamel(m.accent), 14)
    layer("Brass edge", 1, -11, 59, 30, gold, 11)
    layer("Top sheet", 1, 0, 81, 62, tile, 23)
    m.wire("Fine rule", [(x * 0.865, 73 + (y - 73) * 0.842, 142) for x, y in front], 3.7, gold).data.splines[
        0
    ].use_cyclic_u = True


OBJECTS = {
    "gauge": gauge,
    "clock": clock,
    "latte": latte,
    "clipboard": clipboard,
    "ledger": ledger,
    "typewriter": typewriter,
    "wastebasket": wastebasket,
    "crate": crate,
    "switch": switch,
    "chain": chain,
    "branch": branch,
    "reel": reel,
    "press": press,
    "typeblock": typeblock,
    "stack": stack,
}
