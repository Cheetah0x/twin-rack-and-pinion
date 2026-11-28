# Twin rack and pinion

A Text-to-CAD layout for a vertical crossbar driven by one Feetech STS3215. A shared shaft turns two matching pinions. One rack sits beside each guide rod and both mesh on the same side of the shaft.

- [Twin rack and pinion layout](twin-rack-and-pinion.svg) shows the front and side views.
- [Extended rack STL](extended-robonine-rack.stl) is the 96.17 mm rack for a test print. It adds fourteen teeth to the original 61 mm rack and keeps the same tooth profile.
- [CAD source](extended-robonine-rack.py) builds the assembly preview and contains the standalone rack model.

## Open the assembly

Install [Text-to-CAD](https://www.texttocad.dev/docs/install). Download the [original Robonine gripper STEP](https://github.com/roboninecom/SO-ARM100-101-102-Parallel-Gripper/blob/main/models/RB9.01.062.000%20Gripper.STEP) and put it at `reference/RB9.01.062.000 Gripper.STEP`, or leave it in your Downloads folder.

```sh
cad server start
cad run extended-robonine-rack.py
```

Open the viewer URL printed by the build. To build the standalone rack, add `--rack` after the script name. The source STEP is kept outside Git.

## Prototype status

The rack and pinion geometry come from the [Robonine parallel gripper](https://github.com/roboninecom/SO-ARM100-101-102-Parallel-Gripper). See its [hardware licence](https://github.com/roboninecom/SO-ARM100-101-102-Parallel-Gripper/blob/main/HARDWARE-LICENSE.txt) for the upstream files.

The horizontal shaft is a 165 mm cut from B&Q’s [5 mm varnished drawn-steel round bar](https://www.diy.com/departments/varnished-drawn-steel-round-bar-l-1m-dia-5mm/254224_BQ.prd). The model allows 7.5 mm of engagement in the prototype servo adapter and ends flush with the right support. Nominal diameters are 5.2 mm through the pinions and adapter and 5.3 mm through the plain supports. Measure the finished rod before printing a fit sample. The radial holes are 2.5 mm pilots for tapped M3 set screws.

In the assembly, each rack has a rest shoulder that contacts the top beam. The straight section of each opening clears the tooth tips by 2 mm, the back by 0.6 mm and each side by 0.6 mm. Both mouths flare. The guide rods and crossbar bushings guide travel. The standalone rack STL represents the 96.17 mm shoulderless tooth test piece.

The frame and supports are prototype layouts. The fit, full stroke and strength have not been tested. The rack passed the Text-to-CAD PETG check with a 0.25 mm nozzle with warnings about tooth gaps. The 0.4 mm check flagged the fine tooth tips. Test one rack against the original pinion before printing the second.
