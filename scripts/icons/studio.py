"""Blender half of relief.py. Photograph the sculpted tile and any separate tools."""
import json
from pathlib import Path
import sys

import bpy
import numpy as np
from mathutils import Vector


def link(name, data):
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    return obj


def sculpt(fields):
    # Image row zero is north. Wind quads counterclockwise as seen by the camera.
    height = fields["height"]
    n = len(height)
    side = (np.arange(n, dtype=np.float32) + .5) * (2 / n) - 1
    x, y = np.meshgrid(side, -side)
    points = np.stack((x, y, height / 512), axis=-1)
    i = np.arange(n*n, dtype=np.int32).reshape(n, n)[:-1, :-1].ravel()
    faces = np.stack((i, i+n, i+n+1, i+1), axis=1)
    mesh = bpy.data.meshes.new("Carved relief")
    mesh.vertices.add(n*n)
    mesh.vertices.foreach_set("co", points.ravel())
    mesh.loops.add(faces.size)
    mesh.loops.foreach_set("vertex_index", faces.ravel())
    mesh.polygons.add(len(faces))
    mesh.polygons.foreach_set("loop_start", np.arange(0, faces.size, 4, dtype=np.int32))
    mesh.polygons.foreach_set("use_smooth", np.ones(len(faces), dtype=bool))
    mesh.update()
    for key in ("pigment", "finish"):
        values = fields[key].astype(np.float32)
        attr = mesh.attributes.new(key, "FLOAT_VECTOR", "POINT")
        attr.data.foreach_set("vector", values.ravel())
    mesh.materials.append(material())
    link("Herbarium", mesh)


def material():
    mat = bpy.data.materials.new("Dyed leather and inlay")
    mat.use_nodes = True
    tree = mat.node_tree
    tree.nodes.clear()

    def node(kind, **inputs):
        n = tree.nodes.new("ShaderNode" + kind)
        for key, value in inputs.items():
            socket = n.inputs[int(key) if key.isdigit() else key.replace("_", " ")]
            if isinstance(value, bpy.types.NodeSocket):
                tree.links.new(value, socket)
            else:
                socket.default_value = value
        return n

    def math(op, a, b):
        n = node("Math", **{"0": a, "1": b})
        n.operation = op
        return n.outputs[0]

    def field(name):
        n = node("Attribute")
        n.attribute_name = name
        return n.outputs["Vector"]

    rough, metal, grain = node("SeparateXYZ", Vector=field("finish")).outputs
    xyz = node("TexCoord").outputs["Object"]

    def noise(scale, detail):
        return node("TexNoise", Vector=xyz, Scale=scale, Detail=detail).outputs["Fac"]

    # Two scales of irregular cells give the hide its pebble. A much finer tooth
    # catches the key on paper and cast metal. Zero grain leaves polished parts smooth.
    warp = node("TexNoise", Vector=xyz, Scale=12, Detail=3).outputs["Color"]
    warped = node("MixRGB", Fac=.048, Color1=xyz, Color2=warp).outputs[0]

    def pebble(scale):
        vor = node("TexVoronoi", Vector=warped, Scale=scale)
        vor.feature = "SMOOTH_F1"
        vor.inputs["Smoothness"].default_value = .34
        return vor.outputs["Distance"]

    mul = lambda a, b: math("MULTIPLY", a, b)
    add = lambda a, b: math("ADD", a, b)
    cells = add(pebble(46), mul(.45, pebble(103)))
    tooth = noise(235, 3)
    leather = math("MAXIMUM", 0, add(mul(grain, 1.55), -.55))
    texture = math("SUBTRACT", mul(tooth, .55), mul(leather, cells))
    bump = node("Bump", Strength=mul(grain, .52), Distance=.009, Height=texture)
    patina = add(mul(noise(3.2, 5), .6), mul(texture, .35))
    tint = add(1, mul(grain, add(patina, -.38)))
    dye = node("VectorMath", **{"0": field("pigment")})
    dye.operation = "SCALE"
    tree.links.new(tint, dye.inputs["Scale"])
    bsdf = node("BsdfPrincipled", Base_Color=dye.outputs[0], Roughness=rough, Metallic=metal,
                Specular_IOR_Level=.32, Normal=bump.outputs[0])
    node("OutputMaterial", Surface=bsdf.outputs[0])
    return mat


def softbox(position, size, watts, tint):
    data = bpy.data.lights.new("Softbox", "AREA")
    data.shape = "RECTANGLE"
    data.size, data.size_y = size
    data.energy, data.color = watts, tint
    light = link("Softbox", data)
    light.location = position
    light.rotation_euler = (-Vector(position)).to_track_quat("-Z", "Y").to_euler()
    return data


def render(source, output, size, samples):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    if sys.platform == "darwin":
        prefs = bpy.context.preferences.addons["cycles"].preferences
        prefs.compute_device_type = "METAL"
        prefs.get_devices()
        if any(d.type == "METAL" for d in prefs.devices):
            for device in prefs.devices:
                device.use = device.type == "METAL"
            scene.cycles.device = "GPU"
    scene.cycles.samples = samples
    scene.cycles.max_bounces = 3
    scene.cycles.use_denoising = True
    scene.cycles.adaptive_threshold = .018
    scene.render.resolution_x = scene.render.resolution_y = size
    scene.render.image_settings.color_depth = "16"
    scene.render.image_settings.color_mode = "RGB"
    scene.view_settings.view_transform = "Khronos PBR Neutral"
    scene.view_settings.exposure = .2
    scene.world = bpy.data.worlds.new("Studio")
    scene.world.use_nodes = True
    sky = scene.world.node_tree.nodes.get("Background")
    sky.inputs["Color"].default_value = (.84, .91, 1, 1)
    sky.inputs["Strength"].default_value = .43
    key = softbox((-1.35, 2.4, 2.6), (1.8, 1.1), 78, (1, .96, .90))
    softbox((-2.5, 1, .85), (.42, 1.35), 17, (1, .91, .80))
    rim = softbox((2.6, -.45, 1.25), (.5, 2.0), 15, (.84, .93, 1))
    lens = bpy.data.cameras.new("Overhead")
    lens.type, lens.ortho_scale = "ORTHO", 2 - 2 / size
    scene.camera = link("Overhead", lens)
    scene.camera.location.z = 5
    with np.load(source) as fields:
        sculpt(fields)
        tools = json.loads(str(fields["tools"]))
        if tools:
            sys.path.insert(0, str(Path(__file__).resolve().parent))
            import instruments
            for tool in tools:
                if tool["model"] == "camera":
                    key.shape, key.size = "DISK", 1.25
                    rim.shape, rim.size = "DISK", .64
                    scene.cycles.samples = samples * 3
                if tool["model"] == "hourglass":
                    scene.cycles.samples = samples * 3
                    key.size, key.size_y = .65, 2.8
                if tool["model"] in ("pipette", "camera", "hourglass"):
                    scene.cycles.max_bounces = 10
                    scene.cycles.transmission_bounces = 8
                instruments.build(**tool, accent=str(fields["accent"]))
    scene.render.filepath = output
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    src, dst, pixels, rays = sys.argv[sys.argv.index("--") + 1:]
    render(src, dst, int(pixels), int(rays))
