"""opens.py <board>: every open connection KiCad DRC reports, with its net, the two items and where (design mm)."""
import json, re, subprocess, sys
b = sys.argv[1]; o = b + '.drc.json'
subprocess.run(['kicad-cli', 'pcb', 'drc', b, '--format', 'json', '-o', o, '--severity-all'], capture_output=True)
j = json.load(open(o))
for u in j.get('unconnected_items', []):
    d = [i['description'] for i in u['items']]; p = [i['pos'] for i in u['items']]
    n = re.search(r'\[([^\]]+)\]', d[0]); n = n.group(1) if n else '?'
    print(f"{n:10s}", ' <-> '.join(f"{re.sub(r' *\[[^\]]+\]', '', x)[:34]} @({q['x']-100:.1f},{100-q['y']:.1f})" for x, q in zip(d, p)))
for v in j.get('violations', []):
    if v['type'] in ('clearance', 'shorting_items', 'hole_clearance', 'copper_edge_clearance', 'tracks_crossing'):
        print(v['type'], v['description'][:70], ' | '.join(i['description'][:40] for i in v['items']), f"@({v['items'][0]['pos']['x']-100:.1f},{100-v['items'][0]['pos']['y']:.1f})")
