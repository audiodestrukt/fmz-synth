"""widen_power.py <in> <out> [--w 0.4]: widen supply tracks on a routed board without re-routing.
Every segment of a supply net goes to --w; KiCad DRC then names the segments that no longer clear their
neighbours and those go back to their routed width. Repeats until DRC is clean. /usr/bin/python3 (pcbnew)."""
import sys, json, math, shutil, subprocess, pathlib
import pcbnew
src, out = sys.argv[1], sys.argv[2]
W = float(sys.argv[sys.argv.index('--w') + 1]) if '--w' in sys.argv else 0.4
NETS = {'VBUS', 'VBUS_H', 'V5', 'VBAT', 'V3V3', 'SW', 'DCVDD14', 'IOVDD'}
p = pathlib.Path(src).with_suffix('.kicad_pro')
if p != pathlib.Path(out).with_suffix('.kicad_pro'): shutil.copy(p, pathlib.Path(out).with_suffix('.kicad_pro'))
b = pcbnew.LoadBoard(src); mm = pcbnew.FromMM
segs = [t for t in b.GetTracks() if not isinstance(t, pcbnew.PCB_VIA) and t.GetNetname() in NETS and t.GetWidth() < mm(W)]
orig = {t.m_Uuid.AsString(): t.GetWidth() for t in segs}
wide = set(orig)
for rnd in range(12):
    for t in segs: t.SetWidth(mm(W) if t.m_Uuid.AsString() in wide else orig[t.m_Uuid.AsString()])
    pcbnew.ZONE_FILLER(b).Fill(b.Zones()); pcbnew.SaveBoard(out, b)
    subprocess.run(['kicad-cli', 'pcb', 'drc', out, '--format', 'json', '-o', out + '.drc.json', '--severity-all'], capture_output=True)
    j = json.load(open(out + '.drc.json'))
    bad = set()
    for v in j.get('violations', []) + j.get('unconnected_items', []):
        if v['type'] in ('silk_over_copper', 'silk_overlap', 'courtyards_overlap', 'lib_footprint_issues', 'lib_footprint_mismatch'): continue
        for i in v['items']:
            if i['uuid'] in wide: bad.add(i['uuid'])
        if not any(i['uuid'] in wide for i in v['items']) and v['type'] != 'unconnected_items': print('  other:', v['type'], v['description'][:60])
        if v['type'] == 'unconnected_items':                       # a pour sliver cut by a widened track: narrow what is nearby
            for i in v['items']:
                x, y = i['pos']['x'], i['pos']['y']
                for t in segs:
                    s, e = t.GetStart(), t.GetEnd()
                    if t.m_Uuid.AsString() in wide and min(math.hypot(pcbnew.ToMM(q.x) - x, pcbnew.ToMM(q.y) - y) for q in (s, e)) < 2.5: bad.add(t.m_Uuid.AsString())
    print(f'round {rnd}: {len(wide)} wide, {len(bad)} to narrow'); sys.stdout.flush()
    if not bad: break
    wide -= bad
tot = sum(t.GetLength() for t in segs); w = sum(t.GetLength() for t in segs if t.m_Uuid.AsString() in wide)
print(f'widen_power: {pcbnew.ToMM(w):.0f} of {pcbnew.ToMM(tot):.0f} mm of supply track at {W} mm')
