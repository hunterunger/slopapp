"""Shared mesh construction and surface finishes for the icon studio."""

from math import cos, pi, radians, sin

try:
    import bpy
except ModuleNotFoundError:
    bpy = None  # The style check reads MODELS outside Blender.


def colour(code):
    code = code.lstrip("#")
    srgb = [int(code[i : i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(v / 12.92 if v < 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in srgb) + (1.0,)


def finish(name, code, rough=0.32, metal=0, *, coat=0, grain=0, stretch=(1, 1, 1), glass=0):
    """Surface colour, reflectance and optional directional grain, in model coordinates."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    tree = mat.node_tree
    bsdf = tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = colour(code)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    bsdf.inputs["Coat Weight"].default_value = coat
    bsdf.inputs["Coat Roughness"].default_value = 0.19
    if glass:
        bsdf.inputs["Transmission Weight"].default_value = glass
        bsdf.inputs["IOR"].default_value = 1.44
    if grain:
        xyz = tree.nodes.new("ShaderNodeTexCoord")
        mapping = tree.nodes.new("ShaderNodeMapping")
        mapping.inputs["Scale"].default_value = stretch
        tree.links.new(xyz.outputs["Object"], mapping.inputs["Vector"])
        noise = tree.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 0.37
        noise.inputs["Detail"].default_value = 3.0
        tree.links.new(mapping.outputs[0], noise.inputs["Vector"])
        dye = tree.nodes.new("ShaderNodeValToRGB")
        for stop, factor, pos in zip(dye.color_ramp.elements, (1 - grain, 1 + grain), (0.26, 0.74)):
            stop.position = pos
            stop.color = tuple(c * factor for c in colour(code)[:3]) + (1.0,)
        tree.links.new(noise.outputs["Fac"], dye.inputs[0])
        tree.links.new(dye.outputs[0], bsdf.inputs["Base Color"])
        bump = tree.nodes.new("ShaderNodeBump")
        bump.inputs["Distance"].default_value = 0.0008
        bump.inputs["Strength"].default_value = grain
        tree.links.new(noise.outputs["Fac"], bump.inputs["Height"])
        tree.links.new(bump.outputs[0], bsdf.inputs["Normal"])
    return mat


def brass():
    return finish("Satin brass", "F6BF64", 0.26, 0.78, grain=0.09, stretch=(0.12, 2, 0.12))


def steel():
    return finish("Nickel steel", "DCE3E4", 0.23, 0.84, grain=0.09, stretch=(0.08, 2, 0.08))


class Model:
    def __init__(self, name, x, y, angle, accent):
        self.origin = bpy.data.objects.new(name, None)
        bpy.context.collection.objects.link(self.origin)
        self.origin.location = ((x - 512) / 512, (512 - y) / 512, 0)
        self.origin.rotation_euler.z = -radians(angle)
        self.origin.scale = (1 / 512, 1 / 512, 1 / 512)
        self.accent = accent

    def add(self, name, data, material):
        obj = bpy.data.objects.new(name, data)
        bpy.context.collection.objects.link(obj)
        obj.parent = self.origin
        data.materials.append(material)
        return obj

    def solid(self, name, verts, faces, material, bevel=0, smooth=False):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(verts, [], faces)
        mesh.update()
        obj = self.add(name, mesh, material)
        if smooth:
            for face in mesh.polygons:
                face.use_smooth = True
        if bevel:
            chamfer = obj.modifiers.new("Rounded edges", "BEVEL")
            chamfer.width, chamfer.segments = bevel, 5
            chamfer.limit_method, chamfer.angle_limit = "ANGLE", 0.45
            chamfer.harden_normals = True
            obj.modifiers.new("Face normals", "WEIGHTED_NORMAL")
        return obj

    def plate(self, name, outline, bottom, top, material, bevel=0, cutout=None):
        """Extrude an outline in the plane of the tile and optionally punch a through hole."""
        points = list(outline)
        if sum(a * d - b * c for (a, b), (c, d) in zip(points, points[1:] + points[:1])) < 0:
            points.reverse()
        n = len(points)
        verts = [(x, y, z) for z in (bottom, top) for x, y in points]
        faces = [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
        faces.extend([tuple(reversed(range(n))), tuple(range(n, 2 * n))])
        obj = self.solid(name, verts, faces, material, bevel)
        if cutout:
            self.cut(obj, cutout, bottom - 20, top + 20, material)
        return obj

    def cut(self, obj, outline, bottom, top, material):
        cutter = self.plate("Punch", outline, bottom, top, material)
        cutter.hide_render = True
        cutter.display_type = "WIRE"
        mod = obj.modifiers.new("Pierce", "BOOLEAN")
        mod.object = cutter
        mod.operation = "DIFFERENCE"
        # Pierce after solidifying, before polishing the edges.
        obj.modifiers.move(len(obj.modifiers) - 1, int(obj.modifiers[0].type == "SOLIDIFY"))

    def wire(self, name, path, radius, material):
        curve = bpy.data.curves.new(name, "CURVE")
        curve.dimensions = "3D"
        curve.bevel_depth, curve.bevel_resolution = radius, 3
        curve.use_fill_caps = True
        spline = curve.splines.new("POLY")
        spline.points.add(len(path) - 1)
        for point, xyz in zip(spline.points, path):
            point.co = (*xyz, 1.0)
        return self.add(name, curve, material)

    def turn(self, name, profile, material, z, *, shape=None, segments=96, depth=1.0, closed=False, caps=True):
        """Turn a sequence of (axial position, radius) pairs, optionally changing the cross section."""
        verts, faces = [], []
        for along, radius in profile:
            for i in range(segments):
                angle = 2 * pi * i / segments
                y, r = (along, radius) if shape is None else shape(along, radius, angle)
                verts.append((r * sin(angle), y, z + depth * r * cos(angle)))
        for j in range(len(profile) if closed else len(profile) - 1):
            k = (j + 1) % len(profile)
            for i in range(segments):
                a, b = i, (i + 1) % segments
                faces.append((j * segments + a, j * segments + b, k * segments + b, k * segments + a))
        if caps and not closed:
            faces.extend([tuple(reversed(range(segments))), tuple(range(len(verts) - segments, len(verts)))])
        obj = self.solid(name, verts, faces, material, smooth=True)
        if caps and not closed:
            for f in obj.data.polygons[-2:]:
                f.use_smooth = False
        return obj

    def band(self, y, r, width, mat, z, depth=1.0):
        b = min(3.0, width * 0.27)
        return self.turn(
            "Turned band", [(y, r - b), (y + b, r), (y + width - b, r), (y + width, r - b)], mat, z, depth=depth
        )

    def dial(self, name, x, y, profile, material, **kwargs):
        """Turn a surface of revolution facing the camera."""
        obj = self.turn(name, profile, material, 0, **kwargs)
        obj.rotation_euler.x = pi / 2
        obj.location.xy = x, y
        return obj


def circle(x, y, radius, count=64):
    return [(x + radius * cos(2 * pi * i / count), y + radius * sin(2 * pi * i / count)) for i in range(count)]


def arc(x, y, radius, start, end, count=24):
    for i in range(count + 1):
        a = radians(start + (end - start) * i / count)
        yield x + radius * cos(a), y + radius * sin(a)


def rectangle(x0, y0, x1, y1, r=0):
    if not r:
        return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    return [
        *arc(x1 - r, y1 - r, r, 0, 90, 8),
        *arc(x0 + r, y1 - r, r, 90, 180, 8),
        *arc(x0 + r, y0 + r, r, 180, 270, 8),
        *arc(x1 - r, y0 + r, r, 270, 360, 8),
    ]
