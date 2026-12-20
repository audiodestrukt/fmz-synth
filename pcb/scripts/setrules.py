"""setrules.py <board.kicad_pro>: JLCPCB 2-layer rules in the Default net class (0.15 mm track, 0.13 mm clearance)."""
import json, sys
p = sys.argv[1]; j = json.load(open(p))
c = j['net_settings']['classes'][0]; c.update(track_width=0.15, clearance=0.13, via_diameter=0.6, via_drill=0.3)
r = j['board']['design_settings']['rules']
r.update(min_clearance=0.127, min_track_width=0.127, min_copper_edge_clearance=0.3, min_via_diameter=0.5,
         min_through_hole_diameter=0.3, min_text_height=0.25, min_text_thickness=0.05)
import os
if os.environ.get('POWER_MM'):                               # wider class for the supply nets (the router necks down at pins)
    w = float(os.environ['POWER_MM']); pw = dict(c); pw.update(name='Power', track_width=w, priority=0)
    j['net_settings']['classes'] = [c, pw]
    j['net_settings']['netclass_patterns'] = [dict(netclass='Power', pattern=n) for n in
        ('VBUS', 'VBUS_H', 'V5', 'VBAT', 'V3V3', 'SW', 'DCVDD14', 'IOVDD')]
json.dump(j, open(p, 'w'), indent=2)
