"""finish_fmz.py <in> <out>: the hand-finish for the frozen route (build/base.kicad_pcb). Coordinates are KiCad mm
and belong to THAT route; after a re-route, re-derive them from scripts/opens.py. /usr/bin/python3 (pcbnew).
 1. ground: join the via by C6 to the ground via 1 mm away on B.Cu (the bottom pour is cut into slivers there)
 2. PC4: the router put a via 0.43 mm from header J9 pin 6, which is a plated hole already: drop the via and its
    bottom stubs, run the top track straight into the pin
 3. remove a dangling bottom ground stub by the USB-C connector"""
import sys, os, math, shutil, pathlib
import pcbnew
src, out = sys.argv[1], sys.argv[2]
b = pcbnew.LoadBoard(src); mm = pcbnew.FromMM
P = lambda x, y: pcbnew.VECTOR2I(mm(x), mm(y))
def track(net, layer, a, c, w=0.15):
    t = pcbnew.PCB_TRACK(b); t.SetStart(P(*a)); t.SetEnd(P(*c)); t.SetWidth(mm(w)); t.SetLayer(layer)
    t.SetNetCode(b.FindNet(net).GetNetCode()); b.Add(t)
def at(p, x, y, tol=0.02): return math.hypot(pcbnew.ToMM(p.x) - x, pcbnew.ToMM(p.y) - y) < tol
track('GND', pcbnew.B_Cu, (89.898, 70.87), (89.328, 69.947))
gone = []
for t in list(b.GetTracks()):
    if t.GetNetname() == 'PC4':
        if isinstance(t, pcbnew.PCB_VIA) and at(t.GetPosition(), 24.174, 62.138): gone.append(t)
        elif t.GetLayer() == pcbnew.B_Cu and (at(t.GetStart(), 24.174, 62.138) or at(t.GetStart(), 23.863, 62.138)): gone.append(t)
    if t.GetNetname() == 'GND' and not isinstance(t, pcbnew.PCB_VIA) and t.GetLayer() == pcbnew.B_Cu and \
       (at(t.GetStart(), 174.7975, 49.4402) or at(t.GetEnd(), 174.7975, 49.4402)): gone.append(t)
print('removed', len(gone))
for t in gone: b.Remove(t)
track('PC4', pcbnew.F_Cu, (24.174, 62.138), (23.27, 62.73))
pcbnew.ZONE_FILLER(b).Fill(b.Zones()); pcbnew.SaveBoard(out, b)
p = pathlib.Path(src).with_suffix('.kicad_pro')
if p.exists() and p != pathlib.Path(out).with_suffix('.kicad_pro'): shutil.copy(p, pathlib.Path(out).with_suffix('.kicad_pro'))
sys.stdout.flush(); os._exit(0)   # skip pcbnew's teardown: removed tracks crash its garbage collector
