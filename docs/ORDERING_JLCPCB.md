# Ordering NEO-PIT V1 from JLCPCB (PCB + assembly)

This guide walks through ordering assembled NEO-PIT V1 boards from JLCPCB. Every part
except the Teensy has an LCSC part number, so JLCPCB can source and place it, including the
two 1×24 Teensy sockets. You plug in the Teensy after the boards arrive.

V1 status: the bare boards were fabricated, hand-assembled, and tested. The Gerbers in
`production/` match that tested fab set. The JLCPCB part selections below have **not**
yet been through a JLCPCB assembly run. Their placements look correct in JLCPCB's preview
(step 4), but the first assembled boards should be checked before power-up.

## Files you need

All in [`production/`](../production):

| File | Upload where |
|---|---|
| `NEO-PIT_V1.zip` | Gerbers + drill files, on the main PCB quote page |
| `NEO-PIT_V1_bom.csv` | "Bill of Materials" in the assembly step |
| `NEO-PIT_V1_positions.csv` | "Pick and Place" (CPL) in the assembly step |

[`bom/bom.csv`](../bom/bom.csv) is the full human-readable BOM. It includes the parts
JLCPCB does not place, the original prototype MPNs, and Mouser links.

## 1. PCB options

Upload `NEO-PIT_V1.zip` at <https://cart.jlcpcb.com/quote>. JLCPCB should detect these
values from the Gerbers; check them:

| Option | Value |
|---|---|
| Layers | 4 (In1 = GND plane, In2 = 5V plane) |
| Dimensions | 90 × 48.5 mm |
| Thickness | 1.6 mm |
| Outer copper | 1 oz |
| Stackup | JLCPCB default 4-layer stackup is fine; no controlled impedance needed |
| Surface finish | HASL (lead-free) or ENIG; either works |
| Solder mask / silkscreen | Any |

Everything else can stay at the defaults.

## 2. Assembly options

Turn on **PCB Assembly**:

- **Assembly side:** Top. All parts are on the top side.
- **PCBA quantity:** you can assemble fewer boards than you fabricate.
- **Tooling holes:** "Added by JLCPCB".
- **PCBA type:** the board has through-hole parts (C15, J1, J2, J5–J9, SKT1, SKT2). If the Economic
  option won't place them, pick Standard. Or leave those parts unselected in step 3 and
  hand-solder them.

## 3. BOM and CPL

Upload `NEO-PIT_V1_bom.csv` and `NEO-PIT_V1_positions.csv`. JLCPCB should match all 22 BOM
lines (42 placements) to the LCSC numbers below. Re-check stock before you pay; if a part
has run out, choose an equivalent in the same package.

| Ref | Part | LCSC # | Library | Prototype part (V1) |
|---|---|---|---|---|
| IC2, IC3 | TI SN74AHCT125DR, SOIC-14 | C155176 | Extended | Same |
| IC4, IC5 | TI SN74LVC125ADR, SOIC-14 | C7661 | Extended | Same |
| Q1 | Diodes DMG2305UX-7, SOT-23 | C150470 | Extended | Same |
| C1–C3, C6–C8 | 100 nF 50 V X7R 1206 (Samsung) | C24497 | Basic | Yageo CC1206JPX7R9BB104 |
| C4, C9 | 10 µF 50 V X5R 1206 (Samsung) | C13585 | Basic | Yageo CC1206KFX5R7BB106 |
| C5, C10 | 100 µF 16 V SMD electrolytic 6.3×5.4 (FOSAN) | C7469977 | Extended | Würth 865060343005 |
| C15 | 470 µF 16 V radial 10×12.5, 5 mm pitch (Rubycon YXF) | C389251 | Extended | KEMET ESC477M010AH1AA |
| D1 | Green LED 1206 (KENTO KT-1206G) | C14641 | Extended | Generic 1206 green |
| D2 | Yellow LED 1206 (KENTO KT-1206Y) | C2298 | Extended | Generic 1206 yellow |
| D3 | Red LED 1206 (KENTO KT-1206R) | C49018 | Extended | Generic 1206 red |
| D4 | Blue LED 1206 (NationStar NCD1206B1) | C130717 | Extended | Generic 1206 blue |
| R1–R4 | 330 Ω 1% 1206 | C17930 | Extended | Generic 1206 |
| R5 | 47 kΩ 1% 1206 | C25833 | Extended | Generic 1206 |
| R6–R8 | 10 kΩ 1% 1206 | C17902 | Basic | Generic 1206 |
| J1 | JST B2P-VH(LF)(SN) | C160315 | Extended | Same series |
| J7 | JST B5P-VH(LF)(SN) | C160318 | Extended | Same series |
| J8, J9 | JST B3P-VH(LF)(SN) | C160316 | Extended | Same series |
| J3, J4, J12 | JST BM03B-GHS-TBT(LF)(SN) | C161691 | Extended | Same |
| J10, J11 | JST BM04B-GHS-TBT(LF)(SN) | C161692 | Extended | Same |
| J5, J6 | JST B6B-ZR-3.4(LF)(SN) | C495631 | Extended | Same |
| J2 | 2×3 pin header 2.54 mm | C65114 | Extended | Same Sky SSK04-FPH-254-B3 |
| SKT1, SKT2 | 1×24 female socket 2.54 mm, 8.5 mm tall (Hong Cheng HC-PM254-8.5H-1x24PZ) | C41376163 | Extended | Same Sky SSK02-FPH-254-A24 |

JLCPCB charges a one-time loading fee for each distinct **Extended** part, so most of the
setup cost is fixed per order. Ordering several boards at once spreads it out.

## 4. Review the placement preview

JLCPCB's rotation conventions don't always match KiCad's. Each part's `FT Rotation Offset` field corrects the difference. All polarized and keyed parts
were checked in JLCPCB's placement preview (top and 3D views) with these files:

| Parts | Correction |
|---|---|
| IC2–IC5 (SOIC-14) | +270° |
| Q1, C5, C10, J3–J6, J10–J12 | +180° (C5/C10 cancel out the toolkit's built-in `CP_Elec` rule) |
| J2 (2×3 header) | +90° |
| SKT1, SKT2 (Teensy sockets) | None needed |
| D1–D4, J1, J7–J9 | None needed |

If you change a part or JLCPCB updates a part's model, check pin 1 and polarity in the preview again:

- [ ] **IC2–IC5**: pin-1 dot on pin 1
- [ ] **Q1**: single pin (drain, pin 3) on the lone pad
- [ ] **C5, C10, C15**: the model's `+` on the footprint's `+` pad (pad 1)
- [ ] **D1–D4**: the model's cathode mark/`-` at the closed end of the silkscreen bracket
      (pad 1, GND); the `+` (anode) at the open end
- [ ] **J3, J4, J10–J12** (JST-GH): model leads on the signal-pin row, mounting tabs on
      the large corner pads
- [ ] **J2, J5, J6** and the JST-VH connectors: body over the silkscreen outline
- [ ] **SKT1, SKT2**: each socket centred over one outer row of IC1's 24 holes (SKT1 top
      row, SKT2 bottom row). The inner Teensy pads are left unsocketed

If a part is wrong, rotate it in the JLCPCB preview before confirming. To fix it at the
source, add or edit the part's `FT Rotation Offset` field in KiCad and rerun the export
(see "Regenerating the files" below).

## 5. After the boards arrive

1. **Teensy.** Fit 1×24 male headers to the Teensy 4.1's outer rows and plug it into SKT1/SKT2,
   with its USB connector facing J7 (the MAX7219 JST-VH connector), matching the Teensy
   outline on the silkscreen. With a cable plugged into J7, the Teensy's USB port is
   blocked. To reprogram it, unplug J7 first.
2. **Teensy VUSB–VIN.** Cut the VUSB–VIN pad on the Teensy before powering the board from
   J1 with USB connected. Otherwise `5V_SYS` back-feeds the USB host.
3. Work through the **Pre-power verification** table in the [README](../README.md).

### Mating cables and housings

These are not on the board, but you need them to plug in peripherals. They were used with
the V1 prototype:

| Connector | Mating part |
|---|---|
| J1 (VH 2-pin) | JST VHR-2N housing + JST-VH crimp contacts (SVH-21T-P1.1) |
| J8, J9 (VH 3-pin) | JST VHR-3M housing + crimp contacts |
| J7 (VH 5-pin) | JST VHR-5N housing + crimp contacts |
| J3, J4, J10–J12 (GH) | JST-GH to Dupont pre-crimped cable kit |
| J5, J6 (ZH 6-pin) | JST-ZH 6-pin male-to-male cable (or the motor/ESC's stock sensor cable) |

## Regenerating the files

The JLCPCB outputs come from the [Fabrication Toolkit](https://github.com/bennymeg/Fabrication-Toolkit)
KiCad plugin. LCSC numbers live in each symbol's `LCSC Part #` field, and rotation
corrections in `FT Rotation Offset`. After changing the design, either:

- Run it headlessly with KiCad's bundled Python (recommended):

  ```
  "C:\Program Files\KiCad\10.0\bin\python.exe" tools\export_jlc.py
  ```

This writes `production/NEO-PIT_<rev>.*`, with the revision taken from the PCB title block. It also
merges BOM lines that share an LCSC part. The toolkit keeps parts with different Values on
separate lines (e.g. J3/J4/J12), and JLCPCB then shows those parts with quantity 0 and unselected.

- Or, in KiCad's PCB editor, click **Fabrication Toolkit** (settings are in
  `fabrication-toolkit-options.json`). This skips the BOM merge, so either fix the BOM by hand or
  give the affected parts identical Values.
