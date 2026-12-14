# Electrical review and prototype checks

This is a hardware design for passive data logging. Operation requires RP2350 and radio firmware. No ignition, recovery actuation or firing interface is present. The PCB has not been built or powered. Keep the board on hold until the [fabrication review](fabrication.md) is complete.

## Source and change control

[design.json](../design.json) assigns every electrical terminal. The schematic check compares the KiCad XML netlist against it, including each no-connect. The board and export checks compare pad memberships and placement records again. This catches transcription differences between files. It cannot validate the source design by itself.

- Checked the QFN-60 and GPIO assignments against the [RP2350 datasheet](https://datasheets.raspberrypi.com/rp2350/rp2350-datasheet.pdf). Require A4 on the package per [PCN 28, page 4](https://pip-assets.raspberrypi.com/categories/1263-pcn/documents/RP-008771-CC-2-RP235x%20A4%20stepping%20PCN.pdf#page=4). The generic catalog entry cannot establish the delivered lot.
- The [hardware guide](https://datasheets.raspberrypi.com/rp2350/hardware-design-with-rp2350.pdf) and [RP2350A Minimal R4-S1 CAD](https://pip.raspberrypi.com/documents/RP-010328-CA) inform the regulator layout. The Abracon winding dot goes to 1V1 on L1.1. U1.48 switches the unmarked end, U1.50 senses the output. U1.47 and U1.61 are grounded. C6, C7, C9 and C10 are each 4.7 µF. R5 filters VREG_AVDD. Check effective capacitance, winding alignment and startup on the populated assembly.
- Six IOVDD pins, three DVDD pins and ADC, USB/OTP and QSPI supplies have individual 100 nF bypass parts. C5 adds bulk. Inspect supply ripple at the far side of the CPU during flash writes and radio transients. The crystal uses short top tracks, 1 kΩ damping and two 15 pF loads. With 3 pF estimated stray capacitance the effective load is 10.5 pF. Measure startup and frequency.
- The direct select path to 16 MB W25Q128JVSIQ has a separate 1 kΩ BOOTSEL branch. The longest measured QSPI network is 13.34 mm. Several signals change layers. Check the clock and data at the actual firmware rate. Reserve separate application and recording regions and test interruption recovery.
- USB-C has separate 5.1 kΩ CC returns, a flow-through ESD array and two 27 Ω series resistors. U1.51 is D− and U1.52 D+. [Estimated route lengths](../reports/export.txt) include 0.068 mm per layer change and omit the equal resistor bodies and contact geometry. The 0.10 mm pair uses variable spacing around the connector, protection device and MCU. D− uses three vias in the reversible connector fanout, two per active path. D+ stays on top. Estimated mismatch is below 0.40 mm for either orientation. **90 Ω is a target.** The nominal 0.20 mm gap cannot be held through the breakout. No validated field solution or measured impedance is available. See [JLC FPC impedance guidance](https://jlcpcb.com/help/article/fpc-impedance-trace-width-spacing). Verify both orientations and signal integrity.

## Battery and power constraints

**No reverse-polarity protection.** Meter the cable before mating. J2.1 is positive and J2.2 ground. Specify a protected 1S 4.2 V pack with controlled polarity, adequate peak current and an approved charge current of at least 250 mA. Do not charge a real cell until temperature qualification is complete. SW3 controls the regulator only. Charging can continue with the switch off.

The [BQ24074](https://www.ti.com/lit/ds/symlink/bq24074.pdf) feeds SYS from USB or battery. R25 sets about 206 mA nominal charging with roughly 183–228 mA allowing programming tolerances. RT1 is a stocked [10 kΩ, 3435 K alternate](https://jlcpcb.com/partdetail/C394020) for the proposed 103AT-2. Fit it to the pack with thermal contact and strain relief. Verify its full resistance curve, charger tolerances, open/short response and both cutoff temperatures against the pack limits. Do not assume matching nominal R and beta guarantee a safe charge window.

The [TPS63020, table 3](https://www.ti.com/lit/ds/symlink/tps63021.pdf) uses 1 MΩ high and 180 kΩ low for 0.5 × (1 + 1000/180) = 3.278 V nominal. Its VINA bypass is separate from VIN. **Do not fit a fixed-output part with this divider.** For the 800 mA design peak at 3.3 V, 85% assumed efficiency and 3 V input imply about 1.04 A from SYS. USB 5 V at 500 mA alone cannot sustain that peak. Radio enable defaults low. Firmware must keep it off during USB-only startup and respect USB100 until authorized. Verify the supply budget during enumeration, off-state charging and suspend. No PD or elevated-current detection is included.

Use a battery simulator and current-limited bench source for first power. Inspect unpowered rail resistance, charge current, thermistor faults, USB backfeed, 3V3 (3.20–3.40 V target), 1V1 (1.045–1.155 V target), battery transfer, hot spots, load steps and ripple. Confirm the [TMUX1101](https://www.ti.com/lit/ds/symlink/tmux1101.pdf) divider has no off-state injection. With sensing enabled, the nominal input is VBAT/3. Allow 50 ms to settle, discard the first conversion and calibrate. BAT voltage alone cannot prove a pack is present.

## Peripheral checks

| Interface | Assignment and acceptance |
| --- | --- |
| USB power status | GP0/1 set EN1/2. GP2/3 read PGOOD and CHG. GP20 senses inverted VBUS. Test defaults before loading firmware. |
| [LSM6DSO32](https://www.st.com/resource/en/datasheet/lsm6dso32.pdf) | GP4–7 SPI0 RX, CS, SCK, TX. GP10 INT1. Verify ID 0x6C, gravity, axis mapping, clipping flags and FIFO. U5 is rotated 90° clockwise from the land drawing. |
| [BMP581](https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmp581-ds004.pdf) | GP18/19 I²C1 and GP11 interrupt. Address 0x46, expected ID 0x50. Measure supply ramp ≥10 µs, rise times, pressure offset and temperature. Leave port open. |
| [ESP32-C3-MINI-1](https://documentation.espressif.com/esp32-c3-mini-1_datasheet_en.pdf) | GP16 TX to module RX and GP17 RX from module TX. GP15 controls EN. Release GP14 high impedance for normal boot. Test radio shutdown, UART, independent logging after link loss and installed range. |
| Controls | GP12 piezo, GP13 sense enable, GP26 ADC0. GP21–24 drive four indicators. Check both switches, USB boot, 12 MHz crystal and the full flash density. |
| Debug | GP8/9 UART1, GP25 spare and dedicated SWD. Use the custom [header map](../fab/assembly.pdf). J3.1 is voltage sense only. |

Compare sensor offsets before and after forming. Check continuity after a single R5 bend, strain relief, connector retention, installed antenna clearance, vibration and temperature performance. Independent engineering review and a measured prototype are required before production.
