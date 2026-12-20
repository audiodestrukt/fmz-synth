/**
 * Where things sit on the board (mm, origin at the board centre, +Y towards the rear jacks).
 * The same frame as cad/params.py: keep the two in step (keys, buttons, knobs, screen, rear jacks, screws
 * are openings in the enclosure, so they are anchors: nothing here moves without the CAD moving too).
 */
export const BODY_W = 296, BODY_D = 128
export const BOARD_W = 290.4, BOARD_H = 122.4, BOARD_R = 6.2
export const EDGE_Y = BOARD_H / 2

// keybed: 27 keys from F3
export const KEY_PITCH = 17.2, N_KEYS = 27, FIRST_PC = 5
export const KEY_Y0 = -BODY_D / 2 + 5
export const WHITE_SW_Y = -45, BLACK_SW_Y = -19

/** [isBlack, x] for each key, left to right (note 0 = F3). */
export const keyLayout = () => {
  const out: [boolean, number][] = []
  let whites = 0
  const x0 = (-16 * KEY_PITCH) / 2
  for (let i = 0; i < N_KEYS; i++) {
    if ([0, 2, 4, 5, 7, 9, 11].includes((FIRST_PC + i) % 12)) out.push([false, x0 + (whites++ + 0.5) * KEY_PITCH])
    else out.push([true, x0 + whites * KEY_PITCH])
  }
  return out
}

// buttons by FM-1 id: 0 OCT-, 1 OCT+, 2..13 the twelve function buttons
export const BTN_XY: [number, number][] = [[-138, 14], [-126, 14],
  ...[26, 14].flatMap((y) => Array.from({ length: 6 }, (_, i) => [-108 + 12 * i, y] as [number, number]))]

// encoders by FM-1 id: 0 SELECT, 1 ALGORITHM, 2..5 KNOB1..4, 6 PRESETS
export const ENC_XY: [number, number][] = [[63, 33], [89, 33], [50, 12], [76, 12], [102, 12], [128, 12], [115, 33]]
export const MASTER_XY: [number, number] = [-132, 30]

export const SCREEN_XY: [number, number] = [-5, 24]
export const LCD_HDR_XY: [number, number] = [-41, 24]
export const EXP_XY: [number, number] = [-78, 36]
export const SCREW_XY: [number, number][] = [[-141, -57], [-141, 57], [141, -57], [141, 57], [36.5, 57], [36.5, 6]]

// rear edge, x of each connector
export const REAR = { power: -132, midiIn: -114, midiOut: -100, audioIn: -80, audioOut: -66, usbA: 52, usbC: 74 }

// FM-1 key matrix (fm1-dock firmware/hal/fm1_input.h): FM1_KEYMAP[row][column] = id, 0..13 buttons, 14..40 notes
export const ROWS = ["PA0", "PA5", "PA6", "PA7", "PA8", "PB7"]
export const KEYMAP: number[][] = [
  [-1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1],
  [5, 11, 4, 10, 3, 9, 2, 8, -1, -1, -1],
  [34, 35, 36, 37, 38, 40, 39, 13, 7, 6, 12],
  [23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33],
  [0, 1, 15, 14, 17, 16, 19, 18, 20, 21, 22],
  [-1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1],
]
// FM1_ENC[i] = [column of A, row of A, column of B, row of B]
export const ENC_MAP: number[][] = [[0, 0, 1, 0], [2, 0, 3, 0], [8, 1, 9, 1], [8, 0, 9, 0], [6, 0, 7, 0], [4, 0, 5, 0], [0, 5, 1, 5]]

/** id -> [row, column] */
export const matrixOf = (id: number): [number, number] => {
  for (let r = 0; r < 6; r++) { const c = KEYMAP[r].indexOf(id); if (c >= 0) return [r, c] }
  throw new Error(`id ${id} not in KEYMAP`)
}

/** Board outline with rounded corners, as a polygon. */
export const outline = () => {
  const pts: { x: number; y: number }[] = [], w = BOARD_W / 2, h = BOARD_H / 2, r = BOARD_R, n = 6
  const corner = (cx: number, cy: number, a0: number) => {
    for (let i = 0; i <= n; i++) {
      const a = ((a0 + (90 * i) / n) * Math.PI) / 180
      pts.push({ x: +(cx + r * Math.cos(a)).toFixed(3), y: +(cy + r * Math.sin(a)).toFixed(3) })
    }
  }
  corner(w - r, h - r, 0); corner(-w + r, h - r, 90); corner(-w + r, -h + r, 180); corner(w - r, -h + r, 270)
  return pts
}
