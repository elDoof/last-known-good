"""Blender scene for the application icon: a beige CRT asking [Y/N] on an orange sweep.

    Blender -b -P tools/icons/app_icon_scene.py -- <screen.png> <out.png> [samples]
Run app_icon_pack.py instead; it draws the screen, calls this file and packs the results.
"""
import sys
from math import radians

import bpy

PUTTY, PUTTY_DARK, YELLOWED = "D8CDB4", "A69B82", "C9A961"
GRAPHITE, INK, ORANGE, PAPER = "2F3033", "1B1A17", "E8632B", "F2EAD6"
AGED = "D9BE86"  # halfway to Yellowed; the orange sweep already warms the case


def linear(hex_color):
    channels = [int(hex_color[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return (*[c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels], 1)


def material(name, color, roughness=0.45, emission=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    shader = mat.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = linear(color)
    shader.inputs["Roughness"].default_value = roughness
    shader.inputs["Emission Color"].default_value = linear(color)
    shader.inputs["Emission Strength"].default_value = emission
    return mat


def plastic(name, color, aged):
    """Case plastic that has yellowed unevenly and carries a fine moulded grain."""
    mat = material(name, color, 0.42)
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    shader = nodes["Principled BSDF"]
    stain, mix, grain, bump = (nodes.new(k) for k in ("ShaderNodeTexNoise", "ShaderNodeMix", "ShaderNodeTexNoise", "ShaderNodeBump"))
    stain.inputs["Scale"].default_value = 0.9
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value, mix.inputs["B"].default_value = linear(color), linear(aged)
    grain.inputs["Scale"].default_value = 90
    bump.inputs["Strength"].default_value = 0.05
    links.new(stain.outputs["Fac"], mix.inputs["Factor"])
    links.new(mix.outputs["Result"], shader.inputs["Base Color"])
    links.new(grain.outputs["Fac"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], shader.inputs["Normal"])
    return mat


def box(name, center, size, mat, bevel=0.1, segments=6, taper=1.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=center)
    obj = bpy.context.object
    obj.name, obj.scale = name, size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    for v in obj.data.vertices:
        if v.co.y > 0:
            v.co.x *= taper
            v.co.z *= taper
    mod = obj.modifiers.new("round", "BEVEL")
    mod.width, mod.segments = bevel, segments
    obj.data.materials.append(mat)
    bpy.ops.object.shade_smooth_by_angle(angle=radians(40))
    return obj


def cut(target, cutter):
    mod = target.modifiers.new("cut", "BOOLEAN")
    mod.object, mod.operation, mod.solver = cutter, "DIFFERENCE", "EXACT"
    cutter.hide_render = True


def glass(picture):
    """Bulged picture tube with the prompt glowing on it."""
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=40, y_subdivisions=40, size=2, location=(0, -1.0, 0.3), rotation=(radians(90), 0, 0))
    obj = bpy.context.object
    for v in obj.data.vertices:
        x, y = v.co.x, v.co.y
        v.co.z = 0.16 * (1 - 0.5 * (x * x + y * y))
        v.co.x, v.co.y = x * 1.5, y * 1.16
    bpy.ops.object.shade_smooth()
    mat = material("tube", "080806", 0.1)
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    shader, image = nodes["Principled BSDF"], nodes.new("ShaderNodeTexImage")
    image.image = bpy.data.images.load(picture)
    links.new(image.outputs["Color"], shader.inputs["Emission Color"])
    shader.inputs["Emission Strength"].default_value = 1.15
    obj.data.materials.append(mat)
    return obj


def monitor(picture):
    case = plastic("case", "CDC6B2", AGED)
    dark, trim = material("dark", GRAPHITE, 0.5), plastic("trim", PUTTY_DARK, YELLOWED)
    front = box("front", (0, -0.7, 0.1), (3.9, 0.9, 3.5), case, 0.2)
    cut(front, box("mouth", (0, -1.2, 0.3), (3.02, 1.0, 2.34), trim, 0.2))
    slope = box("slope", (0, -0.93, 0.3), (3.3, 0.4, 2.62), dark, 0.2)
    cut(slope, box("mouth2", (0, -1.2, 0.3), (2.86, 1.2, 2.18), dark, 0.2))
    parts = [front, slope, glass(picture), box("back", (0, 0.75, 0.15), (3.5, 2.3, 3.1), case, 0.22, taper=0.72),
             box("neck", (0, 0.1, -1.82), (1.8, 1.4, 0.4), trim, 0.08), box("foot", (0, -0.05, -2.08), (3.0, 2.2, 0.26), case, 0.12)]
    parts += [box("button", (1.45, -1.17, -1.32), (0.42, 0.12, 0.26), trim, 0.05),
              box("lamp", (0.98, -1.16, -1.32), (0.2, 0.08, 0.12), material("lamp", ORANGE, 0.3, 5), 0.03),
              box("badge", (-1.35, -1.15, -1.32), (0.66, 0.05, 0.3), material("tag", PAPER, 0.8), 0.02)]
    parts += [box(f"slot{i}", (-0.62 + i * 0.2, -1.15, -1.32), (0.09, 0.05, 0.3), dark, 0.02, 2) for i in range(6)]
    parts += [box(f"rule{i}", (-1.35, -1.18, -1.28 - i * 0.09), (0.44, 0.02, 0.035), dark, 0.005, 1) for i in range(2)]
    bpy.ops.object.empty_add(location=(0, 0, 0))
    pivot = bpy.context.object
    for obj in bpy.context.scene.objects:
        if obj.type == "MESH":
            obj.parent = pivot
    pivot.rotation_euler = (0, 0, radians(-17))
    return parts


def lamp(name, location, target, size, power, color):
    data = bpy.data.lights.new(name, "AREA")
    data.size, data.energy, data.color = size, power, color
    obj = bpy.data.objects.new(name, data)
    obj.location = location
    obj.rotation_euler = (target - obj.location).to_track_quat("-Z", "Y").to_euler()
    bpy.context.collection.objects.link(obj)


def stage():
    from mathutils import Vector
    sweep = material("sweep", ORANGE, 0.7)
    bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, -2.21))
    bpy.context.object.data.materials.append(sweep)
    bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 9, 0), rotation=(radians(90), 0, 0))
    bpy.context.object.data.materials.append(sweep)
    aim = Vector((0, 0, 0))
    lamp("key", Vector((-5, -6, 6.5)), aim, 2.2, 1050, (1, 0.93, 0.82))
    lamp("fill", Vector((6, -7, 1.5)), aim, 6, 230, (0.72, 0.88, 1))
    lamp("rim", Vector((5, 5, 5)), aim, 2, 700, (0.75, 0.88, 1))
    world = bpy.data.worlds.new("world")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (0.75, 0.8, 0.85, 1)
    world.node_tree.nodes["Background"].inputs[1].default_value = 0.35
    bpy.context.scene.world = world
    cam = bpy.data.cameras.new("cam")
    cam.lens = 92
    obj = bpy.data.objects.new("cam", cam)
    obj.location = (0.25, -13.2, 1.9)
    obj.rotation_euler = (Vector((-0.09, 0, -0.2)) - obj.location).to_track_quat("-Z", "Y").to_euler()
    bpy.context.collection.objects.link(obj)
    bpy.context.scene.camera = obj


def main():
    picture, out, *rest = sys.argv[sys.argv.index("--") + 1:]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    monitor(picture)
    stage()
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = int(rest[0]) if rest else 160
    scene.cycles.use_denoising = True
    scene.render.resolution_x = scene.render.resolution_y = 1024
    scene.view_settings.view_transform = "Standard"
    scene.render.filepath = out
    bpy.ops.render.render(write_still=True)


main()
