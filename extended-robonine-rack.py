"""Extend a Robonine RB9.01.062.030 rack by six original tooth pitches."""
from math import isclose
from pathlib import Path
import sys

import build123d as bd
from cad import model, step
from cad.build123d import leaves


SOURCE_NAME = "RB9.01.062.000 Gripper.STEP"
SOURCE = Path(__file__).resolve().parent / "reference" / SOURCE_NAME
if not SOURCE.is_file():
    SOURCE = Path.home() / "Downloads" / SOURCE_NAME
PITCH = 2.512  # Repeating pitch measured in the supplied STEP.
EXTRA_TEETH = 6


def slab(shape, start, end):
    tool = bd.Pos(start, -30, -10) * bd.Box(
        end - start, 40, 20, align=(bd.Align.MIN,) * 3
    )
    return shape & tool


def lengthen(original):
    start = 19.35
    overlap = 0.025
    added = EXTRA_TEETH * PITCH
    end = start + added

    # Confirm the two sections at the splice share the same tooth phase.
    before = slab(original, start - 0.3, start + 0.3)
    after = bd.Pos(-added, 0, 0) * slab(original, end - 0.3, end + 0.3)
    assert isclose((before & after).volume, before.volume, abs_tol=0.005)
    assert isclose(before.volume, after.volume, abs_tol=0.005)

    base = slab(original, -5, end + overlap)
    insert = bd.Pos(added, 0, 0) * slab(original, start - overlap, end + overlap)
    tip = bd.Pos(added, 0, 0) * slab(original, end - overlap, 60)
    result = base + insert + tip
    assert result.is_valid and len(result.solids()) == 1
    assert isclose(result.bounding_box().size.X, 61.0 + added, abs_tol=0.001)
    return result


@model
def extended_rack():
    original = next(part for part in leaves(step.read(SOURCE)) if part.label == "NAUO3")
    result = lengthen(original)
    mins = result.bounding_box().min
    result = bd.Pos(-mins.X, -mins.Y, -mins.Z) * result
    result.label = "Robonine rack, six extra teeth"
    return result


def named(shape, label, colour):
    shape.label = label
    shape.color = colour
    return shape


@model
def twin_rack_preview():
    parts = {p.label: p for p in leaves(step.read(SOURCE))}
    gear = parts["NAUO4"]
    rack = lengthen(parts["NAUO3"])
    side = bd.Rot(0, 90, 0)
    drive_z = 105
    rack_bottom = drive_z - rack.bounding_box().max.X
    bar_z = rack_bottom - 4
    top_z = 130
    beam_thickness = 6
    rod_bottom = 7
    rod_top = top_z + beam_thickness / 2 + 2
    top_cutters = []
    guide_y = -10
    guide_positions = (-45, 45)
    hardware = "#8f9eab"
    moving = "#2186ca"
    drive = "#dc8a25"
    pieces = []

    for name, x in (("Left", -62), ("Right", 62)):
        placement = bd.Pos(x, 0, drive_z) * side
        placed_rack = placement * rack
        bounds = placed_rack.bounding_box()
        # Clear the full tooth envelope throughout vertical travel.
        slot = bd.Pos(bounds.center().X, bounds.center().Y, top_z) * bd.Box(
            bounds.size.X + 0.6, bounds.size.Y + 0.6, beam_thickness + 2
        )
        top_cutters.append(slot)
        pieces.append(named(placed_rack, f"{name} extended rack", drive))
        pieces.append(named(placement * gear, f"{name} original pinion", drive))

    crossbar = bd.Pos(0, guide_y, bar_z) * bd.Box(134, 12, 8)
    for name, x in zip(("Left", "Right"), guide_positions):
        pocket = bd.Pos(x, guide_y, bar_z) * bd.Cylinder(4.8, 18)
        sleeve = bd.Pos(x, guide_y, bar_z) * (bd.Cylinder(4.7, 15) - bd.Cylinder(3.1, 15))
        crossbar -= pocket
        rod = bd.Pos(x, guide_y, (rod_top + rod_bottom) / 2) * bd.Cylinder(3, rod_top - rod_bottom)
        top_cutters.append(bd.Pos(x, guide_y, top_z) * bd.Cylinder(3.1, beam_thickness + 2))
        pieces.append(named(rod, f"{name} fixed guide rod", hardware))
        pieces.append(named(sleeve, f"{name} crossbar bushing", moving))
    pieces.append(named(crossbar, "Moving crossbar", moving))

    shaft = bd.Pos(-12, 0, drive_z) * side * bd.Cylinder(2.5, 150)
    pieces.append(named(shaft, "Shared shaft layout placeholder", hardware))
    for x, name in ((-74, "Left"), (74, "Right")):
        mount = bd.Pos(x, 0, drive_z) * (
            bd.Box(8, 18, 18) - side * bd.Cylinder(3, 10)
        )
        pieces.append(named(mount, f"{name} shaft support placeholder", hardware))

    for name, z in (("Base", 4), ("Top", top_z)):
        beam = bd.Pos(0, -10, z) * bd.Box(158, 34, beam_thickness)
        if name == "Top":
            for cutter in top_cutters:
                beam -= cutter
            assert beam.is_valid and len(beam.solids()) == 1
            assert all((beam & cutter).volume < 1e-6 for cutter in top_cutters)
        pieces.append(named(beam, f"{name} frame beam", "#55738b"))
    for name, x in (("Left", -76), ("Right", 76)):
        upright = bd.Pos(x, 10, 67) * bd.Box(6, 6, 120)
        pieces.append(named(upright, f"{name} frame upright", "#55738b"))

    servo_pos = bd.Pos(-83, 0, drive_z) * side
    for index in range(28, 36):
        servo_part = servo_pos * parts[f"NAUO{index}"]
        pieces.append(named(servo_part, f"STS3215 component {index - 27}", "#263a50"))

    return bd.Compound(children=pieces, label="Twin rack crossbar layout preview")


if __name__ == "__main__":
    if "--rack" in sys.argv[1:]:
        extended_rack()
    else:
        twin_rack_preview()
