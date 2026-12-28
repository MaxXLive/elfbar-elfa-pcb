"""Schematic of the Elfa charger board (TY6000-RD23152 V1.1), rendered to PNG and SVG.

Colours: black = measured, or from datasheet or photo, orange = assumed, still to be measured.
Usage: python schematic.py   (needs: pip install schemdraw matplotlib)
"""
from pathlib import Path

import schemdraw
import schemdraw.elements as elm

OUT = Path(__file__).parent
OK, TODO = "black", "#d9730d"
RED, BLUE, YEL = "#c62828", "#1565c0", "#b58900"

YP, YG = 8.0, 0.0  # y of the B+ rail, y of the P- rail

with schemdraw.Drawing(show=False) as d:
    d.config(fontsize=11, unit=2, lw=1.6)

    def wire(*pts, color=OK, ls="-"):
        for a, b in zip(pts, pts[1:]):
            d.add(elm.Line().at(a).to(b).color(color).linestyle(ls))

    def dot(p, color=OK):
        d.add(elm.Dot().at(p).color(color))

    def text(p, s, color=OK, size=10, align="center"):
        d.add(elm.Label().at(p).label(s, fontsize=size, halign=align, color=color))

    def gnd(p, color=OK):
        d.add(elm.Ground().at(p).color(color))

    # USB-C
    usb = d.add(elm.Ic(size=(2.2, 4.4), pins=[
        elm.IcPin("VBUS", side="right", pos=0.88, anchorname="vbus"),
        elm.IcPin("CC1", side="right", pos=0.62, anchorname="cc1"),
        elm.IcPin("CC2", side="right", pos=0.38, anchorname="cc2"),
        elm.IcPin("GND", side="right", pos=0.12, anchorname="gnd"),
    ]).at((0, 4.2)).anchor("center").right().label("USB-C", "top"))
    for pin, x, name in ((usb.cc1, 4.0, "R3"), (usb.cc2, 2.5, "R4")):
        wire(pin, (x, pin[1]), color=TODO)
        d.add(elm.Resistor().at((x, pin[1])).to((x, pin[1] - 1.9)).color(TODO))
        gnd((x, pin[1] - 1.9), TODO)
        text((x + 0.3, pin[1] - 0.95), f"{name}\n5.1k?", TODO, 9, "left")
    wire(usb.gnd, (1.8, usb.gnd[1]), (1.8, 1.7))
    gnd((1.8, 1.7))

    # Charger IC
    chg = d.add(elm.Ic(size=(3.2, 3.6), pins=[
        elm.IcPin("VIN", pin="4", side="left", pos=0.8, anchorname="vin"),
        elm.IcPin("ISET", pin="5", side="left", pos=0.2, anchorname="iset"),
        elm.IcPin("BAT", pin="3", side="right", pos=0.8, anchorname="bat"),
        elm.IcPin("CHRG", pin="1", side="right", pos=0.2, anchorname="chrg"),
        elm.IcPin("GND", pin="2", side="bottom", anchorname="gnd"),
    ]).at((9.2, 4.9)).anchor("center").right().label("LP4068 charger 4.2 V", "top"))
    vy = usb.vbus[1]
    d.add(elm.Resistor().at(usb.vbus).to((5.6, vy)).color(TODO).label("\"0\" = 0 Ω?", color=TODO, fontsize=9))
    wire((5.6, vy), (6.4, vy), (6.4, chg.vin[1]), chg.vin, color=TODO)
    dot((6.0, vy), TODO)
    d.add(elm.Capacitor().at((6.0, vy)).to((6.0, vy - 1.5)).color(TODO))
    gnd((6.0, vy - 1.5), TODO)
    text((5.7, vy - 0.45), "C?", TODO, 9, "right")
    wire(chg.iset, (6.7, chg.iset[1]), color=OK)
    d.add(elm.Resistor().at((6.7, chg.iset[1])).to((6.7, chg.iset[1] - 1.9)))
    gnd((6.7, chg.iset[1] - 1.9))
    text((6.3, chg.iset[1] - 1.25), "R_ISET = 3.6k\n0.47 A", OK, 9, "right")
    wire(chg.gnd, (chg.gnd[0], 1.7))
    gnd((chg.gnd[0], 1.7))

    # LED section
    led = d.add(elm.Ic(size=(3.0, 2.0), pins=[
        elm.IcPin(" ", side="left", anchorname="chrg"),
        elm.IcPin(" ", side="right", anchorname="sig"),
    ]).at((14.0, 3.9)).anchor("center").right().color(TODO))
    text(led.center, "D1-D3, Q1\nR1, R2\n(not traced yet)", TODO, 9)
    wire(chg.chrg, (11.6, chg.chrg[1]), (11.6, led.chrg[1]), led.chrg, color=TODO, ls="--")
    text((12.0, chg.chrg[1] + 0.25), "?", TODO, 11)

    # B+ rail, pads 1 and 2
    wire(chg.bat, (11.6, chg.bat[1]), (11.6, YP), (20.2, YP), color=RED)
    text((14.0, YP + 0.35), "B+  (pads 1 and 2, red)", RED)

    # Protection IC in the negative line
    prot = d.add(elm.Ic(size=(3.4, 2.0), pins=[
        elm.IcPin("P-/VM", side="left", anchorname="vm"),
        elm.IcPin("B-/GND", side="right", anchorname="bm"),
        elm.IcPin("VDD", side="top", anchorname="vdd"),
    ]).at((14.0, YG)).anchor("center").right().label("CM1128-AAS (marking 28AA): protection, off at 2.4 V, on at 3.0 V (pins assumed)", "bottom"))
    gnd((9.2, YG))
    wire((9.2, YG), prot.vm)
    text((10.3, YG + 0.35), "P-", OK, 11)
    wire(prot.vdd, (14.0, 2.0), (17.0, 2.0), color=TODO)
    d.add(elm.Resistor().at((17.0, 2.0)).to((17.0, 4.6)).color(TODO))
    wire((17.0, 4.6), (17.0, YP), color=TODO)
    dot((17.0, YP), TODO)
    text((17.5, 3.3), "R?", TODO, 9, "left")

    # Cell
    wire((20.2, YP), (20.2, 5.4), color=RED)
    d.add(elm.BatteryCell().at((20.2, 5.4)).to((20.2, 3.0)))
    wire((20.2, 3.0), (20.2, YG), prot.bm)
    text((20.9, 4.2), "13350\n3.7 V\n500 mAh", OK, 10, "left")
    text((18.3, YG + 0.35), "B-  (pad 6, black)", OK, 9)
    dot((20.2, YP), RED)

    # Sensor and coil
    sen = d.add(elm.Ic(size=(3.2, 4.4), pins=[
        elm.IcPin("BAT", side="left", pos=0.85, anchorname="bat"),
        elm.IcPin("LED", side="left", pos=0.5, anchorname="led"),
        elm.IcPin("GND", side="left", pos=0.15, anchorname="gnd"),
        elm.IcPin("OUT", side="right", pos=0.85, anchorname="out"),
    ]).at((27.6, 4.4)).anchor("center").right().color(TODO).label("Airflow sensor\nwith switch, timer\n(pin functions assumed)", "top"))
    wire((20.2, YP), (24.4, YP), (24.4, sen.bat[1]), sen.bat, color=RED)
    text((24.2, YP + 0.35), "red (pad 2)", RED, 9)
    wire(led.sig, (18.4, led.sig[1]), color=YEL, ls="--")
    wire((18.4, led.sig[1]), (18.4, 6.8), (23.6, 6.8), (23.6, sen.led[1]), sen.led, color=YEL, ls="--")
    text((21.6, 7.1), "yellow (pad 3)", YEL, 9)
    wire(sen.gnd, (24.6, sen.gnd[1]), (24.6, 1.5))
    gnd((24.6, 1.5))
    text((24.3, 2.0), "black\n(pad 4)", OK, 9, "right")
    wire(sen.out, (31.0, sen.out[1]), color=BLUE)
    text((30.2, sen.out[1] + 0.3), "blue", BLUE, 9)
    d.add(elm.Resistor().at((31.0, sen.out[1])).to((31.0, sen.out[1] - 2.6)).label("Coil\n(pogo pins)", "bottom", fontsize=10))
    wire((31.0, sen.out[1] - 2.6), (31.0, 1.5))
    gnd((31.0, 1.5))
    text((30.7, 2.0), "black\n(pad 5)", OK, 9, "right")

    # Legend
    text((0, -2.0), "Elfa charger board TY6000-RD23152 V1.1, draft 3. All ground symbols = P-", OK, 11, "left")
    text((0, -2.7), "Orange = assumed, still to be measured", TODO, 11, "left")

    d.save(str(OUT / "schematic.svg"), transparent=False)
    d.save(str(OUT / "schematic.png"), dpi=130, transparent=False)
print("ok")
