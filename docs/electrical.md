# Electrical review and prototype checks

This is a hardware design for passive data logging. Operation requires RP2350 and radio firmware. No ignition, recovery actuation or firing interface is present. The PCB has not been built or powered. Keep the board on hold until the [fabrication review](fabrication.md) is complete.

## Source and change control

[design.json](../design.json) assigns every electrical terminal. The schematic check compares the KiCad XML netlist against it, including each no-connect. The board and export checks compare pad memberships and placement records again. This catches transcription differences between files. It cannot validate the source design by itself.

- Checked the QFN-60 and GPIO assignments against the [RP2350 datasheet](https://datasheets.raspberrypi.com/rp2350/rp2350-datasheet.pdf). Require A4 on the package per [PCN 28, page 4](https://pip-assets.raspberrypi.com/categories/1263-pcn/documents/RP-008771-CC-2-RP235x%20A4%20stepping%20PCN.pdf#page=4). Verify the delivered lot.
- The [hardware guide](https://datasheets.raspberrypi.com/rp2350/hardware-design-with-rp2350.pdf) and [RP2350A Minimal R4-S1 CAD](https://pip.raspberrypi.com/documents/RP-010328-CA) inform the regulator layout. The Abracon winding dot goes to 1V1 on L1.1. U1.48 switches the unmarked end, U1.50 senses the output. U1.47 and U1.61 are grounded. C6, C7, C9 and C10 are each 4.7 µF. R5 filters VREG_AVDD. Check effective capacitance, winding alignment and startup on the populated assembly.
- Six IOVDD pins, three DVDD pins and ADC, USB/OTP and QSPI supplies have individual 100 nF bypass parts. C5 adds bulk. Inspect supply ripple at the far side of the CPU during flash writes and radio transients. The crystal uses short top tracks, 1 kΩ damping and two 15 pF loads. With 3 pF estimated stray capacitance the effective load is 10.5 pF. Measure startup and frequency.
- The direct select path to 16 MB W25Q128JVSIQ has a separate 1 kΩ BOOTSEL branch. The longest measured QSPI network is 14.62 mm. Several signals change layers. Check the clock and data at the actual firmware rate. Reserve separate application and recording regions and test interruption recovery.
- J1 from left to right is GND, D+, D− and VBUS sense. Use a short fixture with correct USB device termination. D1 protects both lines. Each data path uses a 27 Ω series resistor and stays on top. U1.51 is D− and U1.52 D+. The [path difference](../reports/export.txt) is 0.166 mm, excluding resistor bodies. Spacing varies at the probe lands and ESD device. [Controlled impedance](https://jlcpcb.com/help/article/fpc-impedance-trace-width-spacing) and the external fixture remain unverified. Check enumeration, disconnection and signal integrity on a powered prototype.

## Battery and power constraints

**No reverse-polarity protection or onboard charging.** J2.1 is positive and J2.2 ground. Verify polarity and fit a protected 1S 4.2 V pack with an external disconnect. Disconnect for storage and charge off-board. Solder the harness to the unpowered board before connecting the pack. USB cannot power the board.

The [TPS63021DSJT](https://www.ti.com/lit/ds/symlink/tps63021.pdf) sets 3.3 V internally. EN is tied to VBAT, FB senses at C31 and VINA has a separate bypass. Do not substitute the adjustable version. An 800 mA allocation at 3.3 V, 85% assumed efficiency and 3 V input implies around 1.04 A at the battery. Allow for peaks. The radio draws from the converter island and defaults off.

Use current-limited bench power for initial tests. Check rail resistance, USB backfeed, 3V3 and 1V1 startup, thermal rise, load steps and ripple. Check [TMUX1101](https://www.ti.com/lit/ds/symlink/tmux1101.pdf) leakage and divider settling. With GP13 asserted, GP26 should read VBAT/3. Allow 50 ms, discard the first conversion and calibrate.

## Peripheral checks

| Interface | Assignment and acceptance |
| --- | --- |
| USB power status | GP0–3 are unused. GP20 senses inverted VBUS. Test defaults before loading firmware. |
| [LSM6DSO32X](https://www.st.com/resource/en/datasheet/lsm6dso32x.pdf) | GP4–7 SPI0 RX, CS, SCK, TX. GP10 INT1. Verify ID 0x6C, gravity, axis mapping, clipping flags and FIFO. U5 is rotated 90° clockwise from the land drawing. |
| [BMP581](https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmp581-ds004.pdf) | GP18/19 I²C1 and GP11 interrupt. Address 0x46, expected ID 0x50. Measure supply ramp ≥10 µs, rise times, pressure offset and temperature. Leave port open. |
| [ESP32-C3-MINI-1](https://documentation.espressif.com/esp32-c3-mini-1_datasheet_en.pdf) | GP16 TX to module RX and GP17 RX from module TX. GP15 controls EN. Release GP14 high impedance for normal boot. Test radio shutdown, UART, independent logging after link loss and installed range. |
| Controls | GP12 unused, GP13 sense enable, GP26 ADC0. GP21–24 drive four indicators. Check BOOT and RUN pads, USB boot, 12 MHz crystal and the full flash density. |
| Debug | GP8/9 UART1, GP25 spare and dedicated SWD. Use the custom [service pad map](../fab/assembly.pdf). J3.1 is voltage sense only. |

J3 is marked V O I C D B G R P. In order these mean voltage reference, UART output, UART input, SWCLK, SWDIO, BOOT, ground, RUN and GP25. Use momentary connections to ground for BOOT and RUN. Hold BOOT while pulsing RUN low to select the USB loader. Release BOOT afterward.

Compare sensor offsets and continuity before and after forming. Check harness support, antenna clearance, vibration and temperature. Independent review and a measured prototype remain necessary.
