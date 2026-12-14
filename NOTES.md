# Velocity Flex 2350 · revision 3

**43 × 41 mm flat.** The original 43 × 43 mm layout had parts outside its outline. Revision 2 kept the width and stacked the main electronics, a 10 mm hinge, a separate radio island and the antenna clearance end to end, taking the length to 80 mm. Revision 3 places the islands side by side and cuts the flat area by 48.75% from revision 2.

- The 18 mm processor side and 16.5 mm power/radio side stay flat. A bare 8.5 mm strip bends between them, with 13 curved conductors on one face and no vias, parts or pours. Teardrops reinforce selected joints off the bend. Form once, parts inward, with the 41 mm length along the tube.
- The provisional minimum inside radius is 3 mm. [Modelled sections](fab/assembly.pdf) on page 3 fit 24.8 mm and 41.6 mm bores at R3 and R8. Confirm the tight transition with JLC and a physical coupon. The [fit analysis](docs/fit.md) excludes battery, harness and mounting hardware.
- Bare service pads replace USB-C, JST-PH and the debug header. BOOT and RUN use grounded probe contacts in place of buttons. The power switch, charger, USB power path, NTC and piezo were removed. Supply a protected 1S cell through an external disconnect and charge externally. **USB data requires battery power. No reverse-polarity protection.**
- The 2024 5 V regulator mismatch is resolved by a fixed 3.3 V TPS63021. All 22 radio ground pins share GND. GP21–24 each drive a complete LED path through 1 kΩ. BOOT reaches flash select through 1 kΩ and RUN has its own pull-up and reset capacitor.
- The obsolete, miswired MPU-9250 is replaced by the SPI LSM6DSO32X with INT1 and ±32 g range. It has no magnetometer. BMP581 measures pressure. The former sub-3-mil gaps are replaced by a 0.10 mm minimum and additional rules for exposed pads and coverlay.

The [checks](reports/export.txt) cover the design files. Fabricator review, stock confirmation, firmware and a populated prototype remain outstanding.
