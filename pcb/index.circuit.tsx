/** FMZ main board: every sheet on one 290.4 x 122.4 mm, 2-layer board. Routed in KiCad (scripts/route2.sh). */
import React from "react"
import { JLCPCB } from "./lib/fab"
import { outline } from "./lib/layout"
import { Soc, Power, Audio, Ui, Matrix, Mechanical } from "./lib/fmz"

export default () => (
  <board outline={outline()} layers={2} routingDisabled {...JLCPCB}>
    <Soc /><Power /><Audio /><Ui /><Matrix /><Mechanical />
  </board>
)
