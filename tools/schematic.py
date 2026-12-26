"""Generate the single-sheet KiCad 9 drawing and project-local VF symbol library."""

import argparse
import json
import re
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5

if not __debug__:
    raise SystemExit("Run with Python assertions enabled (remove -O or PYTHONOPTIMIZE)")

ROOT = Path(__file__).resolve().parents[1]
PROJECT = "velocity-flex-v2"
PARTS = json.loads((ROOT / "design.json").read_text())
LIB = []
DRAWING = []
PLACED = set()
ENDS: dict[tuple[int, int], tuple[str, str, int]] = {}
STROKE = "(stroke (width 0.254) (type default))"
TYPES = dict(
    b="bidirectional",
    i="input",
    o="output",
    p="passive",
    v="power_in",
    w="power_out",
    d="open_collector",
    n="no_connect",
    t="tri_state",
)


def uid(key):
    return str(uuid5(NAMESPACE_URL, f"{PROJECT}/{key}"))


def q(value):
    return json.dumps(value, ensure_ascii=False)


def xy(x, y):
    # Layout coordinates are multiples of 50 mil. Symbol Y runs upwards.
    return f"{round(x * 1.27, 4):g} {round(y * 1.27, 4):g}"


def effects(size=1.016, justify="", hidden=False, bold=False):
    weight = "(bold yes)" if bold else ""
    alignment = f"(justify {justify})" if justify else ""
    hide = "(hide yes)" if hidden else ""
    return f"(effects (font (size {size} {size}) {weight}) {alignment} {hide})"


DATASHEETS = {
    "U1": "https://datasheets.raspberrypi.com/rp2350/rp2350-datasheet.pdf",
    "U2": "https://www.ti.com/lit/ds/symlink/tps63021.pdf",
    "U4": "https://www.espressif.com/sites/default/files/documentation/esp32-c3-mini-1_datasheet_en.pdf",
    "U5": "https://www.st.com/resource/en/datasheet/lsm6dso32x.pdf",
    "U6": "https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmp581-ds004.pdf",
    "Q1": "https://datasheet.lcsc.com/datasheet/pdf/fee353dd1e9e0bc90b295f14f381aa4c.pdf",
    "Q2": "https://datasheet.lcsc.com/datasheet/pdf/130876b936da464599428c58fd8de8f6.pdf",
    "U3": "https://datasheet.lcsc.com/datasheet/pdf/d009d960f1daec6149edaa35b7dae856.pdf",
    "L1": "https://datasheet.lcsc.com/datasheet/pdf/0ca6a1bbc70fd13a89f7695ff7dd8558.pdf",
    "L2": "https://www.coilcraft.com/getmedia/76c9c081-4945-4c85-9129-9356e1ad6734/xgl4020.pdf",
    "Y1": "https://datasheet.lcsc.com/datasheet/pdf/d5520a242c89eeaef42f6496027f72da.pdf",
    **{
        ref: "https://datasheet.lcsc.com/datasheet/pdf/a38fdf34ad98d829821e945a5e7b13ef.pdf"
        for ref in ("D1", "D2")
    },
    "D3": "https://datasheet.lcsc.com/datasheet/pdf/4572707352269a9bd0509d56cc414297.pdf",
    "U8": "https://www.ti.com/lit/ds/symlink/tmux1101.pdf",
}


def fields(ref, part, x, y, top, library=False):
    prefix = re.sub(r"\d+$", "", ref)
    values = [
        ("Reference", prefix if library else ref),
        ("Value", part["value"]),
        ("Footprint", "" if ref.startswith("#") else f"VF:{ref}"),
        ("Datasheet", DATASHEETS.get(ref, "")),
        ("Description", part["mpn"] or "Power source declaration"),
        ("MPN", part["mpn"]),
    ]
    result = []
    for index, (key, value) in enumerate(values):
        dy = top - 3.7 + 1.8 * index if index < 2 else 0
        pos = xy(x, y - dy if library else y + dy)
        style = effects(
            1.143 if index == 0 else 1.016,
            hidden=index >= 2 or (index == 0 and prefix == "#FLG"),
            bold=index == 0,
        )
        result.append(f'(property "{key}" {q(value)} (at {pos} 0) {style})')
    return "\n".join(result)


def rect(x1, y1, x2, y2, fill="background"):
    return f"(rectangle (start {xy(x1, y1)}) (end {xy(x2, y2)}) {STROKE} (fill (type {fill})))"


def line(*points, fill="none"):
    vertices = " ".join(f"(xy {xy(*point)})" for point in points)
    return f"(polyline (pts {vertices}) {STROKE} (fill (type {fill})))"


def label(key, net, x, y, side):
    angle, justify = (180, "right") if side < 0 else (0, "left")
    DRAWING.append(f"""(global_label {q(net)} (shape bidirectional)
        (at {xy(x, y)} {angle}) {effects(1.016, justify)}
        (uuid "{uid(key + "/label")}"))""")


def wire(key, x, y, end_x, end_y):
    DRAWING.append(f"""(wire (pts (xy {xy(x, y)}) (xy {xy(end_x, end_y)}))
        (stroke (width 0) (type default)) (uuid "{uid(key + "/wire")}"))""")


def connect():
    # Wire each LED directly to its own cathode resistor.
    for i in range(4):
        row = 230 + 12 * i
        key, net, _ = ENDS.pop((45, row))
        _, cathode, _ = ENDS.pop((84, row))
        assert cathode == net
        wire(key + "/cathode", 45, row, 60, row)
        wire(key + "/return", 60, row, 84, row)
        wire(key + "/tap", 60, row, 60, row - 3)
        DRAWING.append(
            f'(junction (at {xy(60, row)}) (diameter 0) (color 0 0 0 0) (uuid "{uid(key + "/dot")}"))'
        )
        label(key, net, 60, row - 3, 1)
    # Join adjacent pins on the same net, including the 14-grid bypass banks.
    while ENDS:
        x, y = min(ENDS)
        key, net, side = ENDS.pop((x, y))
        pitch = 14 if 228 < x < 455 and 230 <= y <= 258 else 2
        last = y
        while (x, last + pitch) in ENDS and ENDS[x, last + pitch][1:] == (net, side):
            next_key = ENDS.pop((x, last + pitch))[0]
            wire(next_key + "/link", x, last, x, last + pitch)
            if last != y:
                DRAWING.append(
                    f'(junction (at {xy(x, last)}) (diameter 0) (color 0 0 0 0) (uuid "{uid(next_key + "/junction")}"))'
                )
            last += pitch
        label(key, net, x, y, side)


def place(ref, x, y, top, graphics, terminals, hide=False):
    """Each terminal is (number, name, electrical type, dx, dy, side, length)."""
    assert ref not in PLACED, ref
    PLACED.add(ref)
    part = PARTS[ref]
    pads = part["pins"]
    assert sorted(pads) == sorted(str(t[0]) for t in terminals), ref
    flag = ref.startswith("#")
    physical = "(in_bom no) (on_board no)" if flag else "(in_bom yes) (on_board yes)"
    if ref.startswith("J"):
        physical = "(in_bom no) (on_board yes)"
    pins, instances = [], []
    for number, name, kind, dx, dy, side, length in terminals:
        num = str(number)
        key = f"{ref}/{num}"
        angle = 0 if side < 0 else 180
        pins.append(f"""(pin {TYPES[kind]} line (at {xy(dx, -dy)} {angle})
            (length {length * 1.27:g}) (name {q(name)} {effects()})
            (number {q(num)} {effects(0.889)}))""")
        instances.append(f'(pin {q(num)} (uuid "{uid(key)}"))')
        px, py = x + dx, y + dy
        net = pads[num]
        if net is None:
            DRAWING.append(
                f'(no_connect (at {xy(px, py)}) (uuid "{uid(key + "/nc")}"))'
            )
        else:
            end = px + side * 2
            wire(key, px, py, end, py)
            assert (end, py) not in ENDS
            ENDS[end, py] = key, net, side
    visibility = (
        "(pin_numbers (hide yes)) (pin_names (hide yes))"
        if hide
        else "(pin_names (offset 0.762))"
    )
    name = ref.replace("#", "")
    body = f"""{visibility} (exclude_from_sim no) {physical}
        {fields(ref, part, 0, 0, top, True)}
        (symbol "{name}_0_1" {graphics})
        (symbol "{name}_1_1" {" ".join(pins)})"""
    LIB.append((name, body))
    DRAWING.append(f"""(symbol (lib_id "VF:{name}") (at {xy(x, y)} 0) (unit 1)
        (exclude_from_sim no) {physical} (dnp no) (uuid "{uid(ref)}")
        {fields(ref, part, x, y, top)}
        {" ".join(instances)}
        (instances (project "{PROJECT}" (path "/{uid("sheet")}" (reference "{ref}") (unit 1)))))""")


def block(ref, x, y, width, spec, left, right):
    """Pin definitions in package order. A dash leaves space between functions."""
    names = dict(enumerate(spec.split(), 1))
    rows = [left.split(), right.split()]
    height = max(map(len, rows))
    pins = []
    for side, numbers in zip((-1, 1), rows):
        for row, num in enumerate(numbers):
            if num == "-":
                continue
            token = names[int(num)]
            pins.append(
                (
                    num,
                    token[1:],
                    token[0],
                    side * (width + 3),
                    2 * row - height + 1,
                    side,
                    3,
                )
            )
    place(ref, x, y, -height - 1, rect(-width, height + 1, width, -height - 1), pins)


# RP2350 datasheet, section 1.2.1.1, QFN-60 including exposed ground pad.
def processor(ref, x, y):
    block(
        ref,
        x,
        y,
        15,
        """
        vIOVDD bGPIO0 bGPIO1 bGPIO2 bGPIO3 vDVDD bGPIO4 bGPIO5 bGPIO6 bGPIO7
        vIOVDD bGPIO8 bGPIO9 bGPIO10 bGPIO11 bGPIO12 bGPIO13 bGPIO14 bGPIO15 vIOVDD
        iXIN oXOUT vDVDD iSWCLK bSWDIO iRUN bGPIO16 bGPIO17 bGPIO18 vIOVDD
        bGPIO19 bGPIO20 bGPIO21 bGPIO22 bGPIO23 bGPIO24 bGPIO25 vIOVDD vDVDD
        bGPIO26/ADC0 bGPIO27/ADC1 bGPIO28/ADC2 bGPIO29/ADC3 vADC_AVDD vIOVDD
        vVREG_AVDD vVREG_PGND wVREG_LX vVREG_VIN iVREG_FB bUSB_DM bUSB_DP
        vUSB_OTP_VDD vQSPI_IOVDD bQSPI_SD3 oQSPI_SCLK bQSPI_SD0 bQSPI_SD2 bQSPI_SD1 oQSPI_SS
        vGND""",
        "1 11 20 30 38 45 54 53 44 - 6 23 39 - 46 49 48 50 47 61 - 21 22 - 26 24 25 - 52 51 - 60 56 57 59 58 55",
        "2 3 4 5 7 8 9 10 - 12 13 14 15 16 17 18 19 - 27 28 29 31 32 33 34 35 36 37 - 40 41 42 43",
    )


def passive(ref, x, y):
    kind = re.match("[A-Z]+", ref).group()
    if kind == "C":
        art = line((-0.35, -1.25), (-0.35, 1.25)) + line((0.35, -1.25), (0.35, 1.25))
        half = 0.35
    elif kind == "R":
        art, half = rect(-2, 0.75, 2, -0.75, "none"), 2
    elif kind == "L":
        art = "".join(
            f"""(arc (start {xy(i, 0)}) (mid {xy(i + 0.5, 0.5)}) (end {xy(i + 1, 0)})
                       {STROKE} (fill (type none)))"""
            for i in range(-2, 2)
        )
        half = 2
    elif kind == "FB":
        art, half = (
            rect(-1.5, 0.65, 1.5, -0.65, "none") + line((-1, -1.1), (1, 1.1)),
            1.5,
        )
    else:
        raise ValueError(ref)
    # Align all 3V3 capacitor pins and put LED cathode resistors on the return side.
    reverse = (kind == "C" and PARTS[ref]["pins"]["1"] == "GND") or ref in (
        "R11",
        "R12",
        "R13",
        "R14",
    )
    a, b = (2, 1) if reverse else (1, 2)
    place(
        ref,
        x,
        y,
        -0.4,
        art,
        [(a, "~", "p", -4, 0, -1, 4 - half), (b, "~", "p", 4, 0, 1, 4 - half)],
        True,
    )


def power_flag(index, net, x, y):
    ref = f"#FLG{index:03}"
    PARTS[ref] = dict(value="PWR_FLAG", mpn="", pins={"1": net})
    art = line((0, 0), (-1.6, 0.8), (0, 1.6), (1.6, 0.8), (0, 0))
    place(ref, x, y, -1, art, [(1, "pwr", "w", 0, 0, 1, 0)], True)


def note(x, y, text, size=1.27, bold=False):
    DRAWING.append(f"""(text {q(text)} (exclude_from_sim no) (at {xy(x, y)} 0)
        {effects(size, "left", bold=bold)} (uuid "{uid(f"note/{x}/{y}")}"))""")


def panel(x, y, w, h, title):
    for i, end in enumerate((y + h, y + 6)):
        DRAWING.append(f"""(rectangle (start {xy(x, y)}) (end {xy(x + w, end)})
            (stroke (width 0.18) (type default) (color 60 87 104 1))
            (fill (type none)) (uuid "{uid(f"panel/{x}/{y}/{i}")}"))""")
    note(x + 2, y + 3, title, 1.65, True)


def write():
    assert PLACED == set(PARTS), set(PARTS) ^ PLACED
    (ROOT / "sym-lib-table").write_text(
        "(sym_lib_table\n  (version 7)\n"
        '  (lib (name "VF")(type "KiCad")(uri "${KIPRJMOD}/VF.kicad_sym")'
        '(options "")(descr "VELOCITY FLEX 2350 v4"))\n)\n'
    )
    symbols = "\n".join(f'(symbol "{name}" {body})' for name, body in LIB)
    (ROOT / "VF.kicad_sym").write_text(f"""(kicad_symbol_lib (version 20241209)
    (generator "vf_schematic")
    {symbols}
)
""")
    cache = "\n".join(f'(symbol "VF:{name}" {body})' for name, body in LIB)
    drawing = "\n".join(DRAWING)
    (ROOT / f"{PROJECT}.kicad_sch").write_text(f"""(kicad_sch (version 20250114)
    (generator "vf_schematic") (uuid "{uid("sheet")}") (paper "A2")
    (title_block (title "VELOCITY FLEX 2350") (rev "4")
        (comment 1 "Passive instrumentation data logger"))
    (lib_symbols {cache})
    {drawing}
    (sheet_instances (path "/" (page "1")))
    (embedded_fonts no)
)
""")


def cluster(x, y, refs, pitch=9):
    for i, ref in enumerate(refs.split()):
        passive(ref, x, y + i * pitch)


def led(ref, x, y):
    art = line((-1, 1), (-1, -1)) + line((-1, 0), (1, 1), (1, -1), (-1, 0))
    for i in (-0.7, 0.3):
        art += line((i, -1.1), (i - 0.9, -2), (i - 0.4, -1.9))
    place(
        ref,
        x,
        y,
        -0.3,
        art,
        [(1, "K", "p", -4, 0, -1, 3), (2, "A", "p", 4, 0, 1, 3)],
        True,
    )


def mosfet(ref, x, y):
    art = line((-2, -2), (-2, 2)) + line((-1, 2), (2, 2)) + line((-1, -2), (2, -2))
    art += line((-1, 0), (1, 0), (1, -2)) + line(
        (0, 0.4), (-0.9, 0), (0, -0.4), (0, 0.4), fill="outline"
    )
    for i in (-2, 0, 2):
        art += line((-1, i - 0.65), (-1, i + 0.65))
    place(
        ref,
        x,
        y,
        -2.5,
        art,
        [
            (1, "G", "i", -5, 0, -1, 3),
            (2, "S", "p", 5, 2, 1, 3),
            (3, "D", "p", 5, -2, 1, 3),
        ],
        True,
    )


def layout():
    note(13, 16, "VELOCITY FLEX   /   2350", 3.8, True)
    note(101, 16, "PASSIVE INSTRUMENTATION DATA LOGGER     /     REV 4", 1.65, True)
    note(
        344,
        16,
        "Global labels connect across all sections.    X = unconnected pin.",
        1.27,
    )

    panel(12, 24, 105, 99, "01    /    RP2350A     •     Processor and core supply")
    processor("U1", 49, 78)
    cluster(97, 40, "R5 C9 L1 C7 C10 C8 C11 C20", 10)
    panel(120, 24, 105, 99, "02    /    Quad SPI flash, clock and reset")
    block(
        "U3",
        150,
        45,
        7,
        "i~{CS} bDO/IO1 b~{WP}/IO2 vGND bDI/IO0 iCLK b~{HOLD}/IO3 vVCC",
        "8 4 - 1 6",
        "5 2 3 7",
    )
    cluster(202, 41, "C2 R4 R6")
    note(130, 71, "J3.6 BOOT and J3.8 RUN short to J3.7 ground.")
    cluster(202, 72, "R3 C39")
    crystal = (
        rect(-0.65, 1.4, 0.65, -1.4, "none")
        + line((-1.2, -1.6), (-1.2, 1.6))
        + line((1.2, -1.6), (1.2, 1.6))
    )
    crystal += line((-1.8, -2), (-1.8, -3), (1.8, -3), (1.8, -2))
    place(
        "Y1",
        150,
        97,
        -1.5,
        crystal,
        [
            (1, "X1", "p", -5, 0, -1, 3.8),
            (3, "X2", "p", 5, 0, 1, 3.8),
            (2, "CASE", "p", -5, 3, -1, 3.2),
            (4, "CASE", "p", 5, 3, 1, 3.2),
        ],
        True,
    )
    cluster(202, 93, "C3 C4 R2")
    note(130, 114, "BOOT holds QSPI_SS low through R6 during reset.")
    panel(228, 24, 109, 99, "03    /    Wireless module     •     UART and boot straps")
    block(
        "U4",
        260,
        69,
        9,
        """
        vGND vGND v3V3 nNC bIO2 bIO3 nNC iEN nNC nNC vGND bIO0 bIO1 vGND nNC
        bIO10 nNC bIO4 bIO5 bIO6 bIO7 bIO8 bIO9 nNC nNC bIO18 bIO19 nNC nNC
        iRXD0 oTXD0 nNC nNC nNC nNC """
        + "vGND " * 18,
        "3 - 8 5 22 23 - 30 31 - 12 13 6 18 19 20 21 16 26 27 - 4 7 9 10 15 17",
        "1 2 11 14 36 37 38 39 40 41 42 43 44 45 46 47 48 49 50 51 52 53 - 24 25 28 29 32 33 34 35",
    )
    cluster(314, 41, "R32 R33 C28 R34 R35 R36 C27 C26 C40", 9)
    note(236, 112, "UART names refer to the module.")
    note(236, 116, "GPIO16 → RXD0     /     GPIO17 ← TXD0")
    panel(340, 24, 115, 99, "04    /    Motion and pressure sensors")
    block(
        "U5",
        376,
        47,
        8,
        """
        tSDO/SA0 iSDx iSCx oINT1 vVDDIO vGND vGND vVDD bINT2 nNC nNC i~{CS} iSPC bSDI""",
        "8 5 6 7 - 2 3",
        "12 13 14 1 - 4 9 10 11",
    )
    cluster(433, 41, "R17 C21 C22")
    block(
        "U6",
        376,
        82,
        8,
        "vVDDIO iSCK vVSS bSDI iSDO iCSB oINT vVSS vVSS vVDD",
        "10 1 3 8 9",
        "2 4 5 6 7",
    )
    cluster(433, 76, "R21 R22 C24 C25", 8)
    note(350, 108, "U5    /    SPI0     •     ±32 g accelerometer and gyroscope")
    note(350, 114, "U6    /    I²C1     •     SDO low selects address 0x46")

    panel(12, 126, 105, 84, "05    /    Self-powered USB service pads")
    block("J1", 39, 155, 6, "pGND pD+ pD- pVBUS", "1 4", "2 3")
    # Individual clamps prevent the data pull-up from feeding the VBUS detector.
    for i, ref in enumerate(("D1", "D2", "D3")):
        art = line((-1.5, 1), (-1, 1), (-1, -1), (-0.5, -1))
        art += line((-1, 0), (1, 1), (1, -1), (-1, 0))
        place(
            ref,
            39,
            171 + 11 * i,
            -0.4,
            art,
            [(1, "K", "p", -4, 0, -1, 3), (2, "A", "p", 4, 0, 1, 3)],
            True,
        )
    cluster(91, 143, "R7 R8 R41", 12)
    mosfet("Q2", 91, 198)
    cluster(25, 204, "R45")
    cluster(57, 204, "R46")

    panel(120, 126, 105, 84, "06    /    External protected 1S battery")
    block("J2", 150, 154, 5, "pBAT+ pBAT-", "1", "2")
    block("Q1", 199, 154, 5, "iG pS pD", "1 3", "2")
    note(128, 172, "J2.1 positive, J2.2 ground. Switch and charge externally.")
    note(128, 182, "Q1 P-channel drain to cell, source to protected VBAT.")
    note(128, 192, "J1 VBUS provides USB presence sensing only.")
    note(128, 202, "Do not connect USB voltage to the battery pads.")

    panel(228, 126, 109, 84, "07    /    3.3 V buck-boost supply")
    block(
        "U2",
        260,
        153,
        8,
        """
        wVINA vGND iFB wVOUT pVOUT pL2 pL2 pL1 pL1 vVIN vVIN iEN iPS/SYNC dPG vPGND""",
        "10 11 1 - 12 13 - 2 15",
        "4 5 3 14 - 8 9 6 7",
    )
    cluster(318, 142, "C29 C30 C34 C31 C32 C33", 10)
    cluster(260, 174, "L2")
    note(238, 190, "Fixed output. Sense at C31.")
    panel(340, 126, 115, 84, "08    /    Battery monitor and service port")
    block("U8", 373, 149, 6, "pD pS vGND iSEL vVDD", "5 4 3", "2 1")
    cluster(433, 142, "R37 R38 R39 R40 C37 C38", 11)
    block(
        "J3",
        373,
        181,
        7,
        "pVTREF pTX pRX pSWCLK pSWDIO pBOOT pGND pRUN pGPIO25",
        "1 2 3 4 5",
        "6 7 8 9",
    )
    note(348, 198, "GP13 high enables VBAT/3 on GP26. Disable ADC pulls.")
    note(348, 204, "UART signals are named from the processor.")

    panel(12, 213, 105, 60, "09    /    Status indicators")
    for i in range(4):
        passive(f"R{11 + i}", 39, 230 + i * 12)
        led(f"LED{1 + i}", 90, 230 + i * 12)

    panel(120, 213, 105, 60, "10    /    Installation")
    note(127, 231, "Form once across the 8.5 mm flex strip.")
    note(127, 240, "Inside bend radius 3 mm minimum. Parts face in.")
    note(127, 249, "Leave both stiffened areas and antenna flat.")
    note(127, 258, "Secure battery and wires separately.")

    panel(228, 213, 227, 60, "11    /    Supply bypass capacitors")
    for x, refs in zip(
        (257, 313, 369, 425), ("C5 C6 C12", "C13 C14 C15", "C16 C17 C18", "C19 C23")
    ):
        cluster(x, 230, refs, 14)
    panel(12, 276, 289, 36, "12    /    Power sources and filtered rails")
    for index, (net, description) in enumerate(
        (
            ("VBUS", "USB detect at J1"),
            ("VBAT", "After Q1"),
            ("GND", "Common return"),
            ("1V1", "Core supply after L1"),
            ("VREG_AVDD", "Analog supply after R5"),
        ),
        1,
    ):
        x = 40 + 57 * (index - 1)
        power_flag(index, net, x, 295)
        note(x - 10, 304, description)


def check(cli):
    """Validate KiCad's resolved graph, including isolated pins and footprint links."""
    schematic = ROOT / f"{PROJECT}.kicad_sch"
    reports = ROOT / "reports"
    reports.mkdir(exist_ok=True)

    def run(*args):
        subprocess.run([cli, "sch", *args, schematic], check=True)

    run("erc", "--severity-all", "--exit-code-violations", "-o", reports / "erc.rpt")
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp) / "netlist.xml"
        run("export", "netlist", "--format", "kicadxml", "-o", path)
        xml = ET.parse(path)
    physical = {ref: part for ref, part in PARTS.items() if not ref.startswith("#")}
    components = {c.get("ref"): c for c in xml.findall("./components/comp")}
    assert physical.keys() == components.keys(), physical.keys() ^ components.keys()
    for ref, part in physical.items():
        component = components[ref]
        assert component.findtext("footprint") == f"VF:{ref}", ref
        assert component.findtext("value") == part["value"], ref
        assert component.findtext("./fields/field[@name='MPN']") == part["mpn"], ref
        footprint = (ROOT / "VF.pretty" / f"{ref}.kicad_mod").read_text()
        pads = set(re.findall(r'\(pad\s+"([^"]+)"', footprint))
        assert pads == set(part["pins"]), (ref, pads ^ set(part["pins"]))
    expected = {
        (ref, pad): name
        for ref, part in physical.items()
        for pad, name in part["pins"].items()
    }
    actual = {}
    for net in xml.findall("./nets/net"):
        name = net.get("name")
        if name.startswith("unconnected-"):
            assert len(net) == 1 and "no_connect" in net[0].get("pintype"), name
            name = None
        for pin in net.findall("node"):
            key = pin.get("ref"), pin.get("pin")
            assert key not in actual, key
            actual[key] = name
    assert actual == expected, actual.items() ^ expected.items()
    print(
        f"Verified {len(physical)} parts, {len(actual)} pins, "
        f"{len(set(actual.values()) - {None})} named nets and "
        f"{list(actual.values()).count(None)} individual NCs."
    )
    (ROOT / "docs").mkdir(exist_ok=True)
    run("export", "pdf", "-o", ROOT / "docs" / f"{PROJECT}-schematic.pdf")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check", action="store_true", help="run ERC, compare netlist and export PDF"
    )
    parser.add_argument("--cli", default="kicad-cli", help="KiCad 9 CLI executable")
    args = parser.parse_args()
    layout()
    connect()
    write()
    if args.check:
        check(args.cli)
