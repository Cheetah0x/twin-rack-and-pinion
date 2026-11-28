"""Extend a Robonine RB9.01.062.030 rack using repeated sections of its original teeth."""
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
TEETH_PER_SECTION = 7
EXTRA_SECTIONS = 2


def slab(shape, start, end):
    tool = bd.Pos(start, -30, -10) * bd.Box(
        end - start, 40, 20, align=(bd.Align.MIN,) * 3
    )
    return shape & tool


def lengthen(original):
    start = 19.35
    overlap = 0.025
    section_length = TEETH_PER_SECTION * PITCH
    added = EXTRA_SECTIONS * section_length
    end = start + section_length

    # Confirm the two sections at the splice share the same tooth phase.
    before = slab(original, start - 0.3, start + 0.3)
    after = bd.Pos(-section_length, 0, 0) * slab(original, end - 0.3, end + 0.3)
    assert isclose((before & after).volume, before.volume, abs_tol=0.005)
    assert isclose(before.volume, after.volume, abs_tol=0.005)

    base = slab(original, -5, end + overlap)
    section = slab(original, start - overlap, end + overlap)
    for index in range(1, EXTRA_SECTIONS + 1):
        base += bd.Pos(index * section_length, 0, 0) * section
    tip = bd.Pos(added, 0, 0) * slab(original, end - overlap, 60)
    result = base + tip
    assert result.is_valid and len(result.solids()) == 1
    assert isclose(result.bounding_box().size.X, 61.0 + added, abs_tol=0.001)
    return result


@model
def extended_rack():
    original = next(part for part in leaves(step.read(SOURCE)) if part.label == "NAUO3")
    result = lengthen(original)
    mins = result.bounding_box().min
    result = bd.Pos(-mins.X, -mins.Y, -mins.Z) * result
    result.label = "Robonine rack, fourteen extra teeth"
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
    # Lift by whole tooth pitches to preserve the imported mesh phase.
    rest_lift = 11 * PITCH
    bar_z += rest_lift
    top_face = top_z + beam_thickness / 2
    top_cutters = []
    shoulders = []
    moving_racks = []
    shaft_radius = 2.5
    shaft_length = 165
    shaft_right = 78
    shaft_left = shaft_right - shaft_length
    # A radial M3 tap pilot retains each trial hub on the round bar.
    pilot = bd.Rot(90, 0, 0) * bd.Cylinder(1.25, 8)
    hub = bd.Pos(0, 0, -5.45) * bd.Cylinder(5.5, 3.5)
    core = bd.Pos(0, 0, 0.2) * bd.Cylinder(3.2, 8)
    shaft_bore = bd.Cylinder(shaft_radius + 0.10, 24)
    pinion = (gear + core + hub) - shaft_bore - bd.Pos(0, 4, -5.45) * pilot
    assert pinion.is_valid and len(pinion.solids()) == 1
    guide_y = -10
    guide_positions = (-45, 45)
    hardware = "#8f9eab"
    moving = "#2186ca"
    drive = "#dc8a25"
    pieces = []

    for name, x in (("Left", -62), ("Right", 62)):
        placement = bd.Pos(x, 0, drive_z) * side
        placed_rack = bd.Pos(0, 0, rest_lift) * placement * rack
        bounds = placed_rack.bounding_box()
        # Teeth face the shaft (+Y). Give that face extra space through
        # the entire beam and flare both mouths for travel in either direction.
        side_gap, back_gap, tooth_gap = 0.6, 0.6, 2.0
        width = bounds.size.X + 2 * side_gap
        depth = bounds.size.Y + back_gap + tooth_gap
        cx, cy = bounds.center().X, bounds.center().Y
        slot_y = cy + (tooth_gap - back_gap) / 2
        sections = [
            bd.Pos(cx, slot_y, top_z + dz) * bd.Rectangle(width + flare, depth + flare)
            for dz, flare in ((-4, 4), (-2, 0), (2, 0), (4, 4))
        ]
        slot = bd.loft(sections, ruled=True)
        top_cutters.append(slot)
        # The shoulder overlaps the rack tip and bears on land outside the slot.
        shoulder = bd.Pos(cx, cy, top_face + 2) * bd.Box(width + 8, bounds.size.Y, 4)
        supported_rack = placed_rack + shoulder
        assert supported_rack.is_valid and len(supported_rack.solids()) == 1
        shoulders.append(shoulder)
        moving_racks.append(supported_rack)
        pieces.append(named(supported_rack, f"{name} rack with rest shoulder", drive))
        pieces.append(named(placement * pinion, f"{name} 5 mm shaft pinion", drive))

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

    shaft = bd.Pos((shaft_left + shaft_right) / 2, 0, drive_z) * side * bd.Cylinder(shaft_radius, shaft_length)
    pieces.append(named(shaft, "B&Q steel shaft D5 x 165 mm", hardware))
    for x, name in ((-74, "Left"), (74, "Right")):
        mount = bd.Pos(x, 0, drive_z) * (
            bd.Box(8, 18, 18) - side * bd.Cylinder(shaft_radius + 0.15, 10)
        )
        pieces.append(named(mount, f"{name} plain shaft support", hardware))

    for name, z in (("Base", 4), ("Top", top_z)):
        beam = bd.Pos(0, -10, z) * bd.Box(158, 34, beam_thickness)
        if name == "Top":
            for cutter in top_cutters:
                beam -= cutter
            assert beam.is_valid and len(beam.solids()) == 1
            assert all((beam & cutter).volume < 1e-6 for cutter in top_cutters)
            for moving_rack in moving_racks:
                for lift in (0, 1, 10, 25, 45):
                    assert (beam & (bd.Pos(0, 0, lift) * moving_rack)).volume < 1e-6
            for shoulder in shoulders:
                assert (beam & shoulder).volume < 1e-6
                assert (beam & (bd.Pos(0, 0, -0.05) * shoulder)).volume > 1
        pieces.append(named(beam, f"{name} frame beam", "#55738b"))
    for name, x in (("Left", -76), ("Right", 76)):
        upright = bd.Pos(x, 10, 67) * bd.Box(6, 6, 120)
        pieces.append(named(upright, f"{name} frame upright", "#55738b"))

    # Local Z zero is the imported servo horn face. Reuse the measured
    # Robonine flange hole pattern and leave a cavity for its centre screw.
    horn_face = -94
    flange = bd.Pos(0, 0, 1.5) * bd.Cylinder(10, 3)
    boss = bd.Pos(0, 0, 8.7) * bd.Cylinder(5, 11.6)
    adapter = flange + boss
    for x, y in ((6.98, 0.5), (-0.5, 6.98), (-6.98, -0.5), (0.5, -6.98)):
        adapter -= bd.Pos(x, y, 1.5) * bd.Cylinder(1.4, 4)
    adapter -= bd.Pos(0, 0, 2) * bd.Cylinder(3.2, 5)
    adapter -= bd.Pos(0, 0, 8) * bd.Cylinder(shaft_radius + 0.10, 16)
    adapter -= bd.Pos(0, 4, 11) * pilot
    assert adapter.is_valid and len(adapter.solids()) == 1
    pieces.append(named(bd.Pos(horn_face, 0, drive_z) * side * adapter, "Horn to 5 mm shaft adapter", drive))
    servo_pos = bd.Pos(horn_face + 3.8, 0, drive_z) * side
    for index in range(28, 36):
        servo_part = servo_pos * parts[f"NAUO{index}"]
        pieces.append(named(servo_part, f"STS3215 component {index - 27}", "#263a50"))

    return bd.Compound(children=pieces, label="Twin rack crossbar layout preview")


if __name__ == "__main__":
    if "--rack" in sys.argv[1:]:
        extended_rack()
    else:
        twin_rack_preview()
