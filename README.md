# Elf Bar Elfa PCB, reverse engineered

Notes, photos and a schematic of the electronics inside a rechargeable **Elf Bar Elfa** pod device, and how to reuse them for other projects.

> [!WARNING]
> **Working on lithium batteries is dangerous.** A short circuit, wrong polarity, overcharging or mechanical damage can cause burns, fire or explosion. Only try this if you know how to handle lithium cells, and read the [Safety](#safety) section first. Everything here is provided without any warranty, you do it at your own risk.
>
> This is an independent hobby project. It is **not affiliated with, endorsed by or sponsored by Elf Bar**. All product names and trademarks belong to their respective owners and are only used for identification.

![All parts laid out](images/parts-overview.jpg)

## Why?

When I first heard about these things, I thought: for about 10 €, you get a lithium cell, a charge controller, a USB-C port, a high-current output and some low-battery logic, all in a tiny package. That sounds like a handy little power supply for DIY projects.

So I took one apart to find out what is really inside and which parts are worth keeping.

**Short answer:** the round red board is a USB-C charger *with* battery protection. Together with the cell, it works as a small 3.7 V battery module. It has powered an ESP32-C3 with permanent Wi-Fi for more than 8 hours. The vape-specific logic seems to sit in the airflow sensor, which can simply be removed.

If you want to buy parts for a project, a TP4056 module with protection is cheaper and documented. But if you have a used Elfa lying around, don't throw it away.

## What you could build with it

Only the first one has been built so far, the rest are ideas.

**Projects**

- **Portable ESP32 logger (built):** ESP32-C3 and INA219, runs for hours on the original cell and measures its own battery.
- **Battery sensor:** door, mailbox, temperature or water leak sensor. With deep sleep, it could last for months.
- **Wireless remote:** a few buttons with Bluetooth LE or a 433 MHz transmitter.
- **Small light:** LED with a switch, rechargeable over USB-C.
- **5 V supply:** add a small boost converter to pads 2 and 4. Keep it to around 0.5 A with the original cell.

**More capacity**

- **Swap the cell for an 18650.** The board only sees a 4.2 V Li-ion cell, so the size does not matter. 2500 mAh gives about five times the runtime of a new original cell and takes about 6 hours to charge. Use a cell holder, check the polarity twice and put a fuse right at the cell.
- **Cells in parallel.** Same type and age only, each with its own fuse. Charge them all to the same voltage before connecting them (within about 0.05 V), otherwise a high current flows between them. Charging takes longer accordingly.

**What does not work**

- **Cells in series.** Charger and protection are made for a single cell. Use a 2S or 3S charger and a matching protection board instead.
- **Power bank through the USB-C port.** The port can only charge. An output needs a boost converter and a second connector.
- **LiFePO4 cells.** 4.2 V is too much for them.

See [Reusing it as a battery module](#reusing-it-as-a-battery-module) for the wiring.

> [!NOTE]
> **Work in progress.** The power path, under-voltage protection, charging and the capacity of the used cell have been tested. The LED circuit and the airflow sensor are not understood yet. See [Confidence](#confidence) and [Open questions](#open-questions).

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

Black is measured, visible on the board or taken from a datasheet, **orange is assumed**. The schematic is generated from code:

```sh
pip install schemdraw matplotlib
python hardware/schematic.py
```

## Pads

Component side, notch at the bottom, from left to right:

![Pad numbering](images/pads.jpg)

| Pad | Wire | Net | Goes to |
|---|---|---|---|
| 1 | red | B+ | Cell positive |
| 2 | red | B+ | Airflow sensor supply |
| 3 | yellow | ? | Airflow sensor, probably the LED signal |
| 4 | black | P- | Airflow sensor ground |
| 5 | black | P- | Coil return (pogo pin) |
| 6 | black | B- | Cell negative |

The blue wire does not touch the board. It runs from the sensor to the other pogo pin and is most likely the switched output.

## Measurements

| Test | Result |
|---|---|
| Pad 1 to pad 2 | Connected (B+) |
| Pad 4 to pad 5 | Connected (P-) |
| Pad 4 to USB-C shell | Connected, so USB ground is P- |
| Pad 6 to pad 4 | Not connected with the cell removed, the protection sits in between |
| LP4068 pin 5 to pad 4 (`R_ISET`) | 3.6 kΩ, measured in circuit |
| Output (pads 2 and 4) with 3.70 V at pads 1 and 6 | 3.696 V |
| Output switches off | At 2.40 V |
| Output switches back on | Between 3.0 and 3.1 V |
| Charging from a USB-C to USB-C cable (5 V) | Works, also without the airflow sensor |
| Voltage at the end of charging | Held at 4.20 V, measured at the output with an INA219 |
| Input power while charging at about 4 V | 2.6 W at the supply feeding a USB-C PD module, roughly 0.42 to 0.47 A |

The protection test was done with a bench supply instead of the cell, without a load. The charge current is estimated from the input power, including assumed converter losses.

### Capacity of the used cell

One full discharge, logged every second with an INA219. The load was the logger itself, an ESP32-C3 with permanent Wi-Fi.

| | Result | Label |
|---|---|---|
| Capacity, 4.20 V to 3.3 V | **381 mAh** (76 %) | 500 mAh |
| Energy | 1.43 Wh | 1.85 Wh |
| Average current | 46 mA | |
| Runtime | 8 h 15 min | |

Cell voltage during that run, corrected for the voltage drop under load:

| Charge left | 100 % | 90 % | 75 % | 50 % | 25 % | 10 % | 5 % | 0 % |
|---|---|---|---|---|---|---|---|---|
| Voltage | 4.19 V | 4.09 V | 3.97 V | 3.81 V | 3.73 V | 3.65 V | 3.53 V | 3.31 V |

The cell had been in regular use for about half a year before this test. The estimated number of charge cycles is somewhere between 200 and 500, it was not counted. Cells like this are often rated for around 300 cycles down to 80 %, so 76 % is a decent result.

Keep in mind that this is a single cell and a gentle load. At the high current of a heating coil, the usable capacity is lower.

### LEDs

The LEDs of this unit were already damaged, so these results may not apply to a healthy board:

- D3 lights up when driven directly through 1 kΩ. D1 stays dark and has a burn mark, D2 is unclear.
- D3 also lit up while probing D1, so the two seem to share a net.
- No LED lights up while charging with the sensor removed.
- Pulling pad 3 to P- or B+ through 1 kΩ does nothing without USB power.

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
| **3.6 kΩ (fitted)** | **470 mA** |
| 4.7 kΩ | 360 mA |
| 6.8 kΩ | 250 mA |
| 17 kΩ | 100 mA |

This board has 3.6 kΩ, which gives about **470 mA**. That is roughly 1C for the 500 mAh cell. The input power while charging fits this value.

### CM1128-AAS protection

| Protection | Typical value |
|---|---|
| Over-discharge cut-off / release | 2.4 V / 3.04 V (measured: 2.40 V / 3.0 to 3.1 V) |
| Overcharge cut-off / release | 4.3 V / 4.075 V |
| Discharge overcurrent | 9 A |
| Short circuit | 27 A |
| Charge overcurrent | 2.5 A |
| MOSFET on-resistance | 16 mΩ |

## Reusing it as a battery module

1. Disconnect the cell first, one wire at a time, and insulate each end right away.
2. Remove the airflow sensor and the wires to the pogo pins. Leave pad 3 open.
3. Connect your load to **pad 2 (+)** and **pad 4 or 5 (-)**.
4. Reconnect the cell: positive to pad 1, negative to pad 6.

If there is no output after connecting the cell, plug in USB once to wake up the protection IC.

Things to know:

- **Never connect the load to pad 6.** That bypasses the protection.
- The output is the raw cell voltage, about 3.0 to 4.2 V. Use a low-dropout 3.3 V regulator for an ESP32.
- The overcurrent limit is made for a heating coil. For small projects, add your own fuse, for example 1 A.
- 2.4 V is a last-resort cut-off. Let your firmware stop earlier, at around 3.0 to 3.2 V.
- Many ESP32 boards accept the cell voltage directly at their 5 V pin. **Never connect the USB port of the ESP32 at the same time** unless a Schottky diode (for example 1N5819, cathode towards the ESP32) sits in the positive line. Otherwise 5 V from USB goes straight to the cell and bypasses the charger.
- If the load draws more than about 47 mA while charging, the charger may never reach its cut-off current. Unplug it once the cell has been at 4.2 V for about 30 minutes.
- After a cut-off, the output only comes back once the cell is above about 3.0 V, so charge it first.
- 470 mA is too much for smaller cells. For a 360 mAh cell, replace `R_ISET` with 6.8 kΩ (250 mA) or 10 kΩ (170 mA).

The airflow sensor might also make a fun puff-activated switch.

## Confidence

| Statement | Status |
|---|---|
| LP4068, pinout and formula | Marking and datasheet |
| Protection IC is a CM1128-AAS | Marking, package and datasheet match, measured thresholds fit |
| Pad order and nets | Measured, except pad 3 |
| CM1128 pin functions | Assumed, based on the related CM1125 |
| R3 and R4 are 5.1 kΩ USB-C CC resistors | Very likely, charging from a USB-C to USB-C cable works |
| Sensor contains switch, timer and low-battery logic | Assumed, typical for this kind of sensor |
| LED wiring | Not traced |

## Open questions

- [ ] Direct measurement of the charge current, and whether charging terminates properly without a load
- [ ] Overcurrent and short-circuit protection
- [ ] LED circuit around D1 to D3, Q1, R1 and R2, best traced on a board with working LEDs
- [ ] Airflow sensor pinout, timeout and cut-off voltage
- [ ] Standby current

## Safety

- Lithium cells can catch fire when shorted, crushed or overheated. Do not solder directly to the cell, and recycle damaged ones.
- Never bypass the puff timer while a coil is connected.
- Residue inside can contain nicotine. Wear gloves and clean the parts with isopropyl alcohol.
- Other Elfa versions may contain different boards. Check the markings before relying on this.

## Credits

Teardown, soldering and measurements by [MaxXLive](https://github.com/MaxXLive). Chip identification, schematic and documentation were done together with [Claude](https://claude.com/claude-code).

## License

- Code (`hardware/schematic.py`): [MIT](LICENSE)
- Text, photos and schematic images: [CC BY 4.0](LICENSE-CC-BY-4.0.txt). Please credit MaxXLive and link to this repository.

The linked datasheets belong to their respective owners.

## Sources

- [LP4068 datasheet](https://uploadcdn.oneyac.com/attachments/files/brand_pdf/lowpower/7F/3D/LP4068B5F.pdf)
- [CM1128-AAS datasheet](http://pmo7bcd58.pic37.websiteonline.cn/upload/CM1128-AAS-R.pdf) (Chinese)
- [CM1125 datasheet](https://www.szvhcz.com/uploadfile/pdf/cxw/CM1125-Rev0.4.pdf) (Chinese, related part with pinout)
