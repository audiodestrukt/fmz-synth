/**
 * JieLi AC7916A, QFN76 9 x 9 mm, 0.4 mm pitch, 5.5 mm exposed pad (VSS).
 * Pin names and package from the datasheet (docs/datasheets/AC7916A.pdf, V1.0 2021.09.03):
 * b 0.20, e 0.40, L 0.40, D2/E2 5.50, 19 pins a side, counter-clockwise from pin 1 (top of the left side).
 * Not stocked by JLCPCB: a consigned / hand-placed part.
 */
import React from "react"

export const AC7916A_PINS = [
  "WFRF", "WFVDD14_2", "XOSCI", "XOSCO", "IOVDD_5", "PC10", "PC9", "PC8", "PC7", "PC6",
  "PC5", "PC4", "PC3", "PC2", "PC1", "PC0", "PB7", "PB6", "PB5",                       // 1..19  left, top to bottom
  "PB4", "PB3", "PB2", "PB8", "DVDD", "PD5", "PD4", "PD3", "PD6", "PD2",
  "PD1", "PD0", "PB1", "PB0", "HUSBDM", "HUSBDP", "PR1", "PR0", "RTCVDD33",            // 20..38 bottom, left to right
  "DCVDD14", "VBAT", "SW", "PGND", "FUSBDM", "FUSBDP", "IOVDD_45", "PA10", "PA9", "PA8",
  "PA7", "PA6", "PA5", "PA4", "PA3", "PA2", "PA1", "PA0", "NC57",                      // 39..57 right, bottom to top
  "DACL", "NC59", "DACR", "DACVDD", "VCM", "HPVSS", "AHVDD", "PH9", "PH8", "PH7",
  "PH6", "PH5", "PH4", "PH3", "PH2", "PH1", "PH0", "WFVDD14_75", "WFVDD33A",           // 58..76 top, right to left
  "VSS",                                                                               // 77     exposed pad
] as const

const PITCH = 0.4, HALF = 4.5, PAD_L = 0.8, PAD_W = 0.2
const ROW = HALF - 0.4 + PAD_L / 2      // pad centre: 0.4 under the body, 0.4 of toe outside

/** Centre of pad n (1..76) relative to the part, unrotated. */
export const ac7916aPad = (n: number) => {
  const side = Math.floor((n - 1) / 19), i = (n - 1) % 19, o = (i - 9) * PITCH
  return [{ x: -ROW, y: -o }, { x: o, y: -ROW }, { x: ROW, y: o }, { x: -o, y: ROW }][side]
}
export const ac7916aPadOf = (name: string) => ac7916aPad(AC7916A_PINS.indexOf(name as any) + 1)

const pinLabels = Object.fromEntries(AC7916A_PINS.map((n, i) => [`pin${i + 1}`, [n]]))

export const AC7916A = (props: any) => (
  <chip
    pinLabels={pinLabels}
    manufacturerPartNumber="AC7916A"
    schWidth={5.2}
    schPinArrangement={{
      leftSide: { direction: "top-to-bottom", pins: Array.from({ length: 19 }, (_, i) => i + 1) },
      bottomSide: { direction: "left-to-right", pins: Array.from({ length: 19 }, (_, i) => i + 20) },
      rightSide: { direction: "bottom-to-top", pins: Array.from({ length: 19 }, (_, i) => i + 39) },
      topSide: { direction: "right-to-left", pins: [...Array.from({ length: 19 }, (_, i) => i + 58), 77] },
    }}
    footprint={
      <footprint>
        {Array.from({ length: 76 }, (_, k) => {
          const n = k + 1, p = ac7916aPad(n), vertical = Math.floor(k / 19) % 2 === 1
          return (
            <smtpad key={n} portHints={[`pin${n}`]} pcbX={`${p.x}mm`} pcbY={`${p.y}mm`} shape="rect"
              width={`${vertical ? PAD_W : PAD_L}mm`} height={`${vertical ? PAD_L : PAD_W}mm`} />
          )
        })}
        <smtpad portHints={["pin77"]} pcbX="0mm" pcbY="0mm" width="5.4mm" height="5.4mm" shape="rect" />
        {/* nine ground vias through the exposed pad: its only low-impedance path to the bottom pour */}
        {[-1.6, 0, 1.6].flatMap((x) => [-1.6, 0, 1.6].map((y) => (
          <platedhole key={`${x},${y}`} portHints={["pin77"]} pcbX={`${x}mm`} pcbY={`${y}mm`} shape="circle"
            holeDiameter="0.3mm" outerDiameter="0.6mm" />)))}
        <silkscreenpath route={[{ x: -4.7, y: 4.0 }, { x: -4.7, y: 4.7 }, { x: -4.0, y: 4.7 }]} />
        <silkscreenpath route={[{ x: 4.7, y: 4.0 }, { x: 4.7, y: 4.7 }, { x: 4.0, y: 4.7 }]} />
        <silkscreenpath route={[{ x: 4.7, y: -4.0 }, { x: 4.7, y: -4.7 }, { x: 4.0, y: -4.7 }]} />
        <silkscreenpath route={[{ x: -4.7, y: -4.0 }, { x: -4.7, y: -4.7 }, { x: -4.0, y: -4.7 }]} />
        <silkscreenpath route={[{ x: -5.3, y: 4.0 }, { x: -5.3, y: 3.6 }]} />
      </footprint>
    }
    {...props}
  />
)
