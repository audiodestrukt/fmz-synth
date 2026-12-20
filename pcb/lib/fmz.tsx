/**
 * FMZ main board: the circuit, one component per sheet. index.circuit.tsx puts them all on one board;
 * sheets/*.circuit.tsx build each alone for its schematic page. Nets are global (no subcircuits), so a
 * signal has one name everywhere.
 *
 * Pin map: lib/pinmap.md. The matrix, the screen's SPI pins, the MASTER pot and MIDI IN are on the FM-1's
 * own pins (fm1-dock firmware/hal), so its drivers carry over.
 */
import React from "react"
import { AC7916A, ac7916aPadOf } from "./AC7916A"
import * as L from "./layout"
import { TS_1187A_B_A_B as Tact } from "../imports/TS_1187A_B_A_B"
import { EC11E09244BS as Encoder } from "../imports/EC11E09244BS"
import { A_74HC595D_118 as HC595 } from "../imports/A_74HC595D_118"
import { W25Q128JVSIQ as Flash } from "../imports/W25Q128JVSIQ"
import { XC32M4_24_000_F12NJDTL as Xtal } from "../imports/XC32M4_24_000_F12NJDTL"
import { PNLS4030_100M_10UH as Inductor } from "../imports/PNLS4030_100M_10UH"
import { U_FL_R_SMT_1_80_ as UFL } from "../imports/U_FL_R_SMT_1_80_"
import { TYPE_C_31_M_12 as UsbC } from "../imports/TYPE_C_31_M_12"
import { AF_90_WJDG as UsbA } from "../imports/AF_90_WJDG"
import { USBLC6_2SC6 as UsbEsd } from "../imports/USBLC6_2SC6"
import { AMS1117_3_3 as Ldo } from "../imports/AMS1117_3_3"
import { AO3401A as PFet } from "../imports/AO3401A"
import { MSK12C02 as Slide } from "../imports/MSK12C02"
import { PJ_320D as Jack } from "../imports/PJ_320D"
import { H11L1S_TA_ as Opto } from "../imports/H11L1S_TA_"
import { RK09K1130AAU as Pot } from "../imports/RK09K1130AAU"

// ---------- small helpers ----------
const at = (x: number, y: number, rot = 0) => ({ pcbX: `${x}mm`, pcbY: `${y}mm`, pcbRotation: `${rot}deg` })
const W = ({ a, b }: { a: string; b: string }) => <trace from={a.includes(".") && !a.startsWith("net.") ? `.${a.replace(".", " > .")}` : a}
  to={b.includes(".") && !b.startsWith("net.") ? `.${b.replace(".", " > .")}` : b} />
const R = ({ n, v, x, y, rot = 0, a, b }: any) => (<>
  <resistor name={n} resistance={v} footprint="0402" {...at(x, y, rot)} /><W a={`${n}.pin1`} b={a} /><W a={`${n}.pin2`} b={b} /></>)
const C = ({ n, v, x, y, rot = 0, a, b = "net.GND", fp = "0402" }: any) => (<>
  <capacitor name={n} capacitance={v} footprint={fp} {...at(x, y, rot)} /><W a={`${n}.pin1`} b={a} /><W a={`${n}.pin2`} b={b} /></>)

/** 1N4148WS, SOD-323. pin1 = anode, pin2 = cathode; the cathode pad is the one at -x (the footprint's bar side). */
const D = ({ n, x, y, rot = 0, a, k }: any) => (<>
  <diode name={n} supplierPartNumbers={{ jlcpcb: ["C2128"] }} manufacturerPartNumber="1N4148WS" {...at(x, y, rot)}
    footprint={<footprint>
      <smtpad portHints={["pin1"]} pcbX="1.172mm" pcbY="0mm" width="1mm" height="0.7mm" shape="rect" />
      <smtpad portHints={["pin2"]} pcbX="-1.172mm" pcbY="0mm" width="1mm" height="0.7mm" shape="rect" />
      <silkscreenpath route={[{ x: -0.45, y: 0.73 }, { x: -0.45, y: -0.73 }]} />
      <silkscreenpath route={[{ x: -0.85, y: 0.73 }, { x: 0.9, y: 0.73 }]} />
      <silkscreenpath route={[{ x: -0.85, y: -0.73 }, { x: 0.9, y: -0.73 }]} />
    </footprint>} />
  <W a={`${n}.pin1`} b={a} /><W a={`${n}.pin2`} b={k} /></>)

// expansion header, row A (odd pins) and row B (even pins)
const EXP_A = ["V3V3", "GND", "PH0", "PC0", "PC2", "PC4", "PA9", "PH3", "PH6", "PB2"]
const EXP_B = ["V5", "GND", "PH1", "PC1", "PC3", "PC5", "PA10", "PH5", "PH9", "PB3"]
const EXP_PINS = [...EXP_A, ...EXP_B].filter((s) => /^P[A-H]\d+$/.test(s))
const U1 = { x: -5, y: 24 }
const rel = (x: number, y: number, rot = 0) => at(U1.x + x, U1.y + y, rot)
/** A point `out` mm outside the SoC pad called `pin`, and the rotation that lays a two-pad part radially. */
const byPin = (pin: string, out: number, along = 0) => {
  const p = ac7916aPadOf(pin), horiz = Math.abs(p.x) > Math.abs(p.y)
  const s = horiz ? Math.sign(p.x) : Math.sign(p.y)
  return horiz ? { x: U1.x + p.x + s * out, y: U1.y + p.y + along, rot: s > 0 ? 180 : 0 }
    : { x: U1.x + p.x + along, y: U1.y + p.y + s * out, rot: s > 0 ? 270 : 90 }
}
/** A decoupling capacitor laid radially off a supply pin: pin1 (towards the chip) on the rail, pin2 to ground. */
const Decap = ({ n, pin, v = "1uF", out = 1.9, along = 0, fp = "0402", net, gnd = "net.GND" }: any) => {
  const p = byPin(pin, out, along)
  return <C n={n} v={v} fp={fp} x={p.x} y={p.y} rot={p.rot} a={net} b={gnd} />
}

// ---------- sheet 1: the SoC, its supplies, clock, flash and antenna ----------
export const Soc = () => (<>
  <AC7916A name="U1" {...at(U1.x, U1.y)} />
  {/* supplies, as JieLi's AC7916A reference design (docs/datasheets/AC7916A-ref-screen-player.pdf) */}
  <W a="U1.VBAT" b="net.VBAT" /><W a="U1.PGND" b="net.GND" /><W a="U1.VSS" b="net.GND" />
  <W a="U1.HPVSS" b="net.GND" />
  <W a="U1.IOVDD_5" b="net.IOVDD" /><W a="U1.IOVDD_45" b="net.IOVDD" />
  <W a="U1.DVDD" b="net.DVDD" /><W a="U1.DCVDD14" b="net.DCVDD14" /><W a="U1.SW" b="net.SW" />
  <W a="U1.WFVDD14_2" b="net.WFVDD14" /><W a="U1.WFVDD14_75" b="net.WFVDD14" />
  <W a="U1.WFVDD33A" b="net.WFVDD33A" /><W a="U1.RTCVDD33" b="net.RTCVDD33" />
  <W a="U1.DACVDD" b="net.DACVDD" /><W a="U1.VCM" b="net.VCM" /><W a="U1.AHVDD" b="net.AHVDD" />

  {/* decoupling: laid radially 2.6 mm off its pin so the neighbours can fan out, staggered where two supply
      pins are adjacent. rel() is relative to U1. */}
  <Decap n="C1" pin="VBAT" net="net.VBAT" out={2.6} />
  <C n="C2" v="10uF" fp="0603" x={U1.x + 14.8} y={U1.y + -4.6} rot={90} a="net.VBAT" />
  <Decap n="C3" pin="DCVDD14" net="net.DCVDD14" out={2.6} along={-1.0} />
  <Inductor name="L1" {...at(U1.x + 10.5, U1.y - 5.5, 270)} /><W a="L1.pin1" b="net.SW" /><W a="L1.pin2" b="net.DCVDD14" />
  <C n="C4" v="10uF" fp="0603" x={U1.x + 9.6} y={U1.y + -9.8} a="net.DCVDD14" />
  <C n="C5" v="10uF" fp="0603" x={U1.x + 12.6} y={U1.y + -9.8} a="net.DCVDD14" />
  <R n="R1" v="0" x={U1.x + -8.4} y={U1.y + 9.8} a="net.DCVDD14" b="net.WFVDD14" />
  <Decap n="C6" pin="WFVDD14_2" net="net.WFVDD14" out={2.0} along={1.2} />
  <Decap n="C7" pin="WFVDD14_75" net="net.WFVDD14" out={2.6} along={0.9} />
  <C n="C8" v="10uF" fp="0603" x={U1.x + -5.6} y={U1.y + 9.8} rot={90} a="net.WFVDD14" />
  <R n="R2" v="0" x={U1.x + -0.2} y={U1.y + 11.4} a="net.V3V3" b="net.WFVDD33A" />
  <Decap n="C9" pin="WFVDD33A" net="net.WFVDD33A" out={2.6} along={-0.9} />
  <C n="C10" v="10uF" fp="0603" x={U1.x + -2.6} y={U1.y + 10.0} rot={90} a="net.WFVDD33A" />
  <Decap n="C11" pin="IOVDD_5" net="net.IOVDD" out={2.2} along={-1.2} />
  <Decap n="C12" pin="IOVDD_45" net="net.IOVDD" out={2.6} />
  <C n="C13" v="10uF" fp="0603" x={U1.x + 10.4} y={U1.y + 6.6} a="net.IOVDD" />
  <Decap n="C14" pin="DVDD" net="net.DVDD" out={2.6} along={-0.9} />
  <R n="R3" v="4.7" x={U1.x + 6.2} y={U1.y + -11.6} a="net.IOVDD" b="net.RTCVDD33" />
  <Decap n="C15" pin="RTCVDD33" net="net.RTCVDD33" out={2.6} along={0.9} />
  <R n="R4" v="1" x={U1.x + 6.2} y={U1.y + 10.6} a="net.IOVDD" b="net.AHVDD" />
  <Decap n="C16" pin="AHVDD" net="net.AHVDD" out={4.9} along={-0.9} />
  <Decap n="C17" pin="DACVDD" net="net.DACVDD" out={2.6} along={0.9} />
  <Decap n="C18" pin="VCM" v="4.7uF" fp="0603" net="net.VCM" out={3.3} along={-0.4} />

  {/* 24 MHz, 12 pF, 10 ppm: the chip trims the load itself, so no load capacitors */}
  <Xtal name="Y1" {...rel(-11.2, 0.5, 90)} />
  <W a="Y1.pin1" b="net.XOSCI" /><W a="Y1.pin3" b="net.XOSCO" /><W a="Y1.GND1" b="net.GND" /><W a="Y1.GND2" b="net.GND" />
  <W a="U1.XOSCI" b="net.XOSCI" /><W a="U1.XOSCO" b="net.XOSCO" />

  {/* boot flash on SFC group A, powered from the chip's flash gate (PD6) as the reference does */}
  <Flash name="U2" {...at(-4, 10.4)} />
  <W a="U2.CS" b="net.SF_CS" /><W a="U1.PD0" b="net.SF_CS" />
  <W a="U2.DO" b="net.SF_D1" /><W a="U1.PD1" b="net.SF_D1" />
  <W a="U2.IO2" b="net.SF_D2" /><W a="U1.PD2" b="net.SF_D2" />
  <W a="U2.IO3" b="net.SF_D3" /><W a="U1.PD3" b="net.SF_D3" />
  <W a="U2.CLK" b="net.SF_CLK" /><W a="U1.PD4" b="net.SF_CLK" />
  <W a="U2.DI" b="net.SF_D0" /><W a="U1.PD5" b="net.SF_D0" />
  <W a="U2.VCC" b="net.SFGAT" /><W a="U1.PD6" b="net.SFGAT" /><W a="U2.GND" b="net.GND" />
  <C n="C19" v="100nF" x={-8.8} y={13.4} rot={90} a="net.SFGAT" />
  <R n="R5" v="10k" x={-10.4} y={10.4} rot={90} a="net.SFGAT" b="net.SF_D2" />
  <R n="R6" v="10k" x={-10.4} y={6.8} rot={90} a="net.SFGAT" b="net.SF_D3" />

  {/* 2.4 GHz out to a u.FL: series 10 pF, two unfitted shunt pads for matching */}
  <W a="U1.WFRF" b="net.RF_A" />
  <C n="C20" v="10pF" x={U1.x + -9.0} y={U1.y + 3.6} rot={180} a="net.RF_A" b="net.RF_B" />
  <C n="C21" v="DNP" x={U1.x + -8.2} y={U1.y + 5.3} rot={90} a="net.RF_A" />
  <C n="C22" v="DNP" x={U1.x + -10.4} y={U1.y + 5.3} rot={90} a="net.RF_B" />
  <UFL name="J1" {...rel(-14.8, 3.6, 90)} /><W a="J1.SIG" b="net.RF_B" /><W a="J1.GND1" b="net.GND" /><W a="J1.GND2" b="net.GND" />

  {/* PB1: held low for 8 s resets the chip (its own pull-up) */}
  <Tact name="SW_RST" {...at(28, 6)} /><W a="SW_RST.A" b="net.PB1" /><W a="SW_RST.D" b="net.GND" /><W a="U1.PB1" b="net.PB1" />
  {/* every signal pin to its net: the other sheets use the net names only */}
  <W a="U1.FUSBDP" b="net.FUSB_DP" /><W a="U1.FUSBDM" b="net.FUSB_DM" /><W a="U1.HUSBDP" b="net.HUSB_DP" /><W a="U1.HUSBDM" b="net.HUSB_DM" /><W a="U1.DACL" b="net.DACL" /><W a="U1.DACR" b="net.DACR" /><W a="U1.PH7" b="net.AUX_L" /><W a="U1.PH4" b="net.AUX_R" /><W a="U1.PH2" b="net.MIDI_TX" /><W a="U1.PH8" b="net.MIDI_RX" /><W a="U1.PC9" b="net.LCD_CLK" /><W a="U1.PC10" b="net.LCD_DO" /><W a="U1.PC6" b="net.LCD_RST" /><W a="U1.PC8" b="net.LCD_DC" /><W a="U1.PC7" b="net.LCD_CS" /><W a="U1.PA2" b="net.LCD_BL" /><W a="U1.PB6" b="net.MASTER" /><W a="U1.PA4" b="net.SR_SER" /><W a="U1.PA3" b="net.SR_CLK" /><W a="U1.PA1" b="net.SR_LATCH" />
  {L.ROWS.map((p, r) => <W key={p} a={`U1.${p}`} b={`net.ROW${r}`} />)}
  {EXP_PINS.map((s) => <W key={s} a={`U1.${s}`} b={`net.${s}`} />)}
</>)

// ---------- sheet 2: power and the two USB ports ----------
export const Power = () => {
  const xc = L.REAR.usbC, xa = L.REAR.usbA
  return (<>
    {/* USB-C: device port (FUSB, also JieLi's download port) and the board's 5 V supply */}
    <UsbC name="J2" {...at(xc, L.EDGE_Y - 4.9, 180)} />
    <W a="J2.A4B9" b="net.VBUS" /><W a="J2.B4A9" b="net.VBUS" /><W a="J2.A1B12" b="net.GND" /><W a="J2.B1A12" b="net.GND" />
    {["EH1", "EH2", "EH3", "EH4"].map((p) => <W key={p} a={`J2.${p}`} b="net.GND" />)}
    <R n="R7" v="5.1k" x={xc - 2.2} y={50.2} rot={90} a="J2.A5" b="net.GND" />
    <R n="R8" v="5.1k" x={xc + 2.2} y={50.2} rot={90} a="J2.B5" b="net.GND" />
    <W a="J2.A6" b="net.FUSB_DP" /><W a="J2.B6" b="net.FUSB_DP" /><W a="J2.A7" b="net.FUSB_DM" /><W a="J2.B7" b="net.FUSB_DM" />
    <UsbEsd name="U3" {...at(xc, 46.4)} />
    <W a="U3.pin1" b="net.FUSB_DP" /><W a="U3.pin6" b="net.FUSB_DP" /><W a="U3.pin3" b="net.FUSB_DM" /><W a="U3.pin4" b="net.FUSB_DM" />
    <W a="U3.pin2" b="net.GND" /><W a="U3.pin5" b="net.VBUS" />
    

    {/* power switch: the slide switch only pulls the P-FET's gate low (it is a 50 mA part) */}
    <PFet name="Q1" {...at(86, 54.6, 90)} />
    <W a="Q1.S" b="net.VBUS" /><W a="Q1.D" b="net.V5" /><W a="Q1.G" b="net.PWR_G" />
    <R n="R9" v="100k" x={86} y={50.6} a="net.VBUS" b="net.PWR_G" />
    <Slide name="SW_PWR" {...at(L.REAR.power, L.EDGE_Y - 2.8, 180)} />
    <W a="SW_PWR.pin2" b="net.PWR_G" /><W a="SW_PWR.pin1" b="net.GND" />
    <C n="C23" v="10uF" fp="0603" x={90.6} y={50.6} a="net.V5" />

    {/* 3.3 V for the screen, logic and the radio's PA (the chip's own LDO feeds IOVDD) */}
    <Ldo name="U4" {...at(98.6, 54.4, 180)} />
    <W a="U4.VIN" b="net.V5" /><W a="U4.GND" b="net.GND" /><W a="U4.VOUT1" b="net.V3V3" /><W a="U4.VOUT2" b="net.V3V3" />
    <C n="C24" v="10uF" fp="0603" x={106.2} y={57.0} rot={90} a="net.V3V3" />
    <C n="C25" v="10uF" fp="0603" x={106.2} y={52.0} rot={90} a="net.V3V3" />
    <R n="R10" v="0" x={22.6} y={12.6} a="net.V5" b="net.VBAT" />

    {/* USB-A: host port on the high-speed controller (HUSB), 5 V through a 0.5 A resettable fuse */}
    <UsbA name="J3" {...at(xa, L.EDGE_Y - 10.2, 180)} />
    <chip name="F1" footprint="1206" pinLabels={{ pin1: ["A"], pin2: ["B"] }} manufacturerPartNumber="SMD1206P050TF/15"
      supplierPartNumbers={{ jlcpcb: ["C106264"] }} {...at(63.4, 50.6, 90)} />
    <W a="F1.A" b="net.V5" /><W a="F1.B" b="net.VBUS_H" />
    <C n="C26" v="10uF" fp="0603" x={63.4} y={46.4} a="net.VBUS_H" />
    <W a="J3.VCC" b="net.VBUS_H" /><W a="J3.GND" b="net.GND" /><W a="J3.SHLD1" b="net.GND" /><W a="J3.pin6" b="net.GND" />
    <W a="J3.D_POS" b="net.HUSB_DP" /><W a="J3.D_NEG" b="net.HUSB_DM" />
    <UsbEsd name="U5" {...at(xa, 44.6)} />
    <W a="U5.pin1" b="net.HUSB_DP" /><W a="U5.pin6" b="net.HUSB_DP" /><W a="U5.pin3" b="net.HUSB_DM" /><W a="U5.pin4" b="net.HUSB_DM" />
    <W a="U5.pin2" b="net.GND" /><W a="U5.pin5" b="net.VBUS_H" />
    
  </>)
}

// ---------- sheet 3: audio out / in and TRS MIDI ----------
// PJ-320D: pin1 sleeve, pin2 ring 1, pin3 ring 2, pin4 tip. A TRS plug's sleeve bridges ring 2 and sleeve.
const jackAt = (x: number) => at(x, L.EDGE_Y - 7, 270)
export const Audio = () => {
  const o = L.REAR.audioOut, i = L.REAR.audioIn, mi = L.REAR.midiIn, mo = L.REAR.midiOut
  return (<>
    {/* line out from the chip's own DAC: 10 uF, 100 R, 47 k bleed */}
    <Jack name="J4" {...jackAt(o)} /><W a="J4.pin1" b="net.GND" /><W a="J4.pin3" b="net.GND" />
    
    <C n="C27" v="10uF" fp="0805" x={o - 2.4} y={43.0} rot={90} a="net.DACL" b="net.OUT_LC" />
    <C n="C28" v="10uF" fp="0805" x={o + 2.4} y={43.0} rot={90} a="net.DACR" b="net.OUT_RC" />
    <R n="R11" v="100" x={o - 2.4} y={46.6} rot={90} a="net.OUT_LC" b="net.OUT_L" />
    <R n="R12" v="100" x={o + 2.4} y={46.6} rot={90} a="net.OUT_RC" b="net.OUT_R" />
    <R n="R13" v="47k" x={o - 4.6} y={46.6} rot={90} a="net.OUT_LC" b="net.GND" />
    <R n="R14" v="47k" x={o + 4.6} y={46.6} rot={90} a="net.OUT_RC" b="net.GND" />
    <W a="J4.pin4" b="net.OUT_L" /><W a="J4.pin2" b="net.OUT_R" />

    {/* line in to the two AUX inputs (AUX1 = PH7, AUX3 = PH4), 1 k and 1 uF each */}
    <Jack name="J5" {...jackAt(i)} /><W a="J5.pin1" b="net.GND" /><W a="J5.pin3" b="net.GND" />
    <W a="J5.pin4" b="net.IN_L" /><W a="J5.pin2" b="net.IN_R" />
    <R n="R15" v="100k" x={i - 4.6} y={46.6} rot={90} a="net.IN_L" b="net.GND" />
    <R n="R16" v="100k" x={i + 4.6} y={46.6} rot={90} a="net.IN_R" b="net.GND" />
    <R n="R17" v="1k" x={i - 2.4} y={46.6} rot={90} a="net.IN_L" b="net.IN_LR" />
    <R n="R18" v="1k" x={i + 2.4} y={46.6} rot={90} a="net.IN_R" b="net.IN_RR" />
    <C n="C29" v="1uF" x={i - 2.4} y={44.0} rot={90} a="net.IN_LR" b="net.AUX_L" />
    <C n="C30" v="1uF" x={i + 2.4} y={44.0} rot={90} a="net.IN_RR" b="net.AUX_R" />
    

    {/* MIDI out, TRS type A at 3.3 V: tip = data through 10 R, ring = 3.3 V through 33 R */}
    <Jack name="J6" {...jackAt(mo)} /><W a="J6.pin1" b="net.GND" /><W a="J6.pin3" b="net.GND" />
    <R n="R19" v="10" x={mo - 2.4} y={46.6} rot={90} a="net.MIDI_TX" b="J6.pin4" />
    <R n="R20" v="33" x={mo + 2.4} y={46.6} rot={90} a="net.V3V3" b="J6.pin2" />
    

    {/* MIDI in, TRS type A, isolated: ring -> 220 R -> LED anode, tip -> LED cathode, sleeve left open */}
    <Jack name="J7" {...jackAt(mi)} />
    <Opto name="U6" {...at(mi - 1, 39.6, 90)} />
    <R n="R21" v="220" x={mi + 5.4} y={46.6} rot={90} a="J7.pin2" b="net.MIDI_A" />
    <W a="U6.AN" b="net.MIDI_A" /><W a="U6.CAT" b="net.MIDI_K" /><W a="J7.pin4" b="net.MIDI_K" />
    <D n="D1" x={mi + 6.2} y={41.0} rot={90} a="net.MIDI_K" k="net.MIDI_A" />
    <W a="U6.VCC" b="net.V3V3" /><W a="U6.GND" b="net.GND" /><W a="U6.VO" b="net.MIDI_RX" />
    <C n="C31" v="100nF" x={mi - 8.8} y={41.6} rot={90} a="net.V3V3" />
    <R n="R22" v="4.7k" x={mi - 8.8} y={37.6} rot={90} a="net.V3V3" b="net.MIDI_RX" />
    
  </>)
}

// ---------- sheet 4: screen, MASTER pot, expansion header ----------
export const Ui = () => (<>
  {/* 8-pin SPI screen module (GND VCC SCL SDA RES DC CS BLK), SPI1 group B as on the FM-1 */}
  <pinheader name="J8" pinCount={8} pitch="2.54mm" gender="female" footprint="pinrow8"
    pinLabels={["GND", "VCC", "SCL", "SDA", "RES", "DC", "CS", "BLK"]} {...at(L.LCD_HDR_XY[0], L.LCD_HDR_XY[1], 90)} />
  <W a="J8.GND" b="net.GND" /><W a="J8.VCC" b="net.V3V3" />
  <W a="J8.SCL" b="net.LCD_CLK" />
  <W a="J8.SDA" b="net.LCD_DO" />
  <W a="J8.RES" b="net.LCD_RST" />
  <W a="J8.DC" b="net.LCD_DC" />
  <W a="J8.CS" b="net.LCD_CS" />
  <C n="C32" v="10uF" fp="0603" x={-37.6} y={36.4} a="net.V3V3" />
  {/* backlight: PA2 low = on, as on the FM-1 */}
  <PFet name="Q2" {...at(-37.4, 10.0, 90)} />
  <W a="Q2.S" b="net.V3V3" /><W a="Q2.G" b="net.LCD_BL" /><W a="Q2.D" b="J8.BLK" />
  <R n="R23" v="10k" x={-37.4} y={6.4} a="net.V3V3" b="net.LCD_BL" />

  {/* MASTER pot on PB6 (ADC4), as on the FM-1 */}
  <Pot name="RV1" {...at(L.MASTER_XY[0], L.MASTER_XY[1])} />
  <W a="RV1.pin1" b="net.GND" /><W a="RV1.pin3" b="net.IOVDD" /><W a="RV1.pin2" b="net.MASTER" />
  <W a="RV1.EH1" b="net.GND" /><W a="RV1.EH2" b="net.GND" />
  <C n="C33" v="100nF" x={L.MASTER_XY[0]} y={L.MASTER_XY[1] - 6.6} a="net.MASTER" />

  {/* expansion: 2 x 10, 2.54 mm. I2S (ALNK0) on PC0..PC5, I2C on PH0/PH1, the rest free GPIO */}
  <pinheader name="J9" pinCount={10} pitch="2.54mm" gender="female" footprint="pinrow10" pinLabels={EXP_A.map((s) => `A_${s}`)}
    {...at(L.EXP_XY[0], L.EXP_XY[1] + 1.27)} />
  <pinheader name="J10" pinCount={10} pitch="2.54mm" gender="female" footprint="pinrow10" pinLabels={EXP_B.map((s) => `B_${s}`)}
    {...at(L.EXP_XY[0], L.EXP_XY[1] - 1.27)} />
  {EXP_A.map((s) => <W key={s} a={`J9.A_${s}`} b={`net.${s}`} />)}
  {EXP_B.map((s) => <W key={s} a={`J10.B_${s}`} b={`net.${s}`} />)}
</>)

// ---------- sheet 5: keys, buttons and encoders: the FM-1's 11 x 6 diode matrix behind two 74HC595 ----------
const Key = ({ id, x, y, dy }: { id: number; x: number; y: number; dy: number }) => {
  const [r, c] = L.matrixOf(id), n = id < 14 ? `SB${id}` : `SK${id - 14}`
  return (<>
    <Tact name={n} {...at(x, y)} />
    <W a={`${n}.A`} b={`net.ROW${r}`} />
    <D n={`D${n}`} x={x + 2.4} y={y + dy} a={`${n}.D`} k={`net.COL${c}`} />
  </>)
}
export const Matrix = () => {
  const keys = L.keyLayout()
  return (<>
    {keys.map(([black, x], n) => <Key key={n} id={14 + n} x={x} y={black ? L.BLACK_SW_Y : L.WHITE_SW_Y} dy={black ? 4.4 : -4.4} />)}
    {L.BTN_XY.map(([x, y], id) => <Key key={id} id={id} x={x} y={y} dy={-4.2} />)}
    {L.ENC_XY.map(([x, y], i) => {
      const [ca, ra, cb, rb] = L.ENC_MAP[i], n = `EN${i}`
      if (ra !== rb) throw new Error("an encoder's two phases share a row")
      return (<React.Fragment key={n}>
        <Encoder name={n} {...at(x, y)} />
        <W a={`${n}.C`} b={`net.ROW${ra}`} />
        <D n={`D${n}A`} x={x - 3.2} y={y - 10.2} rot={90} a={`${n}.A`} k={`net.COL${ca}`} />
        <D n={`D${n}B`} x={x + 3.2} y={y - 10.2} rot={90} a={`${n}.B`} k={`net.COL${cb}`} />
        <W a={`${n}.pin6`} b="net.GND" /><W a={`${n}.pin7`} b="net.GND" />
      </React.Fragment>)
    })}

    {/* column drivers: word bit n of the FM-1's scan = column n, low = selected. U7 holds bits 0..7, U8 bits 8..15 */}
    <HC595 name="U7" {...at(-62, -6)} /><HC595 name="U8" {...at(-44, -6)} />
    
    <W a="U7.DS" b="net.SR_SER" /><W a="U7.Q7S" b="U8.DS" />
    {["U7", "U8"].map((u) => (<React.Fragment key={u}>
      <W a={`${u}.SHCP`} b="net.SR_CLK" /><W a={`${u}.STCP`} b="net.SR_LATCH" />
      <W a={`${u}.OE`} b="net.GND" /><W a={`${u}.MR`} b="net.V3V3" /><W a={`${u}.VCC`} b="net.V3V3" /><W a={`${u}.GND`} b="net.GND" />
    </React.Fragment>))}
    {Array.from({ length: 11 }, (_, c) => <W key={c} a={`${c < 8 ? "U7" : "U8"}.Q${c % 8}`} b={`net.COL${c}`} />)}
    <C n="C34" v="100nF" x={-69.4} y={-3.2} rot={90} a="net.V3V3" />
    <C n="C35" v="100nF" x={-36.6} y={-3.2} rot={90} a="net.V3V3" />
  </>)
}

export const Mechanical = () => (<>
  {L.SCREW_XY.map(([x, y], i) => <hole key={i} name={`H${i + 1}`} diameter="3.2mm" pcbX={`${x}mm`} pcbY={`${y}mm`} />)}
</>)
