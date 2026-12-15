"""Front legend, fab boundaries and assembly orientation."""


def draw(k, b, xy, vec, mm, shape, outline):
    def text(x, y, caption, h=1, width=0.82, angle=0, layer=k.F_SilkS):
        t = k.PCB_TEXT(b)
        t.SetLayer(layer)
        t.SetText(caption)
        t.SetTextSize(vec(width * h, h))
        t.SetTextThickness(mm(max(0.15, h * 0.15)))
        t.SetTextAngle(k.EDA_ANGLE(angle, k.DEGREES_T))
        t.SetPosition(xy(x, y))
        b.Add(t)

    def mark(x, y, r=0.22):
        s = k.PCB_SHAPE(b)
        s.SetLayer(k.F_SilkS)
        s.SetShape(k.SHAPE_T_CIRCLE)
        s.SetCenter(xy(x, y))
        s.SetEnd(xy(x + r, y))
        s.SetFilled(True)
        s.SetWidth(0)
        b.Add(s)

    outline(0.3, 0.3, 17.7, 40.4, 1.2, k.User_1)
    outline(26.5, 0.3, 16.2, 34.05, 0.85, k.User_1)
    for x in (18, 22.25, 26.5):
        shape([(x, 0), (x, 41)], k.User_2, 0.08)
    text(21, 20.5, "STATIC BEND   R3 MIN", 1, 0.85, 90, k.User_2)
    text(34.5, 38, "ANTENNA   NO COPPER", 1, 0.75, 0, k.User_2)
    # Visible pin-one markers on the supported lands.
    for x, y in [
        (5.55, 15.8),
        (1.18, 11.25),
        (7.80, 5.65),
        (11.5, 7.65),
        (13.78, 1.65),
        (12.45, 5),
        (6.9, 26.24),
        (10.44, 10.13),
        (32.65, 5.25),
        (32.65, 1.33),
    ]:
        mark(x, y, 0.18)
    for x, sign in [(37.99, "+"), (40.99, "-")]:
        text(x, 4.65, sign, 1.25, 1)
    text(39.45, 6.05, "1S", 1)
    for i, tag in enumerate(("G", "+", "-", "V")):
        text(6.95 + 1.8 * i, 3.65, tag)
    for i, tag in enumerate("VOICDBGRP"):
        text(2.6 + 1.6 * i, 37.82, tag, 1, 0.70)
    for x in (6.9, 9.65, 12.4, 15.15):
        shape([(x - 0.65, 34.9), (x + 0.65, 34.9)], k.F_SilkS, 0.17)
    text(39.8, 15.0, "VF2350", 1.12, 0.79, 90)
    text(41.35, 15, "REV 4", 1, 0.82, 90)
    text(28.0, 14.4, "JRLS", 1, 0.8, 90)
