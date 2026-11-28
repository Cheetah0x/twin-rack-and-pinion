# Twin rack and pinion

A Text-to-CAD layout for a vertical crossbar driven by one Feetech STS3215. A shared shaft turns two matching pinions. One rack sits beside each guide rod and both mesh on the same side of the shaft.

- [Twin rack and pinion layout](twin-rack-and-pinion.svg) shows the front and side views.
- [Extended rack STL](extended-robonine-rack.stl) is the 76.07 mm rack for a test print. It adds six teeth to the original 61 mm rack and keeps the same tooth profile.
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

The frame, shaft supports and coupling in the preview are layout placeholders. The fit, full stroke and strength have not been tested. The rack passed the Text-to-CAD PETG check with a 0.25 mm nozzle with warnings about tooth gaps. The 0.4 mm check flagged the fine tooth tips. Test one rack against the original pinion before printing the second.
