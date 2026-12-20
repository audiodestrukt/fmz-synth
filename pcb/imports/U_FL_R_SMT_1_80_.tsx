import type { ChipProps } from "@tscircuit/props"

const pinLabels = {
  pin1: ["SIG"],
  pin2: ["GND2"],
  pin3: ["GND1"]
} as const

export const U_FL_R_SMT_1_80_ = (props: ChipProps<typeof pinLabels>) => {
  return (
    <chip
      pinLabels={pinLabels}
      supplierPartNumbers={{
  "jlcpcb": [
    "C88374"
  ]
}}
      manufacturerPartNumber="U_FL_R_SMT_1_80_"
      footprint={<footprint>
        <smtpad portHints={["pin3"]} pcbX="1.474978mm" pcbY="0.47488475mm" width="1.0500106mm" height="2.1999956mm" shape="rect" />
<smtpad portHints={["pin2"]} pcbX="-1.474978mm" pcbY="0.47488475mm" width="1.0500106mm" height="2.1999956mm" shape="rect" />
<smtpad portHints={["pin1"]} pcbX="0mm" pcbY="-1.04987725mm" width="0.999998mm" height="1.0500106mm" shape="rect" />
<silkscreenpath route={[{"x":0.2999993999999333,"y":1.8123725500000774},{"x":1.2999973999999384,"y":1.8123725500000774},{"x":1.2999973999999384,"y":1.8060225500000797}]} />
<silkscreenpath route={[{"x":-1.299997400000052,"y":1.8060225500000797},{"x":-1.299997400000052,"y":1.8123725500000774},{"x":-0.3499866000000793,"y":1.8123725500000774},{"x":-0.3499866000000793,"y":2.062359350000065},{"x":0.2999993999999333,"y":2.062359350000065},{"x":0.2999993999999333,"y":1.8123725500000774}]} />
<silkscreenpath route={[{"x":0.731138999999871,"y":-0.9221152499999334},{"x":1.2699999999998681,"y":-0.9221152499999334},{"x":1.2699999999998681,"y":-0.8562530499998502}]} />
<silkscreenpath route={[{"x":-1.2699999999999818,"y":-0.8562530499998502},{"x":-1.2699999999999818,"y":-0.9221152499999334},{"x":-0.7311389999999847,"y":-0.9221152499999334}]} />
<silkscreentext text="{NAME}" pcbX="0mm" pcbY="3.02428475mm" anchorAlignment="center" fontSize="1mm" />
<courtyardoutline outline={[{"x":-1.748600000000124,"y":2.2742847499999925},{"x":1.7486000000000104,"y":2.2742847499999925},{"x":1.7486000000000104,"y":-1.3245152499998767},{"x":-1.748600000000124,"y":-1.3245152499998767},{"x":-1.748600000000124,"y":2.2742847499999925}]} />
      </footprint>}
      cadModel={{
        objUrl: "https://modelcdn.tscircuit.com/easyeda_models/assets/C88374.obj?uuid=286ce1aee5764889ae249e36cfa94f79",
        stepUrl: "https://modelcdn.tscircuit.com/easyeda_models/assets/C88374.step?uuid=286ce1aee5764889ae249e36cfa94f79",
        pcbRotationOffset: 0,
        modelOriginPosition: { x: 0, y: -0.4748720500000445, z: -0.001 },
      }}
      {...props}
    />
  )
}