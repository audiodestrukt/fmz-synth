"""bom.py: the FMZ bill of materials from the built circuit (dist/index/circuit.json).
Writes fab/fmz-bom.csv (JLCPCB assembly upload: Comment, Designator, Footprint, JLCPCB Part #),
fab/fmz-bom-full.csv (every part, with quantity, source and notes) and ../docs/BOM.md.
LCSC numbers: imported parts carry their own; passives take the first stocked match tscircuit's parts engine found."""
import csv, json, re, collections, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
j = json.load(open(root / 'dist/index/circuit.json'))
# value -> (description, package, source note). Keyed by manufacturer part number for chips.
INFO = {
 'AC7916A': ('JieLi AC7916A Wi-Fi/BT audio SoC, in-package SDRAM', 'QFN-76 9x9 0.4mm', 'CONSIGNED: not stocked at JLCPCB/LCSC; buy from a JieLi distributor and confirm the SDRAM suffix'),
 'AF_90_WJDG': ('USB-A receptacle, right angle', 'through-hole', ''), 'AMS1117_3_3': ('AMS1117-3.3 LDO, 1 A', 'SOT-223', ''),
 'AO3401A': ('AO3401A P-MOSFET, 30 V 4 A', 'SOT-23', ''), 'A_74HC595D_118': ('74HC595D shift register', 'SOIC-16', ''),
 'EC11E09244BS': ('EC11 rotary encoder, no switch', 'through-hole', 'check shaft length against the panel'),
 'H11L1S_TA_': ('H11L1 Schmitt optocoupler', 'SMD-6', ''), 'MSK12C02': ('MSK12C02 slide switch, SPDT', 'SMD', ''),
 'PJ_320D': ('PJ-320D 3.5 mm TRRS jack', 'SMD', 'verify tip/ring pin order against the part in hand before ordering'),
 'PNLS4030_100M_10UH': ('10 uH power inductor, 4x4x3 mm', 'SMD 4030', ''), 'RK09K1130AAU': ('RK09K 10k potentiometer', 'through-hole', ''),
 'SMD1206P050TF/15': ('0.5 A resettable fuse', '1206', ''), 'TS_1187A_B_A_B': ('TS-1187A tact switch, 5.1x5.1 mm', 'SMD', ''),
 'TYPE_C_31_M_12': ('USB-C receptacle, 16-pin', 'SMD', ''), 'USBLC6_2SC6': ('USBLC6-2SC6 USB ESD protection', 'SOT-23-6', ''),
 'U_FL_R_SMT_1_80_': ('u.FL antenna connector', 'SMD', ''), 'W25Q128JVSIQ': ('W25Q128JVSIQ 16 MB SPI NOR flash', 'SOIC-8 208mil', ''),
 'XC32M4_24_000_F12NJDTL': ('24 MHz crystal, 12 pF, 10 ppm', 'SMD 3225', ''), '1N4148WS': ('1N4148WS switching diode', 'SOD-323', ''),
}
pkg = {}                                   # passive package from its pads
for e in j:
    if e['type'] == 'pcb_smtpad': pkg.setdefault(e['pcb_component_id'], []).append(e)
comp = {e['source_component_id']: e['pcb_component_id'] for e in j if e['type'] == 'pcb_component'}
def passive_pkg(sid):
    pads = pkg.get(comp.get(sid), [])
    if len(pads) != 2: return '?'
    d = abs(pads[0]['x'] - pads[1]['x']) + abs(pads[0]['y'] - pads[1]['y'])
    return '0402' if d < 1.2 else '0603' if d < 1.8 else '0805' if d < 2.4 else '1206'
def natural(s): return [int(t) if t.isdigit() else t for t in re.findall(r'\d+|\D+', s)]
groups = collections.OrderedDict()
for e in j:
    if e['type'] != 'source_component': continue
    ft, mpn = e['ftype'], e.get('manufacturer_part_number')
    lcsc = (e.get('supplier_part_numbers') or {}).get('jlcpcb', [''])[0]
    note = ''
    if ft == 'simple_resistor': val, p = e['display_resistance'].replace('Ω', '').replace('k', 'k') + ' ohm', passive_pkg(e['source_component_id']); desc = f"resistor {val} 1%"
    elif ft == 'simple_capacitor':
        val, p = e['display_capacitance'], passive_pkg(e['source_component_id']); desc = f"capacitor {val}"
        if val == 'DNP': desc, lcsc, note = 'antenna matching shunt, not fitted', '', 'DNP'
        if val == '10uF' and p == '0603': lcsc = 'C5137565'      # the 10 V part: the engine's first pick is 6.3 V, too little on the 5 V rail
        if val == '4.7uF': lcsc = 'C2936640'
        if val == '10pF': lcsc = 'C782046'                       # C0G
    elif ft == 'simple_pin_header':
        n = sum(1 for q in j if q['type'] == 'source_port' and q['source_component_id'] == e['source_component_id'])
        val, p, desc, lcsc, note = f'1x{n} socket 2.54 mm', 'through-hole', f'female header 1x{n}, 2.54 mm', '', 'hand-solder; any 2.54 mm socket strip'
    else:
        d = INFO[mpn]; val, desc, p, note = mpn, d[0], d[1], d[2]
        if mpn == 'AC7916A': lcsc = ''
    k = (val, p, lcsc); g = groups.setdefault(k, dict(desc=desc, pkg=p, lcsc=lcsc, note=note, refs=[])); g['refs'].append(e['name'])
rows = sorted(groups.values(), key=lambda g: natural(sorted(g['refs'], key=natural)[0]))
for g in rows: g['refs'].sort(key=natural)
(root / 'fab').mkdir(exist_ok=True)
asc = lambda s: s.encode('ascii', 'ignore').decode()
with open(root / 'fab/fmz-bom.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['Comment', 'Designator', 'Footprint', 'JLCPCB Part #'])
    for g in rows:
        if g['lcsc'] and g['pkg'] != 'through-hole': w.writerow([asc(g['desc']), ','.join(g['refs']), g['pkg'], g['lcsc']])
with open(root / 'fab/fmz-bom-full.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['Qty', 'Designators', 'Description', 'Package', 'LCSC', 'Notes'])
    for g in rows: w.writerow([len(g['refs']), ' '.join(g['refs']), asc(g['desc']), g['pkg'], g['lcsc'], asc(g['note'])])
def short(refs): return ', '.join(refs) if len(refs) <= 6 else f"{refs[0]} to {refs[-1]} ({len(refs)})"
md = ['# FMZ main board: bill of materials', '', f'{sum(len(g["refs"]) for g in rows)} parts, {len(rows)} lines. Generated by `pcb/scripts/bom.py`; do not edit by hand.', '',
      '| Qty | Designators | Part | Package | LCSC | Notes |', '|---|---|---|---|---|---|']
md += [f"| {len(g['refs'])} | {short(g['refs'])} | {g['desc']} | {g['pkg']} | {g['lcsc'] or '-'} | {g['note']} |" for g in rows]
(root.parent / 'docs/BOM.md').write_text('\n'.join(md) + '\n')
print(len(rows), 'lines,', sum(len(g['refs']) for g in rows), 'parts;', sum(1 for g in rows if g['lcsc'] and g['pkg'] != 'through-hole'), 'lines in the JLCPCB assembly BOM')
