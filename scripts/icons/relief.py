#!/usr/bin/env python3
"""Sculpt and photograph the herbarium artwork. See brand/ICONS.md for the artist workflow."""
import argparse
import io
import json
import os
import subprocess
import tempfile
from pathlib import Path

import herbarium as h
import numpy as np
import resvg_py
from PIL import Image
from PIL.PngImagePlugin import PngInfo
from scipy.interpolate import CubicSpline
from scipy.ndimage import distance_transform_edt, gaussian_filter

HERE = Path(__file__).resolve().parent
OUT = Path(h.RENDERS) / "relief"
# Roughness, metallic fraction, grain strength. The third channel controls the
# scale mix in the Blender shader, from a smooth glaze to pebbled hide.
MATERIALS = {
    "leather": (.49, 0, 1),
    "paper": (.65, 0, .35),
    "ceramic": (.235, 0, .055),
    "lacquer": (.29, .08, .12),
    "brass": (.31, .72, .21),
    "steel": (.33, .66, .22),
    "iron": (.41, .52, .32),
    "wood": (.42, .03, .31),
    "ink": (.56, 0, .24),
    "glass": (.14, .13, 0),
}
GOLD = "#E9B35E"


def rgb(code):
    v = np.array(h.hx(code), dtype=np.float32)
    return np.where(v < .04045, v / 12.92, ((v + .055) / 1.055) ** 2.4)


def smooth(lo, hi, value):
    t = np.clip((value - lo) / (hi - lo), 0, 1)
    return t*t*(3 - 2*t)


def ridge(d, radius):
    return np.exp(-((d / radius) ** 2))


def rounded(d, radius):
    return np.sqrt(1 - (1 - np.clip(d / radius, 0, 1)) ** 2)


# One half-corner of the macOS mask. Fit the averaged alpha boundary of a
# 2048 px ictool export in a frame rotated 45 degrees. Every 16 units along
# the diagonal tangent, store the perpendicular coordinate, in 1024 pt units.
CORNER = CubicSpline(
    np.arange(0, 257, 16),
    [110.1513, 110.5381, 111.8626, 114.2792, 117.8997, 122.8033, 129.0514, 136.6984,
     145.7769, 156.2899, 168.1755, 181.2814, 195.3007, 209.8712, 224.6577, 239.9794, 256],
    bc_type=((1, 0.), (1, 1.)),
)


def tile_edge(x, y):
    """Signed distance to the mask in the band used for the rim and impression."""
    a, b = 512 - np.abs(x-512), 512 - np.abs(y-512)
    edge = np.minimum(a, b)
    tangent = np.abs(a-b) * .70710678
    corner = (tangent < 256) & (edge < 144)
    t = tangent[corner]
    normal = (a[corner] + b[corner]) * .70710678
    # Solve for the nearest point on the curve. Offsetting along its normal
    # keeps both grooves a constant distance from the cut all the way around.
    u = t
    for _ in range(4):
        slope = CORNER(u, 1)
        gap = CORNER(u) - normal
        u = np.clip(u - (u-t + gap*slope) / (1 + slope**2 + gap*CORNER(u, 2)), 0, 256)
    offset = (normal - CORNER(u)) * np.hypot(1, CORNER(u, 1))
    edge[corner] = np.where(u < 256, offset, edge[corner])
    return edge


def distance(svg, n):
    """Signed distance in design units. Smooth the pixel stair steps before beveling."""
    data = resvg_py.svg_to_bytes(svg_string=h.svg_doc(svg), width=n, height=n, skip_system_fonts=True)
    inside = np.asarray(Image.open(io.BytesIO(data)))[:, :, 3] >= 128
    signed = distance_transform_edt(inside) - distance_transform_edt(~inside)
    signed -= np.sign(signed)*.5
    return gaussian_filter(signed.astype(np.float32), max(1.2, n / 800)) * (1024 / n)


class Relief:
    def __init__(self, spec, n):
        self.spec = spec
        self.palette = h.colours(spec)[0]
        self.n = n
        side = (np.arange(n, dtype=np.float32) + .5) * (1024 / n)
        self.x, self.y = np.meshgrid(side, side)
        self.edge = tile_edge(self.x, self.y)
        self.height = np.zeros_like(self.x)
        self.pigment = np.zeros((n, n, 3), dtype=np.float32)
        self.finish = np.zeros_like(self.pigment)
        self.shape = {p.name: distance(p.svg, n) for p in spec.parts()}
        self.paint(1, spec.tile, "leather")
        # A pair of creases pressed with a heated wheel. Leave a quiet rim.
        self.groove(self.edge - 46, 5, 6)
        self.groove(self.edge - 60, 2.2, 2.3)
        self.impress("ground")

    def paint(self, mask, code, material=None):
        amount = np.asarray(mask, dtype=np.float32)[..., None]
        colour = rgb(self.palette.get(code, code)) if isinstance(code, str) else code
        self.pigment += (colour - self.pigment) * amount
        if material:
            target = np.array(MATERIALS[material], dtype=np.float32)
            self.finish += (target - self.finish) * amount

    def groove(self, d, width, depth, strength=.52):
        line = ridge(d, width)
        self.height -= line * depth
        self.pigment *= (1 - strength * line)[..., None]

    def impress(self, name):
        pr = self.spec.print
        if pr.on != name:
            return
        image = Image.open(h.print_png(self.spec)).getchannel("A")
        ink = np.array(image.resize((self.n, self.n), Image.Resampling.LANCZOS), dtype=np.float32) / 255
        if pr.mask:
            mask = h.svg_doc('<rect width="1024" height="1024" fill="black"/>' + pr.mask)
            data = resvg_py.svg_to_bytes(svg_string=mask, width=self.n, height=self.n)
            ink *= np.asarray(Image.open(io.BytesIO(data)).convert("L"), dtype=np.float32) / 255
        if name == "ground":
            ink *= smooth(68, 73, self.edge)
        else:
            ink *= smooth(8, 14, self.shape[name])
        for other in pr.clear:
            ink *= smooth(28, 34, -self.shape[other])
        # A blind impression in hide, a finer inked impression on paper or porcelain.
        grain = gaussian_filter(ink, self.n / 1024)
        self.height -= grain * (3.3 if name == "ground" else 1.15)
        self.pigment *= (1 - ink * (.54 if name == "ground" else .34))[..., None]

    def piece(self, d, code, material, top, bevel=12, crown=0):
        """Set a piece into a recessed bed, then roll its shoulder up to the face."""
        lip = min(4, bevel * .45)
        join = smooth(-lip, lip, d)
        self.groove(d + lip, lip * 1.6, min(4, bevel / 3), .55)
        face = top - bevel * .77 * (1 - rounded(d, bevel)) + crown * smooth(0, 90, d)
        self.height += (face - self.height) * join
        self.paint(smooth(-1, 1, d), code, material)
        if material == "paper":
            # The pulp takes dye unevenly. Fine fibres lie across the sheet.
            rng = np.random.default_rng(21)
            pulp = rng.standard_normal(d.shape, dtype=np.float32)
            fibres = gaussian_filter(pulp, (.8, 5))
            tooth = smooth(0, 8, d) * (pulp*.04 + fibres*.34)
            self.pigment *= (1 + tooth)[..., None]
            self.height += tooth * 1.4

    def finish_edge(self):
        self.height -= 40 * (1 - rounded(self.edge, 49))
        self.pigment *= (.77 + .23 * smooth(0, 40, self.edge))[..., None]

    def save(self, path):
        self.finish_edge()
        tools = [vars(t) for t in self.spec.tools]
        np.savez(path, height=self.height, pigment=self.pigment, finish=self.finish,
                 tools=json.dumps(tools), accent=self.spec.accent)


def awake(s):
    plate = s.shape["saucer"]
    s.piece(plate, "#DEA7A0", "ceramic", 26, 15)
    s.height -= smooth(19, 113, plate) * 14
    s.impress("saucer")
    s.paint(ridge(plate - 12, 3.2), GOLD, "brass")
    s.groove(plate - 23, 2.7, 1.4, .21)


def snapper(s):
    s.piece(s.shape["band"], "#743E2F", "leather", 12, 9)
    s.groove(s.shape["band"] - 17, 2.2, 2)


ART = {"Awake": awake, "Snapper": snapper}


def assemble(s):
    if not s.spec.relief and s.spec.tools and s.spec.name not in ART:
        return  # Any remaining paths are masks for the print.
    if s.spec.name in ART:
        ART[s.spec.name](s)
        return
    for part in reversed(s.spec.parts()):
        material, top, bevel = s.spec.relief[part.name]
        d = s.shape[part.name]
        s.piece(d, part.role, material, top, bevel)
        s.impress(part.name)


def photographs(spec, path):
    """Downsample in linear light. Lower midtones at night but keep the highlights."""
    with Image.open(path) as image:
        if image.size != (2048, 2048):
            raise ValueError("Only full-size renders can be installed")
        encoded = np.array(image.convert("RGB"), dtype=np.float32) / 255
    pixels = np.where(encoded < .04045, encoded / 12.92, ((encoded + .055) / 1.055) ** 2.4)
    day = pixels.reshape(1024, 2, 1024, 2, 3).mean(axis=(1, 3))
    value = day @ np.array([.2126, .7152, .0722], dtype=np.float32)
    dark = day * (.26 + .65 * smooth(.02, .94, value)**.62)[..., None]
    photos = {}
    key = h.relief_key(spec)
    for name, light in (("Day.png", day), ("Dark.png", dark)):
        srgb = np.where(light < .0031308, light * 12.92, 1.055 * light**(1/2.4) - .055)
        image = Image.fromarray(np.round(srgb * 255).astype(np.uint8))
        info = PngInfo()
        info.add_text("Slopapp", f"{key}/{name}")
        data = io.BytesIO()
        image.save(data, format="PNG", pnginfo=info)
        photos[name] = data.getvalue()
    return photos


def make(app, args):
    spec = h.load(app)
    errors, _ = h.check(spec)
    if errors:
        raise ValueError(errors)
    if spec.relief is None:
        raise ValueError(f"{app} needs a relief recipe in Icon.py")
    size = 768 if args.draft else 2048
    with tempfile.TemporaryDirectory() as temp:
        source = Path(temp) / "model.npz"
        print(f"Sculpting {app}", flush=True)
        model = Relief(spec, size)
        assemble(model)
        model.save(source)
        del model
        path = OUT / f"{app}{'-draft' if args.draft else ''}.png"
        subprocess.run([args.blender, "-b", "--factory-startup", "--python-exit-code", "1",
                        "--python", str(HERE / "studio.py"), "--", str(source), str(path),
                        str(size), "8" if args.draft else "16"], check=True)
        if not args.draft:
            h.write_icon(spec, h.icon_doc(app), photographs(spec, path))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--blender", default=os.getenv("BLENDER", "blender"))
    parser.add_argument("--draft", action="store_true")
    parser.add_argument("apps", nargs="*")
    options = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    for name in options.apps or h.all_apps():
        make(name, options)
