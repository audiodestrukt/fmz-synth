# FMZ

An open, community-hackable synth on the JieLi AC79 family, source-compatible with the M-VAVE FM-1:
the same control set (27 keys from F3, 14 buttons, 7 encoders, a MASTER pot), so FM-1 code can be
rebuilt for it against a shared hardware layer. One bigger AC79 part, more RAM, a larger and faster
screen, an expansion header, audio in and a USB host socket.

Status: concept model, plus a first routed main board (not yet reviewed by a person or built). SoC: JieLi AC7916A.

## Concept model

    python cad/scene.py        # build/fmz.glb (metres, Y up) + build/stl/*.stl
    ONEAPI_DEVICE_SELECTOR='opencl:*' LC_ALL=C LANG=C \
        blender -b -P cad/render.py -- build/fmz.glb renders/hero.png

- `cad/params.py` every dimension; `cad/parts.py` the solids; `cad/scene.py` materials and export;
  `cad/render.py` the Blender studio (`--az --el --dist --res --samples --look`).
- `ONEAPI_DEVICE_SELECTOR` stops Blender 5.2 crashing in its Intel GPU probe on this machine.

![hero](renders/hero.png)

## Main board

`pcb/` is a tscircuit project (placement and netlist in code) routed in KiCad 9 with Freerouting 2.6.0.

    cd pcb
    npx tsci build index.circuit.tsx       # netlist + placement -> dist/index/circuit.json
    scripts/route.sh                       # export, pour, route, stitch, DRC/DFM gates -> index.circuit.kicad_pcb
    /usr/bin/python3 scripts/finish_fmz.py build/base.kicad_pcb build/fin.kicad_pcb       # hand fixes for the frozen route
    /usr/bin/python3 scripts/widen_power.py build/fin.kicad_pcb build/wide.kicad_pcb --w 0.4
    /usr/bin/python3 scripts/widen_power.py build/wide.kicad_pcb index.circuit.kicad_pcb --w 0.25
        scripts/fab.sh                         # fab/: Gerbers + drill zip, BOM, placement file

- `lib/fmz.tsx` the circuit, one component per schematic sheet; `lib/layout.ts` where the anchors sit (same
  frame as `cad/params.py`); `lib/AC7916A.tsx` the SoC footprint and pin names.
- `docs/schematic/*.svg` one sheet each (auto-drawn from the same source), `docs/pinmap.md`, `docs/BOM.md`.
- `fab/` the bundle for the board house.

Known limits of this first route (fix by hand in KiCad before ordering): about 590 mm of supply track is still
0.15 mm wide where neighbours left no room (V5 175 mm, V3V3 257 mm, IOVDD 152 mm); USB pairs are not
length- or impedance-matched; the RF feed to the u.FL is not a controlled 50 ohm line. `scripts/route.sh`
re-routes from scratch and moves everything, so `finish_fmz.py`'s coordinates only fit `build/base.kicad_pcb`.

## License

Hardware (board, schematics, CAD) is CERN-OHL-P-2.0; scripts are MIT. See `LICENSE` for what falls under
which, and for the third-party material that is under neither.
