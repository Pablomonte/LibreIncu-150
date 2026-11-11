"""Nominal 1:1 flat-pattern drawing for the air deflector.

The contour is deliberately nominal: bend allowance and bend radius must be
updated once the aluminium brake and tooling are known.
"""

from __future__ import annotations

import ezdxf

from libreincu_redesign import (
    DEFLECTOR_BENDS,
    DEFLECTOR_SEGMENTS,
    DEFLECTOR_TAB,
    DEFLECTOR_TOTAL_WIDTH,
    deflector_bend_positions,
    deflector_flat_pattern_points,
)


def gen_dxf():
    document = ezdxf.new("R2010")
    document.units = ezdxf.units.MM
    modelspace = document.modelspace()
    document.layers.add("CUT")
    document.layers.add("BEND", linetype="DASHED")
    document.layers.add("REFERENCE")

    modelspace.add_lwpolyline(
        deflector_flat_pattern_points(),
        close=True,
        dxfattribs={"layer": "CUT"},
    )

    total_length = sum(DEFLECTOR_SEGMENTS)
    for x in (DEFLECTOR_TAB, DEFLECTOR_TAB + 470.0):
        modelspace.add_line((x, 0), (x, total_length), dxfattribs={"layer": "BEND"})

    for y in deflector_bend_positions():
        modelspace.add_line((DEFLECTOR_TAB, y), (DEFLECTOR_TAB + 470.0, y), dxfattribs={"layer": "BEND"})

    modelspace.add_text(
        "DEFLECTOR ALUMINIO 0.5mm - ANCHO TOTAL 500mm - ANCHO LIBRE 470mm",
        dxfattribs={"layer": "REFERENCE", "height": 5.0},
    ).set_placement((0, -12))
    modelspace.add_text(
        f"PLANOS {DEFLECTOR_SEGMENTS[0]:g}/{DEFLECTOR_SEGMENTS[1]:g}/{DEFLECTOR_SEGMENTS[2]:g}mm - PLIEGUES {DEFLECTOR_BENDS[0]:g}/{DEFLECTOR_BENDS[1]:g}deg MISMO SENTIDO - {sum(DEFLECTOR_BENDS):g}deg TOTAL",
        dxfattribs={"layer": "REFERENCE", "height": 4.0},
    ).set_placement((0, -20))
    return {"document": document}


if __name__ == "__main__":
    gen_dxf()

