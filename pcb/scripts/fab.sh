#!/usr/bin/env bash
# fab.sh [board]: the order bundle in fab/: Gerbers + drill (zipped), the BOM from scripts/bom.py, and a
# placement file holding exactly the parts in the assembly BOM.
set -eu; cd "$(dirname "$0")/.."; B="${1:-index.circuit.kicad_pcb}"
rm -rf fab build/fabtmp; mkdir -p build/fabtmp fab
cp "$B" build/fabtmp/fmz.kicad_pcb; cp "${B%.kicad_pcb}.kicad_pro" build/fabtmp/fmz.kicad_pro
bash scripts/make_fab.sh build/fabtmp/fmz.kicad_pcb fmz jlcpcb | grep -E "✓|✗|ACTIONABLE|DONE" || true
cp build/fabtmp/fab/fmz-gerbers.zip fab/
python3 scripts/bom.py
kicad-cli pcb export pos build/fabtmp/fmz.kicad_pcb --format csv --units mm --side both -o build/fabtmp/pos.csv >/dev/null
python3 - <<'PY'
import csv
want = set(r for row in csv.DictReader(open('fab/fmz-bom.csv')) for r in row['Designator'].split(','))
rows = [r for r in csv.DictReader(open('build/fabtmp/pos.csv')) if r['Ref'] in want]
with open('fab/fmz-cpl.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['Designator', 'Mid X', 'Mid Y', 'Layer', 'Rotation'])
    for r in rows: w.writerow([r['Ref'], r['PosX'], r['PosY'], 'Top' if r['Side'] == 'top' else 'Bottom', r['Rot']])
print('placement file:', len(rows), 'parts;', len(want - set(r['Ref'] for r in rows)), 'BOM designators without a position')
PY
ls fab
