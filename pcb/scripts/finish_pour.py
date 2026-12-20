"""finish_pour.py <in.kicad_pcb> <out.kicad_pcb>: copy the B.Cu ground pour onto F.Cu as well, refill, save.
Run with /usr/bin/python3 (pcbnew). A top-side pour ties together ground stubs the bottom pour cannot reach
where bottom-layer tracks cut it into islands."""
import sys, shutil, pathlib
import pcbnew
src, out = sys.argv[1], sys.argv[2]
b = pcbnew.LoadBoard(src)
zs = [z for z in b.Zones() if z.GetNetname() == 'GND']
if not any(z.IsOnLayer(pcbnew.F_Cu) for z in zs):
    z = zs[0].Duplicate(); z = pcbnew.Cast_to_ZONE(z) if hasattr(pcbnew, 'Cast_to_ZONE') else z
    z.SetLayer(pcbnew.F_Cu); z.SetZoneName('pour_GND_F.Cu'); z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    b.Add(z)
for z in b.Zones(): z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(out, b)
p = pathlib.Path(src).with_suffix('.kicad_pro')
if p.exists() and p != pathlib.Path(out).with_suffix('.kicad_pro'): shutil.copy(p, pathlib.Path(out).with_suffix('.kicad_pro'))
print('zones:', [(z.GetZoneName(), z.GetLayerName()) for z in b.Zones()])
