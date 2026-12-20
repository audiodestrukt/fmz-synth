"""stitch_gnd.py <in.kicad_pcb> <out.kicad_pcb> [--grid 5] [--fine x0,y0,x1,y1,pitch]
Ground stitching vias wherever BOTH ground pours are filled with room for a 0.6/0.3 via, on a grid (design mm,
origin board centre). A via goes in only when a 0.55 mm-radius disc around it lies inside the fill on both
layers (the fill already keeps clearance from every other net) and no drilled hole is within 0.5 mm edge to
edge. Refills and saves. Run with /usr/bin/python3 (pcbnew)."""
import sys, math, shutil, pathlib
import pcbnew
a = sys.argv[1:]; src, out = a[0], a[1]
grid = float(a[a.index('--grid') + 1]) if '--grid' in a else 5.0
fine = [list(map(float, a[i + 1].split(','))) for i, x in enumerate(a) if x == '--fine']
b = pcbnew.LoadBoard(src); mm = pcbnew.FromMM
bb = b.GetBoardEdgesBoundingBox(); cx, cy = bb.GetCenter().x, bb.GetCenter().y
zF = [z for z in b.Zones() if z.GetNetname() == 'GND' and z.IsOnLayer(pcbnew.F_Cu)]
zB = [z for z in b.Zones() if z.GetNetname() == 'GND' and z.IsOnLayer(pcbnew.B_Cu)]
gnd = zF[0].GetNetCode()
holes = [(p.GetPosition().x, p.GetPosition().y, max(p.GetDrillSize().x, p.GetDrillSize().y) / 2)
         for f in b.GetFootprints() for p in f.Pads() if p.GetDrillSize().x > 0]
holes += [(t.GetPosition().x, t.GetPosition().y, t.GetDrillValue() / 2) for t in b.GetTracks() if isinstance(t, pcbnew.PCB_VIA)]
tie = set((p.GetPosition().x, p.GetPosition().y, max(p.GetDrillSize().x, p.GetDrillSize().y) / 2) for f in b.GetFootprints() for p in f.Pads() if p.GetDrillSize().x > 0 and p.GetNetname() == 'GND')
tie |= set((t.GetPosition().x, t.GetPosition().y, t.GetDrillValue() / 2) for t in b.GetTracks() if isinstance(t, pcbnew.PCB_VIA) and t.GetNetname() == 'GND')
def filled(zs, layer, x, y):
    return any(z.HitTestFilledArea(layer, pcbnew.VECTOR2I(int(x), int(y)), 0) for z in zs)
def ok(x, y):
    r = mm(0.55)
    pts = [(x, y)] + [(x + r * math.cos(t), y + r * math.sin(t)) for t in [i * math.pi / 6 for i in range(12)]]
    if not all(filled(zF, pcbnew.F_Cu, *p) and filled(zB, pcbnew.B_Cu, *p) for p in pts): return False
    return all(math.hypot(x - hx, y - hy) - hr - mm(0.15) >= mm(0.55) for hx, hy, hr in holes)
def frange(lo, hi, st):
    v = lo
    while v <= hi + 1e-9: yield v; v += st
cands = [(x, y) for x in frange(-144, 144, grid) for y in frange(-60, 60, grid)]
for x0, y0, x1, y1, p in fine: cands += [(x, y) for x in frange(x0, x1, p) for y in frange(y0, y1, p)]
n = 0
for dx, dy in cands:
    x, y = cx + mm(dx), cy - mm(dy)
    if not ok(x, y): continue
    v = pcbnew.PCB_VIA(b); v.SetPosition(pcbnew.VECTOR2I(int(x), int(y))); v.SetWidth(pcbnew.F_Cu, mm(0.6))
    v.SetDrill(mm(0.3)); v.SetNetCode(gnd); v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu); b.Add(v)
    holes.append((x, y, mm(0.15))); tie.add((x, y, mm(0.15))); n += 1
# then every top-pour outline that holds a ground pad but no via or plated hole: scan it finely for one via
def ok2(x, y, r=mm(0.46)):
    pts = [(x, y)] + [(x + r * math.cos(t), y + r * math.sin(t)) for t in [i * math.pi / 8 for i in range(16)]]
    return all(filled(zF, pcbnew.F_Cu, *p) and filled(zB, pcbnew.B_Cu, *p) for p in pts) and \
        all(math.hypot(x - hx, y - hy) - hr - mm(0.15) >= mm(0.5) for hx, hy, hr in holes)
m = 0
for z in zF:
    ps = z.GetFilledPolysList(pcbnew.F_Cu)
    for i in range(ps.OutlineCount()):
        o = ps.Outline(i); box = o.BBox()
        inside = lambda q: box.Contains(pcbnew.VECTOR2I(int(q[0]), int(q[1]))) and o.PointInside(pcbnew.VECTOR2I(int(q[0]), int(q[1])))
        if any(inside(h) for h in tie): continue
        if not any(p.GetNetname() == 'GND' and inside((p.GetPosition().x, p.GetPosition().y)) for f in b.GetFootprints() for p in f.Pads()): continue
        done = False
        for x in range(box.GetLeft(), box.GetRight(), mm(0.1)):
            for y in range(box.GetTop(), box.GetBottom(), mm(0.1)):
                if inside((x, y)) and ok2(x, y):
                    v = pcbnew.PCB_VIA(b); v.SetPosition(pcbnew.VECTOR2I(x, y)); v.SetWidth(pcbnew.F_Cu, mm(0.6)); v.SetDrill(mm(0.3))
                    v.SetNetCode(gnd); v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu); b.Add(v); holes.append((x, y, mm(0.15))); tie.add((x, y, mm(0.15))); m += 1; done = True; break
            if done: break
        if not done: c = box.GetCenter(); print(f"  no room for a via in the island at ({pcbnew.ToMM(c.x-cx):.1f},{pcbnew.ToMM(cy-c.y):.1f})")
print('stitch_gnd: island vias', m)
pcbnew.ZONE_FILLER(b).Fill(b.Zones()); pcbnew.SaveBoard(out, b)
p = pathlib.Path(src).with_suffix('.kicad_pro')
if p.exists() and p != pathlib.Path(out).with_suffix('.kicad_pro'): shutil.copy(p, pathlib.Path(out).with_suffix('.kicad_pro'))
print('stitch_gnd:', n, 'vias')
