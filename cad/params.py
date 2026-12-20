"""params.py - every shared dimension of the FMZ concept model (mm, Z up).

Origin: centre of the body in X/Y, z = 0 at the underside of the tray. +Y is the rear (jacks),
-Y the player. The control set mirrors the FM-1's so its code can be rebuilt for this board:
27 note keys from F3, 14 buttons, 7 encoders and a MASTER pot. New here: a larger screen,
an expansion header through the top panel, audio in and a USB-A host socket.
"""

# body
W, D = 296.0, 128.0          # footprint
R = 9.0                      # corner radius
H_TRAY = 17.0                # tray height (z 0..17)
WALL, FLOOR = 2.2, 2.0       # tray wall and floor
T_PANEL = 2.0                # top panel thickness (z 17..19)
Z_TOP = H_TRAY + T_PANEL     # top surface of the panel

# board
PCB_T = 1.6
PCB_Z = 6.0                  # underside of the board
PCB_TOP = PCB_Z + PCB_T
PCB_GAP = 0.6                # board edge to tray wall

# keybed: 27 keys from F3 (16 white, 11 black)
N_KEYS, FIRST_PC = 27, 5     # first pitch class: F
KEY_PITCH = 17.2             # white key pitch
KEY_W, KEY_LEN = 16.4, 58.0
BLACK_W, BLACK_LEN = 9.0, 36.0
KEY_Y0 = -D / 2 + 5.0        # front edge of the keys
KEY_Z0 = 12.0                # underside of the key caps
WHITE_TOP = Z_TOP + 3.0
BLACK_TOP = WHITE_TOP + 4.5
KEYS_W = 16 * KEY_PITCH

# control strip (everything behind the keys). Positions are the PCB's: keep in step with pcb/lib/layout.ts
SCREEN_X, SCREEN_Y = -5.0, 24.0
GLASS_W, GLASS_H, GLASS_T = 58.0, 44.0, 1.2   # 2.4 in 320 x 240 module's cover glass
ACTIVE_W, ACTIVE_H = 48.96, 36.72             # its active area

KNOB_R, KNOB_H = 6.2, 12.0
ENC_XY = [(63, 33), (89, 33), (115, 33),              # SELECT, ALGORITHM, PRESETS
          (50, 12), (76, 12), (102, 12), (128, 12)]   # KNOB1..4
MASTER_XY = (-132.0, 30.0)
MASTER_SCALE = 1.3

BTN_R, BTN_PROUD = 4.2, 2.2
BTN_XY = [(-138, 14), (-126, 14)] + \
         [(-108 + 12 * i, y) for y in (26, 14) for i in range(6)]   # OCT -/+, then 12
BTN_ACCENT = (2, 3)          # indices drawn in the accent colour

HDR_XY = (-78.0, 36.0)       # expansion header, 2 x 10 at 2.54 mm
HDR_W, HDR_D, HDR_H = 25.4, 5.08, 11.0

SCREW_XY = [(sx * (W / 2 - 7), sy * (D / 2 - 7)) for sx in (-1, 1) for sy in (-1, 1)] + \
           [(36.5, D / 2 - 7), (36.5, 6.0)]

# rear panel: (kind, x). All sit on the board, facing +Y.
REAR = [("switch", -132), ("jack", -114), ("jack", -100),     # power, MIDI in, MIDI out
        ("jack", -80), ("jack", -66),                         # audio in, audio out
        ("usba", 52), ("usbc", 74)]                           # USB host, USB device / power
