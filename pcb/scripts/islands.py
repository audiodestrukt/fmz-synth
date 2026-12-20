"""islands.py <board>: ground-pour outlines that contain no ground via or plated hole (design mm). /usr/bin/python3."""
import sys, pcbnew
b = pcbnew.LoadBoard(sys.argv[1]); mm = pcbnew.ToMM
bb = b.GetBoardEdgesBoundingBox(); cx, cy = bb.GetCenter().x, bb.GetCenter().y
ties = [t.GetPosition() for t in b.GetTracks() if isinstance(t, pcbnew.PCB_VIA) and t.GetNetname() == 'GND']
ties += [p.GetPosition() for f in b.GetFootprints() for p in f.Pads() if p.GetDrillSize().x > 0 and p.GetNetname() == 'GND']
for z in b.Zones():
    for L in (pcbnew.F_Cu, pcbnew.B_Cu):
        if not z.IsOnLayer(L): continue
        ps = z.GetFilledPolysList(L)
        for i in range(ps.OutlineCount()):
            o = ps.Outline(i); box = o.BBox()
            if any(box.Contains(t) and o.PointInside(t) for t in ties): continue
            pads = [f"{f.GetReference()}.{p.GetNumber()}" for f in b.GetFootprints() for p in f.Pads()
                    if p.GetNetname() == 'GND' and p.IsOnLayer(L) and box.Contains(p.GetPosition()) and o.PointInside(p.GetPosition())]
            c = box.GetCenter()
            print(b.GetLayerName(L), f"({mm(c.x-cx):.2f},{mm(cy-c.y):.2f}) {mm(box.GetWidth()):.2f}x{mm(box.GetHeight()):.2f} mm", pads)
