"""parts.py - the FMZ concept's solids, each already in world coordinates (see params.py).

    python cad/parts.py   -> prints a sanity line per part
"""
from build123d import (Align, Axis, Box, Compound, Cylinder, Pos, Rot, Text, chamfer, extrude,
                       fillet)

from params import *

C, LO = Align.CENTER, Align.MIN
BASE = (C, C, LO)


def slab(w, d, h, r):
    """A box on z = 0 with its vertical edges rounded."""
    b = Box(w, d, h, align=BASE)
    return fillet(b.edges().filter_by(Axis.Z), r)


def _rear_cut(kind, x):
    """The opening a rear connector needs in the tray's back wall."""
    y = D / 2 - WALL / 2
    if kind == "jack":
        return Pos(x, y, PCB_TOP + 2.5) * Rot(90, 0, 0) * Cylinder(3.3, WALL + 2)
    w, h = {"usbc": (9.6, 3.8), "usba": (13.8, 6.4), "switch": (9.0, 4.4)}[kind]
    return Pos(x, y, PCB_TOP - 0.2) * Box(w, WALL + 2, h, align=BASE)


def tray():
    outer = slab(W, D, H_TRAY, R)
    inner = Pos(0, 0, FLOOR) * slab(W - 2 * WALL, D - 2 * WALL, H_TRAY, R - WALL)
    # the board sits on the bosses; the panel screws pass through its 3.2 mm holes into them
    bosses = [Pos(x, y, FLOOR - 1) * Cylinder(3.6, PCB_Z - FLOOR + 1, align=BASE)
              for x, y in SCREW_XY]
    t = (outer - inner).fuse(*bosses)
    cuts = [_rear_cut(k, x) for k, x in REAR]
    cuts += [Pos(x, y, FLOOR) * Cylinder(1.3, H_TRAY, align=BASE) for x, y in SCREW_XY]
    return t.cut(*cuts)


def top_panel():
    p = Pos(0, 0, H_TRAY) * slab(W, D, T_PANEL, R)
    z, h = H_TRAY - 1, T_PANEL + 2
    cuts = [Pos(0, KEY_Y0 - 0.5, z) * Box(KEYS_W + 1.0, KEY_LEN + 1.0, h, align=(C, LO, LO)),
            Pos(SCREEN_X, SCREEN_Y, z) * Box(GLASS_W + 0.4, GLASS_H + 0.4, h, align=BASE),
            Pos(*HDR_XY, z) * Box(HDR_W + 0.8, HDR_D + 0.8, h, align=BASE),
            Pos(*MASTER_XY, z) * Cylinder(4.0, h, align=BASE)]
    cuts += [Pos(x, y, z) * Cylinder(3.6, h, align=BASE) for x, y in ENC_XY]
    cuts += [Pos(x, y, z) * Cylinder(BTN_R + 0.3, h, align=BASE) for x, y in BTN_XY]
    cuts += [Pos(x, y, z) * Cylinder(1.7, h, align=BASE) for x, y in SCREW_XY]
    return p.cut(*cuts)


def pcb():
    b = Pos(0, 0, PCB_Z) * slab(W - 2 * (WALL + PCB_GAP), D - 2 * (WALL + PCB_GAP), PCB_T,
                                R - WALL - PCB_GAP)
    return b.cut(*[Pos(x, y, PCB_Z - 1) * Cylinder(1.6, PCB_T + 2, align=BASE)
                   for x, y in SCREW_XY])


def _key_layout():
    """(is_black, x) for each of the 27 keys, left to right."""
    out, whites = [], 0
    x0 = -KEYS_W / 2
    for i in range(N_KEYS):
        if (FIRST_PC + i) % 12 in (0, 2, 4, 5, 7, 9, 11):
            out.append((False, x0 + (whites + 0.5) * KEY_PITCH))
            whites += 1
        else:
            out.append((True, x0 + whites * KEY_PITCH))
    return out


def _cap(w, length, top, y0):
    k = Box(w, length, top - KEY_Z0, align=(C, LO, LO))
    k = fillet(k.edges().group_by(Axis.Z)[-1], 0.8)
    return Pos(0, y0, KEY_Z0) * k


def keys():
    """-> (white keys, black keys), each one compound."""
    white = _cap(KEY_W, KEY_LEN, WHITE_TOP, KEY_Y0)
    black = _cap(BLACK_W, BLACK_LEN, BLACK_TOP, KEY_Y0 + KEY_LEN - BLACK_LEN)
    lay = _key_layout()
    return (Compound([Pos(x, 0, 0) * white for b, x in lay if not b]),
            Compound([Pos(x, 0, 0) * black for b, x in lay if b]))


def _knob(scale=1.0):
    r, h = KNOB_R * scale, KNOB_H * scale
    body = Pos(0, 0, 1.5) * Cylinder(r, h - 1.5, align=BASE)
    body = chamfer(body.edges().group_by(Axis.Z)[-1], 0.9 * scale)
    skirt = Cylinder(r + 1.2 * scale, 2.2, align=BASE)
    k = body + skirt
    mark = Pos(0, r * 0.55, h - 0.25) * Box(1.3 * scale, r * 0.75, 0.6, align=BASE)
    return k, mark


def knobs():
    """-> (knob bodies, pointer marks)."""
    bodies, marks = [], []
    for i, ((x, y), s) in enumerate([(xy, 1.0) for xy in ENC_XY] + [(MASTER_XY, MASTER_SCALE)]):
        k, m = _knob(s)
        turn = Pos(x, y, Z_TOP + 0.3) * Rot(0, 0, (-40, 25, -10, 60, -75, 15, 40, -30)[i])
        bodies.append(turn * k)
        marks.append(turn * m)
    return Compound(bodies), Compound(marks)


def buttons():
    """-> (plain buttons, accent buttons)."""
    cap = Cylinder(BTN_R, T_PANEL + BTN_PROUD, align=BASE)
    cap = fillet(cap.edges().group_by(Axis.Z)[-1], 1.0)
    placed = [Pos(x, y, H_TRAY) * cap for x, y in BTN_XY]
    return (Compound([c for i, c in enumerate(placed) if i not in BTN_ACCENT]),
            Compound([c for i, c in enumerate(placed) if i in BTN_ACCENT]))


def screen_glass():
    return Pos(SCREEN_X, SCREEN_Y, Z_TOP - GLASS_T - 0.3) * Box(GLASS_W, GLASS_H, GLASS_T,
                                                               align=BASE)


def header():
    return Pos(*HDR_XY, PCB_TOP) * Box(HDR_W, HDR_D, HDR_H, align=BASE)


def screws():
    head = Cylinder(2.7, 1.3, align=BASE) - Pos(0, 0, 0.5) * Cylinder(1.3, 1.0, 6, align=BASE)
    return Compound([Pos(x, y, Z_TOP) * head for x, y in SCREW_XY])


def logo():
    """FMZ, raised 0.15 mm on the panel between the header and the screen (silkscreen, really)."""
    return Pos(-50, HDR_XY[1], Z_TOP - 0.05) * extrude(Text("FMZ", 6.5), 0.2)


def feet():
    f = Cylinder(5.0, 1.6, align=BASE)
    return Compound([Pos(sx * (W / 2 - 22), sy * (D / 2 - 18), -1.4) * f
                     for sx in (-1, 1) for sy in (-1, 1)])


def connectors():
    """-> (metal shells, black bodies) of the rear connectors, standing on the board."""
    metal, black = [], []
    y_face = D / 2
    for kind, x in REAR:
        if kind == "jack":
            black.append(Pos(x, y_face - WALL - 6.2, PCB_TOP) * Box(6.4, 12.0, 5.0, align=BASE))
            metal.append(Pos(x, y_face + 0.6, PCB_TOP + 2.5) * Rot(90, 0, 0) *
                         (Cylinder(3.0, 3.0) - Cylinder(1.8, 4.0)))
        elif kind == "switch":
            metal.append(Pos(x, y_face - WALL - 3.4, PCB_TOP) * Box(8.6, 6.4, 3.8, align=BASE))
            black.append(Pos(x - 1.5, y_face + 0.4, PCB_TOP + 0.9) * Box(3.0, 3.0, 2.0, align=BASE))
        else:
            w, h, d = {"usbc": (8.9, 3.2, 7.4), "usba": (13.2, 5.8, 14.0)}[kind]
            shell = Pos(x, y_face + 0.4 - d / 2, PCB_TOP) * Box(w, d, h, align=BASE)
            bore = Pos(x, y_face + 0.4 - d / 2 + 1.0, PCB_TOP + 0.5) * Box(w - 1.0, d, h - 1.0,
                                                                         align=BASE)
            metal.append(shell - bore)
            black.append(Pos(x, y_face - d / 2, PCB_TOP + h / 2 - 0.35) *
                         Box(w - 2.6, d - 2.0, 0.7, align=BASE))
    return Compound(metal), Compound(black)


def chips():
    """The parts worth seeing through the tray: the SoC, its flash and RAM, the codec's caps."""
    spec = [(-20, -6, 8, 8, 0.9), (-6, -8, 5, 6, 0.8), (-34, -8, 8, 6, 1.0),
            (20, -4, 4, 4, 0.8), (60, 0, 3, 3, 1.0), (-70, 2, 3, 3, 1.0)]
    return Compound([Pos(x, y, PCB_TOP) * Box(w, d, h, align=BASE) for x, y, w, d, h in spec])


if __name__ == "__main__":
    import tempfile
    import trimesh
    from build123d import export_stl
    wk, bk = keys()
    for name, s in [("tray", tray()), ("top_panel", top_panel()), ("pcb", pcb()),
                    ("white_keys", wk), ("black_keys", bk)]:
        f = tempfile.mktemp(suffix=".stl")
        export_stl(s, f)
        m = trimesh.load(f)
        print(f"{name:10s}", (m.bounds[1] - m.bounds[0]).round(1),
              "bodies:", len(m.split(only_watertight=False)), "watertight:", m.is_watertight)
