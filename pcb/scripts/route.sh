#!/usr/bin/env bash
# route.sh: the FMZ board from source to a routed, checked KiCad board (index.circuit.kicad_pcb).
#   export -> outline gate -> bottom ground pour + JLCPCB rules -> Freerouting 2.6.0 -> top ground pour ->
#   ground stitching -> DRC, floating-pad and DFM gates.  Every stage's output is kept in build/.
set -eu; cd "$(dirname "$0")/.."; export PATH="$HOME/.bun/bin:$PATH"
B=index.circuit.kicad_pcb; KPY=/usr/bin/python3; mkdir -p build
./node_modules/.bin/tsci export -f kicad_pcb index.circuit.tsx -o $B 2>&1 | grep -iE 'exported|error:' || true
node scripts/outline-check.mjs index.circuit.tsx
python3 scripts/merge_nets.py $B --write | tail -1
$KPY scripts/prep_board.py $B --pour GND:B.Cu --fab jlcpcb 2>&1 | grep -E '^prep_board' || true
python3 scripts/setrules.py index.circuit.kicad_pro          # 0.15 track, 0.13 clearance for the router
rm -f build/r1.* build/r2.* build/r3.*
FREERT="${FREERT:-$HOME/.local/bin/freert260}" $KPY scripts/route_kicad_dsn.py $B -o build/r1.kicad_pcb --backend freerouting --time "${MAXT:-400}" --passes "${PASSES:-40}" | tail -2
$KPY scripts/finish_pour.py build/r1.kicad_pcb build/r2.kicad_pcb | tail -1
$KPY scripts/stitch_gnd.py build/r2.kicad_pcb build/r3.kicad_pcb --grid 8 --fine -22,8,14,42,2.0 ${STITCH_AT:-} | tail -1
cp build/r3.kicad_pcb $B
python3 - <<'PY'
import json                                                  # check against the fab's real minimum
p='index.circuit.kicad_pro'; j=json.load(open(p)); j['net_settings']['classes'][0]['clearance']=0.127; json.dump(j,open(p,'w'),indent=2)
PY
python3 scripts/drc_check.py $B | tail -9
python3 scripts/opens.py $B | cut -c1-200
python3 scripts/check_floating.py $B | tail -1
python3 scripts/dfm_check.py $B | sed -n 2,14p | cut -c1-140
