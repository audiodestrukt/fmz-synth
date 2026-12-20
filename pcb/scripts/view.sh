#!/bin/bash
# view.sh [x0 y0 x1 y1 out.png]: export the placement to KiCad and render it (board mm, origin centre, y up)
set -e; cd "$(dirname "$0")/.."; export PATH="$HOME/.bun/bin:$PATH"
B=${BOARD:-build/place.kicad_pcb}
if [ -z "$NOEXPORT" ]; then timeout 900 npx tsci build index.circuit.tsx > build/build.log 2>&1 || true
  timeout 900 npx tsci export index.circuit.tsx -f kicad_pcb -o build/place.kicad_pcb > build/export.log 2>&1; fi
kicad-cli pcb export svg $B -o build/view.svg --layers "${LAYERS:-F.Cu,B.Cu,F.SilkS,Edge.Cuts,F.CrtYd}" --exclude-drawing-sheet --page-size-mode 2 >/dev/null
convert -density ${DPI:-300} -background white -flatten build/view.svg build/view.png
python3 -I - "$@" <<'PY'
import sys
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
im=Image.open('build/view.png'); w,h=im.size; s=w/290.4
a=sys.argv[1:]
if len(a)>=5:
    x0,y0,x1,y1=map(float,a[:4]); c=im.crop((int((x0+145.2)*s),int((61.2-y1)*s),int((x1+145.2)*s),int((61.2-y0)*s)))
    if c.size[0]>1900: c=c.resize((1900,int(1900*c.size[1]/c.size[0])))
    c.save(a[4])
else: im.resize((1700,int(1700*h/w))).save('build/view_all.png')
PY
