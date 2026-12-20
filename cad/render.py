"""render.py - headless Blender (Cycles) hero shots of build/fmz.glb.

    LC_ALL=C LANG=C blender -b -P cad/render.py -- build/fmz.glb renders/hero.png \
        [--az 30] [--el 38] [--dist 4.6] [--res 1920x1080] [--samples 192] [--lens 70]
        [--look x,y,z offset of the aim point, in model radii]

A seamless studio floor, three area lights, AgX. Materials named clear_* become tinted glass and
emit_* glow (the screen). After the skill's blender_render.py, with a camera you can place.
"""
import math
import sys

import bpy
from mathutils import Vector


def args():
    a = sys.argv[sys.argv.index("--") + 1:]
    o = {"inp": a[0], "out": a[1], "az": 30.0, "el": 38.0, "dist": 4.6, "res": "1920x1080",
         "samples": 192, "lens": 70.0, "look": "0,0,0"}
    for k, v in zip(a[2::2], a[3::2]):
        key = k.lstrip("-")
        o[key] = type(o[key])(v)
    return o


def aim(obj, target):
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()


def area(name, loc, energy, size, target, color=(1, 1, 1)):
    d = bpy.data.lights.new(name, "AREA")
    d.energy, d.size, d.color = energy, size, color
    ob = bpy.data.objects.new(name, d)
    ob.location = loc
    bpy.context.collection.objects.link(ob)
    aim(ob, target)


def fix_materials():
    for m in bpy.data.materials:
        if not m.use_nodes:
            continue
        bsdf = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if not bsdf:
            continue
        if m.name.startswith("clear_"):
            for link in list(bsdf.inputs["Alpha"].links):
                m.node_tree.links.remove(link)
            bsdf.inputs["Alpha"].default_value = 1.0
            bsdf.inputs["Transmission Weight"].default_value = 1.0
            bsdf.inputs["Roughness"].default_value = 0.12
            bsdf.inputs["IOR"].default_value = 1.49
        if m.name.startswith("emit_"):
            bsdf.inputs["Emission Strength"].default_value = 3.0


def main():
    o = args()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    bpy.ops.import_scene.gltf(filepath=o["inp"])
    fix_materials()

    model = [ob for ob in sc.objects if ob.type == "MESH"]
    pts = [ob.matrix_world @ Vector(c) for ob in model for c in ob.bound_box]
    lo = Vector(min(p[i] for p in pts) for i in range(3))
    hi = Vector(max(p[i] for p in pts) for i in range(3))
    center, radius = (lo + hi) / 2, (hi - lo).length / 2

    # the floor: a warm grey sweep the model stands on
    bpy.ops.mesh.primitive_plane_add(size=radius * 600, location=(center.x, center.y, lo.z))
    floor = bpy.context.active_object
    fm = bpy.data.materials.new("floor")
    fm.use_nodes = True
    fb = fm.node_tree.nodes["Principled BSDF"]
    fb.inputs["Base Color"].default_value = (0.50, 0.49, 0.47, 1)
    fb.inputs["Roughness"].default_value = 0.42
    floor.data.materials.append(fm)

    world = bpy.data.worlds.new("W")
    sc.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (0.75, 0.76, 0.78, 1)
    bg.inputs[1].default_value = 0.45

    e = radius * radius
    area("key", center + Vector((radius * 0.9, -radius * 1.1, radius * 1.9)), e * 26, radius * 2.4, center)
    area("fill", center + Vector((-radius * 1.8, -radius * 0.6, radius * 0.9)), e * 7, radius * 3, center,
         (0.85, 0.92, 1.0))
    area("rim", center + Vector((-radius * 0.3, radius * 1.9, radius * 1.0)), e * 20, radius * 1.6, center,
         (1.0, 0.9, 0.8))

    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam)
    sc.camera = cam
    cam.data.lens = o["lens"]
    cam.data.clip_start, cam.data.clip_end = radius * 0.02, radius * 200
    az, el, dist = math.radians(o["az"]), math.radians(o["el"]), radius * o["dist"]
    look = center + Vector(float(v) * radius for v in o["look"].split(","))
    cam.location = look + Vector((dist * math.cos(el) * math.sin(az),
                                  -dist * math.cos(el) * math.cos(az),
                                  dist * math.sin(el)))
    aim(cam, look)
    cam.data.dof.use_dof = True
    cam.data.dof.focus_distance = dist
    cam.data.dof.aperture_fstop = 32.0

    sc.render.engine = "CYCLES"
    sc.cycles.samples = o["samples"]
    sc.cycles.use_denoising = True
    prefs = bpy.context.preferences.addons["cycles"].preferences
    chosen = None
    for backend in ("OPTIX", "CUDA", "HIP", "ONEAPI", "METAL"):
        try:
            prefs.compute_device_type = backend
            prefs.refresh_devices()
        except Exception:
            continue
        if any(d.type == backend for d in prefs.devices):
            for d in prefs.devices:
                d.use = d.type == backend
            chosen = backend
            break
    sc.cycles.device = "GPU" if chosen else "CPU"
    print("CYCLES device:", chosen or "CPU")

    w, h = (int(v) for v in o["res"].split("x"))
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.resolution_percentage = 100
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    sc.render.filepath = o["out"]
    bpy.ops.render.render(write_still=True)
    print("WROTE", o["out"])


main()
