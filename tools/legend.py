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

    text(1.05, 3.75, "BOOT", angle=90)
    text(23, 36.1, "RUN")
    text(26, 6.45, "10k NTC")
    text(33.9, 10.55, "BAT+")
    text(38.1, 10.55, "BAT-")
    text(39.7, 21.4, "ON")
    text(40.35, 8.7, "OFF")
    text(16.45, 1.0, "USB")
    text(4.2, 27.05, "IMU")
    text(3.05, 30.25, "P")
    text(10.25, 36.4, "CUSTOM SWD")
    text(7.7, 46.35, "3V3")
    text(15.8, 41.8, "VTREF", angle=90)
    for j in range(4):
        y = 37.6 + 2.85 * j
        text(18.0, y, str(j + 1))
        shape([(22.36, y - 0.68), (22.36, y + 0.68)], k.F_SilkS, 0.16)
    for x, y in [
        (12.1, 17.85),
        (6.1, 16.15),
        (17.1, 12.65),
        (14.25, 28.1),
        (27.2, 21.15),
        (14.6, 11.5),
        (30, 30.3),
        (21.45, 9.9),
    ]:
        mark(x, y, 0.19)
    text(6.9, 65.4, "VELOCITY", 1.38, 0.82)
    text(6.9, 67.9, "FLEX 2350", 1.32, 0.82)
    text(6.9, 70.45, "REV 02")
    text(36.45, 61.75, "JRLS")
    text(37.5, 67.75, "RF")
    text(37.5, 70, "KEEP CLEAR", 1, 0.71)
    outline(0.5, 0.5, 42, 48.5, 1.5, k.User_1)
    outline(0.5, 59, 42, 14.35, 0.8, k.User_1)
    for y in [48, 49, 54, 59, 60, 73.4]:
        shape([(0, y), (43, y)], k.User_2, 0.1)
    text(21.5, 54, "STATIC BEND   R5 MIN", 1, 0.85, 0, k.User_2)
    text(21.5, 76.5, "ANTENNA   NO COPPER", 1, 0.85, 0, k.User_2)
