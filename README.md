# NEO-PIT

**Peripheral Interface for Teensy** — RACECAR Neo V2 drive controller breakout board.

Interfaces the Teensy 4.1 MCU with actuators, sensors, and communication peripherals for an Ackermann steering autonomous vehicle platform. Rev A is a breakout prototype; all connections via header pins and sockets.

---

## Release V1

V1 boards were fabricated, hand-assembled and tested. A respin with minor corrections is planned; see [Known issues](#known-issues-v1).

| Path | Contents |
|---|---|
| [`NEO-PIT.kicad_pro`](NEO-PIT.kicad_pro) / `.kicad_sch` / `.kicad_pcb` | KiCad 10 project (schematic + 4-layer layout) |
| [`neo-pit.kicad_sym`](neo-pit.kicad_sym), [`neo-pit.pretty/`](neo-pit.pretty), [`ecad/`](ecad) | Project symbol/footprint libraries and vendor models |
| [`export/NEO-PIT.pdf`](export/NEO-PIT.pdf) | Schematic PDF |
| [`export/neo-pit-pcb-layout.pdf`](export/neo-pit-pcb-layout.pdf), [`export/neo-pit-pcb.step`](export/neo-pit-pcb.step) | Layout PDF and 3D STEP model |
| [`export/NEO-PIT-wiring.svg`](export/NEO-PIT-wiring.svg) | Wiring diagram: every connector wired to its device, drawn on the board outline |
| [`production/`](production) | JLCPCB-ready Gerbers/drill (`NEO-PIT_V1.zip`), BOM and CPL with LCSC part numbers |
| [`bom/bom.csv`](bom/bom.csv), [`bom/ibom.html`](bom/ibom.html) | Full BOM (prototype MPNs, Mouser links, LCSC equivalents) and interactive BOM |
| [`docs/ORDERING_JLCPCB.md`](docs/ORDERING_JLCPCB.md) | How to order assembled boards from JLCPCB |
| [`tools/export_jlc.py`](tools/export_jlc.py) | Headless regeneration of the `production/` files |
| [`LICENSE`](LICENSE) | CERN-OHL-S v2 |

**Ordering assembled boards:** upload the three files in `production/` to JLCPCB and follow [docs/ORDERING_JLCPCB.md](docs/ORDERING_JLCPCB.md). JLCPCB places everything, including the Teensy sockets; you supply the Teensy.

### Known issues (V1)

- DRC reports one unrouted `+3V3` connection: the via at (139.0, 98.4) mm isn't joined to the rest of the `+3V3` net. It was present on the tested boards.
- J7 (MAX7219, JST-VH) sits in front of the Teensy's USB port. With a cable in J7 you can't plug in USB, so unplug J7 to reprogram. To be moved in Rev B.
- The Teensy sockets are placed by SKT1/SKT2, which are padless, board-only footprints over IC1's outer rows (the holes belong to IC1). Rev B could replace them with real socket footprints and symbols.
- Some design notes below predate the final schematic. C14, the BZX84C12 gate zener and the on-board I2C pull-ups are described but not populated, and the level shifters are labelled U1a–U2b here but IC2–IC5 on the board.

---

## Platform

| Item | Part |
|---|---|
| MCU | Teensy 4.1 (2×24-pin female socket) |
| Motor | LCE019 DPM 2845 sensored brushless, 4900 KV |
| ESC | Hobbywing QuicRun 10BL60 Sensored G2 (2S only) |
| Servo | Batan D135F (6V) |
| RC receiver | Flysky FS-i6S with FS-iA6B or FS-iA10B |
| Display | MAX7219 8×24 dot matrix |
| LED strips | WS2812B addressable (×2) |
| Power monitor | INA226 breakout |
| IMU | Adafruit LSM9DS1 breakout |
| Power input | 5V/3A BEC |

---

## Power domains

| Rail | Source | Loads |
|---|---|---|
| `5V_SYS` | BEC 5V/3A via J1 | Teensy VIN, RC receiver, MAX7219, WS2812B strips |
| `6V_SERVO` | ESC BEC via J2 throttle lead | Servo only |
| `3V3` | Teensy onboard reg (250 mA budget) | INA226, LSM9DS1, level shifter VCC, I2C pull-ups |

`6V_SERVO` shares GND with `5V_SYS` only; positive rails must not be bridged. ESC BEC must be set to 6V; 7.4V exceeds D135F rating.

Cut Teensy VUSB–VIN pad (or add board Schottky) before first power-on with USB connected; without it, `5V_SYS` back-feeds the USB host.

WS2812B strip power budget: cap firmware brightness or limit to ≤30 LEDs at full white within the 3A `5V_SYS` budget.

---

## Reverse polarity protection

Series P-channel MOSFET on `5V_SYS` positive rail, placed at J1 before bulk cap.

| Component | Part | Package | Notes |
|---|---|---|---|
| P-FET | DMG2305UX-7 | SOT-23 | R_DS(on) = 35 mΩ at V_GS = −4.5V; I_D = 4.2A. Pin 1 = Gate, Pin 2 = Source, Pin 3 = Drain |
| Gate pull-down | 47 kΩ | 1206 | Ties gate to GND; V_GS = −5V forward, 0V reverse |
| Gate clamp | BZX84C12-TP (12V zener) | SOT-23 | Gate-to-source; clamps inductive transients |

ΔT at 3A continuous ≈ 79°C above ambient (SOT-23 θ_JA ≈ 250°C/W). Acceptable for lab/pit use. Upgrade to DFN part on rev B if sustained 3A loads are expected.

### Cap farm

| Ref | Value | Type | Rail | Placement |
|---|---|---|---|---|
| C14 | 470 µF/10V | Radial electrolytic, 5mm pitch | Input (before Q1) | Near J1 |
| C15 | 470 µF/10V | Radial electrolytic, 5mm pitch | Output (after Q1) | Near 5V_SYS entry |
| C5/C10 | 100 µF | Ceramic or electrolytic | 5V_SYS | Near Teensy VIN (pin 55) |
| C6 | 100 nF | Ceramic X7R 1206 | 5V_SYS | Near Teensy VIN (pin 55) |
| C4/C9 | 10 µF | Ceramic X5R 1206 | 3V3 | Near Teensy 3V3 (pin 53) |
| C7 | 100 nF | Ceramic X7R 1206 | 3V3 | Near Teensy 3V3 (pin 53) |

Place ceramics within 2 mm of their respective Teensy pins. Each cap's GND pad connects directly to the pour via a dedicated via; do not daisy-chain grounds.

---

## Teensy 4.1 pin assignments

| Pin | Net | Interface | Notes |
|---|---|---|---|
| `0` | PI_TX | Serial1 TX | 3V3 logic; Pi RX |
| `1` | PI_RX | Serial1 RX | 3V3 logic; Pi TX |
| `2` | SVR_PWM_OUT | FlexPWM4.2A | 50–333 Hz; shares timer base with pin 3 |
| `3` | ESC_PWM_OUT | FlexPWM4.2B | |
| `5` | PPM_IN | GPIO capture via U2b | Valid PulsePositionInput pin |
| `6` | WSB_DIN_1 | GPIO via U1a | 470 Ω series after shifter |
| `7` | iBUS_IN | Serial2 RX via U2b | 115200 baud; 10 channels vs PPM's 8 |
| `9` | WSB_DIN_2 | GPIO via U1a | 470 Ω series after shifter |
| `10` | MAX_CS | GPIO via U1b | |
| `11` | MAX_DIN | SPI MOSI via U1b | MAX7219 f_CLK max 10 MHz |
| `13` | MAX_CLK | SPI SCK via U1b | |
| `14` | Power_LED | GPIO | 330 Ω series to GND; green; drive high = on |
| `15` | UART_LED | GPIO | 330 Ω series to GND; yellow; drive high = on |
| `16` | FAULT_LED | GPIO | 330 Ω series to GND; red; drive high = on |
| `18` | I2C_SDA | Wire (I2C0) | 4.7 kΩ pull-up to 3V3 on board |
| `19` | I2C_SCL | Wire (I2C0) | 4.7 kΩ pull-up to 3V3 on board |
| `30` | HALL_A | GPIO interrupt via U2a | 10k series at tap |
| `31` | HALL_B | GPIO interrupt via U2a | 10k series at tap |
| `32` | HALL_C | GPIO interrupt via U2a | 10k series at tap |
| `41 (A17)` | MTR_NTC | ADC | 10k NTC to GND; 10k divider to 3V3 |

I2C addresses: INA226 @ 0x40 (A0/A1 = GND), LSM9DS1 @ 0x6B + 0x1E.

---

## Level shifters

All four ICs are SOIC-14. OE pins (1, 4, 10, 13) tie directly to GND on all ICs. Unused A inputs tie to GND. Unused Y outputs float.

| Ref | Part (Mfr PN) | VCC | Direction | Signals | Channels used |
|---|---|---|---|---|---|
| U1a | SN74AHCT125DR | 5V | 3V3 → 5V | WSB_DIN_1, WSB_DIN_2 | 2 of 4 |
| U1b | SN74AHCT125DR | 5V | 3V3 → 5V | MAX_DIN, MAX_CLK, MAX_CS | 3 of 4 |
| U2a | SN74LVC125ADR | 3V3 | 5V → 3V3 | HALL_A, HALL_B, HALL_C | 3 of 4 |
| U2b | SN74LVC125ADR | 3V3 | 5V → 3V3 | PPM_IN, iBUS_IN | 2 of 4 |

MAX7219 V_IH = 3.5V at 5V supply; WS2812B V_IH = 3.5V at 5V supply. Both require shifting from 3V3. Hall outputs swing 0–5V (ESC pull-ups). PPM and iBUS are 5V logic from receiver powered at 5V.

Bypass: one 100 nF ceramic per VCC pin (pin 14), placed as close to the pin as possible.

---

## Connectors

RC 3-pin convention (J2, J3, J4): SIG on pin 1, VCC on pin 2, GND on pin 3.

| Ref | Type | Pinout | Notes |
|---|---|---|---|
| `J1` | JST-VH 2-pin | +5V, GND | BEC power in; P-FET and bulk cap downstream |
| `J2` | 0.1" dupont 3×2 | Col a: ESC SIG, +6V, GND — Col b: Servo SIG, +6V, GND | ESC throttle + servo; +6V sources 6V_SERVO |
| `J3` | JST-GH 3-pin → dupont | SIG, +5V, GND | Receiver PPM (CH1; PPM mode enabled in RX) |
| `J4` | JST-GH 3-pin → dupont | SIG, +5V, GND | Receiver iBUS |
| `J5` | JST-ZH 1.5mm 6-pin | +5V, TEMP, A, B, C, GND | Motor sensor in; pin 1 pass-through only; pins 2–6 tapped |
| `J6` | JST-ZH 1.5mm 6-pin | +5V, TEMP, A, B, C, GND | ESC sensor out; 1:1 pass-through from J5 |
| `J7` | JST-VH 5-pin | +5V, GND, DIN, CLK, CS | MAX7219; VH required — worst-case load ~3.84 A at 20 mA/LED |
| `J8` | JST-VH 3-pin | +5V, DIN_1, GND | WS2812B strip 1 (Teensy pin 6) |
| `J9` | JST-VH 3-pin | +5V, DIN_2, GND | WS2812B strip 2 (Teensy pin 9) |
| `J10` | JST-GH 4-pin | 3V3, SDA, SCL, GND | INA226 |
| `J11` | JST-GH 4-pin | 3V3, SDA, SCL, GND | LSM9DS1 |
| `J12` | JST-GH 3-pin | RX, TX, GND | Pi UART; matches Pi GPIO header convention |

### Wiring diagram

Each connector wired to its device, drawn on the board outline, pads and silkscreen from `NEO-PIT.kicad_pcb` (top view, 2.4:1). Pin nets come from the PCB netlist.

![NEO-PIT wiring diagram](export/NEO-PIT-wiring.svg)

### Connector deviations from all-GH/dupont

J5/J6 use JST-ZH 1.5mm; RC sensored harness terminates in ZH — stock motor and ESC cables plug in without adapters.

J7 uses JST-VH; 8×24 MAX7219 display at 20 mA/LED = 3.84 A worst case, exceeding JST-GH 1A/pin rating.

J8/J9 use JST-VH; strip power and data on the same connector without derating.

J3/J4 are JST-GH on the PCB side, dupont on the cable end; receiver headers are dupont, board side is keyed and latching.

---

## Pre-power verification

| # | Item | Action |
|---|---|---|
| 1 | Teensy VUSB–VIN pad | Cut pad or add board Schottky before first power-on with USB connected. |
| 2 | LCE019 sensor pinout | Probe the motor's 6-pin ZH connector to verify +5V/TEMP/A/B/C/GND order. LC Racing does not publish this pinout; RC sensored standard assumed. |
| 3 | INA226 I2C pull-ups | Breakout confirmed to have 10k pull-ups on SDA/SCL. Omit NEO-PIT pull-up pair for INA226 lines; parallel combination with LSM9DS1 pull-ups ≈ 2.35 kΩ, within spec. |
| 4 | Receiver PPM logic level | Confirm PPM appears on CH1 and measure output voltage before assuming PPM mode is active. U2b handles both 3V3 and 5V. |

---

## License

Copyright 2026 RACECAR Neo.

This hardware design is licensed under the [CERN Open Hardware Licence Version 2 – Strongly Reciprocal](LICENSE) (CERN-OHL-S v2). You may redistribute and modify it under the terms of that licence. It is distributed WITHOUT ANY EXPRESS OR IMPLIED WARRANTY, INCLUDING OF MERCHANTABILITY, SATISFACTORY QUALITY AND FITNESS FOR A PARTICULAR PURPOSE. See the licence for the applicable conditions.

Source location: <https://github.com/MITRacecarNeo/neo-pit-pcb>

If you redistribute or manufacture modified versions, you must keep this notice and make your modified sources available under the same licence.
