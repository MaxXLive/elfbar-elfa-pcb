# Elf Bar Elfa PCB, reverse engineered

Notes, photos and a schematic of the electronics inside a rechargeable **Elf Bar Elfa** pod device, and how to reuse them for other projects.

![All parts laid out](images/parts-overview.jpg)

## Why?

When I first heard about these things, I thought: for about 10 €, you get a lithium cell, a charge controller, a USB-C port, a high-current output and some low-battery logic, all in a tiny package. That sounds like a handy little power supply for DIY projects.

So I took one apart to find out what is really inside and which parts are worth keeping.

**Short answer:** the round red board is a USB-C charger *with* battery protection. Together with the cell, it should work as a small 3.7 V battery module. The vape-specific logic seems to sit in the airflow sensor, which can simply be removed.

If you want to buy parts for a project, a TP4056 module with protection is cheaper and documented. But if you have a used Elfa lying around, don't throw it away.

> [!NOTE]
> **Work in progress.** This is based on photos, chip markings and datasheets. Not everything has been measured yet. See [Confidence](#confidence) and [Open questions](#open-questions).

## What's inside

| Part | Details |
|---|---|
| Cell | 13350 Li-ion, 3.7 V, 500 mAh, 1.85 Wh |
| Charger board | Round red PCB, silkscreen `TY6000-RD23152 V1.1` |
| Charger IC | `LP4068` (LowPowerSemi), linear, 4.2 V |
| Protection IC | Marking `28AA` / `RDAU`, matches iCM `CM1128-AAS`, integrated MOSFET |
| LEDs | D1 to D3, with Q1, R1 and R2 |
| Airflow sensor | Metal can with four wires, most likely contains the output switch, puff timer and low-battery logic |
| Output | Two pogo pins for the pod's coil |

| USB side | Component side |
|---|---|
| ![USB side](images/pcb-usb-side.jpg) | ![Component side](images/pcb-component-side.jpg) |

## Schematic

![Schematic](hardware/schematic.png)

Black comes from datasheets or is visible on the board, **orange is assumed**. The schematic is generated from code:

```sh
pip install schemdraw matplotlib
python hardware/schematic.py
```

## Pads

Component side, notch at the bottom, from left to right:

| Pad | Wire | Function |
|---|---|---|
| 1 | red (2x) | B+, to the cell and to the airflow sensor |
| 2 | yellow | To the airflow sensor, probably the LED signal |
| 3 | black | P-, airflow sensor ground |
| 4 | black | P-, coil return (pogo pin) |
| 5 | black | B-, cell negative |

The blue wire does not touch the board. It runs from the sensor to the other pogo pin and is most likely the switched output.

## Chip data

### LP4068 charger

| Pin | Name | Function |
|---|---|---|
| 1 | CHRG | Open drain, low while charging |
| 2 | GND | Ground |
| 3 | BAT | Battery positive |
| 4 | VIN | 4.5 to 6 V input |
| 5 | ISET | Charge current resistor to ground |

- Float voltage 4.2 V, trickle charge below 2.6 V, recharge below 4.05 V
- Input over-voltage lockout at 6.5 V, survives up to 28 V
- Charge current: `I = 1700 / R_ISET` (A, Ohm)

| R_ISET | Charge current |
|---|---|
| 3.4 kΩ | 500 mA |
| 4.7 kΩ | 360 mA |
| 6.8 kΩ | 250 mA |
| 17 kΩ | 100 mA |

The value fitted on this board has not been measured yet.

### CM1128-AAS protection

| Protection | Typical value |
|---|---|
| Over-discharge cut-off / release | 2.4 V / 3.04 V |
| Overcharge cut-off / release | 4.3 V / 4.075 V |
| Discharge overcurrent | 9 A |
| Short circuit | 27 A |
| Charge overcurrent | 2.5 A |
| MOSFET on-resistance | 16 mΩ |

## Reusing it as a battery module

1. Disconnect the cell first, one wire at a time, and insulate each end right away.
2. Check with a multimeter that pads 3 and 4 are connected and that pad 5 is not directly connected to them. This has not been verified yet.
3. Remove the airflow sensor and the wires to the pogo pins. Insulate or remove the yellow wire.
4. Connect your load to **pad 1 (+)** and **pad 3 or 4 (-)**.
5. Reconnect the cell to pad 1 and pad 5.

Things to know:

- **Never connect the load to pad 5.** That bypasses the protection.
- The output is the raw cell voltage, about 3.0 to 4.2 V. Use a low-dropout 3.3 V regulator for an ESP32.
- The overcurrent limit is made for a heating coil. For small projects, add your own fuse, for example 1 A.
- 2.4 V is a last-resort cut-off. Let your firmware stop earlier, at around 3.0 to 3.2 V.
- Do not use a smaller cell before checking `R_ISET`. The charge current has to suit the cell.

Ideas: battery-powered ESP32 sensor with deep sleep, small LED light, remote control. The airflow sensor might make a fun puff-activated switch.

## Confidence

| Statement | Status |
|---|---|
| LP4068, pinout and formula | Marking and datasheet |
| Protection IC is a CM1128-AAS | Marking, package and datasheet match, function not tested |
| Pad order and wire colours | Read from photos |
| Pads 3 and 4 are both P- | Assumed, not measured |
| CM1128 pin functions | Assumed, based on the related CM1125 |
| R3 and R4 are 5.1 kΩ USB-C CC resistors | Assumed from their position |
| Sensor contains switch, timer and low-battery logic | Assumed, typical for this kind of sensor |
| LED wiring | Not traced |

## Open questions

- [ ] Continuity: pad 3 to pad 4, and pad 3 to the USB-C shell (expected: connected)
- [ ] Continuity: pad 5 to pad 3 (expected: not directly connected)
- [ ] Value of `R_ISET` and the real charge current
- [ ] Protection test with a bench supply: does the output switch off at about 2.4 V?
- [ ] Does it charge from a USB-C to USB-C cable (R3 and R4)?
- [ ] LED circuit around D1 to D3, Q1, R1 and R2
- [ ] Airflow sensor pinout, timeout and cut-off voltage
- [ ] Standby current

## Safety

- Lithium cells can catch fire when shorted, crushed or overheated. Do not solder directly to the cell, and recycle damaged ones.
- Never bypass the puff timer while a coil is connected.
- Residue inside can contain nicotine. Wear gloves and clean the parts with isopropyl alcohol.
- Other Elfa versions may contain different boards. Check the markings before relying on this.

This is a hobby project, not affiliated with Elf Bar. Use it at your own risk.

## Sources

- [LP4068 datasheet](https://uploadcdn.oneyac.com/attachments/files/brand_pdf/lowpower/7F/3D/LP4068B5F.pdf)
- [CM1128-AAS datasheet](http://pmo7bcd58.pic37.websiteonline.cn/upload/CM1128-AAS-R.pdf) (Chinese)
- [CM1125 datasheet](https://www.szvhcz.com/uploadfile/pdf/cxw/CM1125-Rev0.4.pdf) (Chinese, related part with pinout)
