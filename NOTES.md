# Velocity Flex 2350 v2

Passive logging and telemetry only. The 2024 outline was 43 × 43 mm per the supplied specification. The new 43 × 80 mm outline keeps the width and adds 37 mm for a reinforced radio island, a static bend and a copper-free antenna end. Confirm the enclosure before fabrication.

| 2024 problem | Revision 2 change |
| --- | --- |
| 5 V LDO on the intended 3.3 V rail | A BQ24074 power path feeds a TPS63020 buck-boost. R47 and R48 set 3.278 V nominal. The fixed TPS63021 showed zero JLC stock. |
| Isolated NINA grounds | ESP32-C3-MINI-1-N4 on the common ground plane, including all 22 numbered ground terminals and all nine pad 49 lands. The stocked N4 is an older NRND variant. |
| Four unwired LEDs and floating buttons | GPIO21–24 each drive a red LED with a 1 kΩ return. BOOTSEL pulls the flash select branch low through 1 kΩ. RUN has a pull-up, capacitor and grounded switch. |
| Miswired, discontinued MPU-9250 | LSM6DSO32TR six-axis SPI IMU with ±32 g range and interrupt. It has no magnetometer. BMP581 uses I²C with one set of pull-ups. |
| Sub-3 mil clearances | 0.10 mm minimum track and space, 0.15 mm exposed pad to unrelated track, 0.30 mm copper to outline, grouped coverlay windows and a 0.50 mm minimum retained web. |

The design retains the RP2350A and 16 MB flash. The adjustable regulator adds two resistors and one feedback net to the proposed design, giving 105 references and 73 named nets. The [assembly drawing](fab/assembly.pdf) shows the L1 dot at pad 1 on the 1V1 side, following Raspberry Pi's reference CAD.

**Fabrication hold.** Check [supplier and prototype requirements](docs/fabrication.md) before release. J2 pin 1 is positive. There is no reverse-battery protection. RT1 needs separate installation and temperature qualification on the pack.
