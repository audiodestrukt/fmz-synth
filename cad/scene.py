"""scene.py - assemble the FMZ concept and export it as a textured GLB (metres, Y up).

    python cad/scene.py   -> build/fmz.glb  (+ one STL per material in build/stl/)

Everything visual lives here: colours, tessellation, the screen's picture, the header's pins.
"""
import math
import os

import numpy as np
import trimesh
from build123d import export_stl
from trimesh.visual.material import PBRMaterial

import parts
from params import *

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "build")

ACCENT = (0.95, 0.36, 0.05, 1.0)


def scene_list():
    """(name, solid, rgba, metallic, roughness). A name starting clear_ renders as tinted glass."""
    white, black = parts.keys()
    knob, mark = parts.knobs()
    btn, btn_acc = parts.buttons()
    metal, plastic = parts.connectors()
    return [
        ("clear_tray", parts.tray(), (1.0, 0.50, 0.12, 0.45), 0.0, 0.12),
        ("top_panel", parts.top_panel(), (0.055, 0.057, 0.062, 1.0), 0.0, 0.5),
        ("pcb", parts.pcb(), (0.03, 0.09, 0.07, 1.0), 0.0, 0.45),
        ("chips", parts.chips(), (0.03, 0.03, 0.035, 1.0), 0.0, 0.35),
        ("white_keys", white, (0.95, 0.94, 0.90, 1.0), 0.0, 0.30),
        ("black_keys", black, (0.035, 0.035, 0.04, 1.0), 0.0, 0.35),
        ("knobs", knob, (0.78, 0.77, 0.74, 1.0), 1.0, 0.38),
        ("knob_marks", mark, ACCENT, 0.0, 0.5),
        ("buttons", btn, (0.62, 0.61, 0.58, 1.0), 0.0, 0.85),
        ("buttons_accent", btn_acc, ACCENT, 0.0, 0.8),
        ("screen_glass", parts.screen_glass(), (0.01, 0.01, 0.012, 1.0), 0.0, 0.05),
        ("header", parts.header(), (0.03, 0.03, 0.035, 1.0), 0.0, 0.5),
        ("screws", parts.screws(), (0.10, 0.10, 0.11, 1.0), 1.0, 0.42),
        ("conn_metal", metal, (0.80, 0.80, 0.82, 1.0), 1.0, 0.28),
        ("conn_plastic", plastic, (0.03, 0.03, 0.035, 1.0), 0.0, 0.5),
        ("logo", parts.logo(), (0.90, 0.88, 0.83, 1.0), 0.0, 0.6),
        ("feet", parts.feet(), (0.05, 0.05, 0.05, 1.0), 0.0, 0.9),
    ]


def _boxes(specs, z, t=0.06):
    """Thin slabs from (x, y, w, h) with (x, y) the centre, their underside at z."""
    out = []
    for x, y, w, h in specs:
        b = trimesh.creation.box((w, h, t))
        b.apply_translation((x, y, z + t / 2))
        out.append(b)
    return trimesh.util.concatenate(out)


def screen_picture():
    """What the screen shows: a status line, an FM wave, four operator levels. -> [(name, mesh, rgb)]"""
    z = Z_TOP - 0.3 + 0.01
    x0, y0 = SCREEN_X - ACTIVE_W / 2, SCREEN_Y - ACTIVE_H / 2
    back = _boxes([(SCREEN_X, SCREEN_Y, ACTIVE_W, ACTIVE_H)], z, 0.02)
    n = 220                                   # a continuous trace: each slab spans to the next sample
    f = lambda i: math.sin(4 * math.pi * i / n + 2.2 * math.sin(12 * math.pi * i / n))
    wave = []
    for i in range(n):
        a, b = f(i), f(i + 1)
        wave.append((x0 + 2 + (ACTIVE_W - 4) * (i + 0.5) / n, y0 + 21 + 5.5 * (a + b) / 2,
                     (ACTIVE_W - 4) / n * 1.6, 0.7 + 5.5 * abs(a - b)))
    status = [(SCREEN_X, y0 + ACTIVE_H - 2.6, ACTIVE_W - 4, 2.4)]
    levels = [(x0 + 7 + 11.6 * i, y0 + 2 + lv / 2, 8.0, lv) for i, lv in enumerate((8.5, 5.0, 7.0, 3.0))]
    return [("emit_screen_back", back, (0.004, 0.007, 0.018)),
            ("emit_screen_wave", _boxes(wave, z + 0.03), (0.25, 0.85, 1.0)),
            ("emit_screen_status", _boxes(status, z + 0.03), (1.0, 0.40, 0.06)),
            ("emit_screen_levels", _boxes(levels, z + 0.03), (0.85, 0.80, 0.70))]


def header_pins():
    hx, hy = HDR_XY
    return _boxes([(hx - 11.43 + 2.54 * i, hy + dy, 1.1, 1.1) for i in range(10) for dy in (-1.27, 1.27)],
                  PCB_TOP + HDR_H, 0.05)


def _add(scene, name, mesh, rgba, metal, rough, emissive=None):
    mesh.visual = trimesh.visual.TextureVisuals(material=PBRMaterial(
        name=name, baseColorFactor=rgba, metallicFactor=metal, roughnessFactor=rough,
        emissiveFactor=emissive, alphaMode="BLEND" if rgba[3] < 1.0 else "OPAQUE", doubleSided=True))
    scene.add_geometry(mesh, geom_name=name)


def build():
    os.makedirs(os.path.join(ROOT, "stl"), exist_ok=True)
    scene = trimesh.Scene()
    for name, solid, rgba, metal, rough in scene_list():
        f = os.path.join(ROOT, "stl", name + ".stl")
        export_stl(solid, f, tolerance=0.02, angular_tolerance=0.05)
        _add(scene, name, trimesh.load(f), rgba, metal, rough)
    for name, mesh, rgb in screen_picture():
        _add(scene, name, mesh, (*rgb, 1.0), 0.0, 0.4, emissive=rgb)
    _add(scene, "header_pins", header_pins(), (0.95, 0.72, 0.25, 1.0), 1.0, 0.3)

    scene.apply_transform(trimesh.transformations.scale_matrix(0.001))                       # mm -> m
    scene.apply_transform(trimesh.transformations.rotation_matrix(-math.pi / 2, [1, 0, 0]))  # Z up -> Y up
    out = os.path.join(ROOT, "fmz.glb")
    scene.export(out)
    return out


if __name__ == "__main__":
    out = build()
    s = trimesh.load(out)
    print("fmz.glb:", len(s.geometry), "meshes, extents (m, Y up)", np.round(s.extents, 4))
    for name in ("clear_tray", "top_panel"):
        print(" ", name, np.round(np.array(s.geometry[name].visual.material.baseColorFactor) / 255, 2))
