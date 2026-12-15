# Velocity Flex 2350 · revision 4

The 43 × 41 mm outline and two flat islands carry over from revision 3. Use the [revision 4 quote sheet](docs/quote.md), [BOM](fab/BOM.csv), [Gerbers](fab/velocity-flex-v2-gerbers.zip) and separate [rear FR4 layer](fab/velocity-flex-v2-B_FR4_0.40.gbr) together.

| Consequence | Finding and change |
| --- | --- |
| High, possible electrical damage | The bare battery pads had no protection against swapped leads. Q1 now blocks a reversed cell on an otherwise unpowered board. A protected pack and external disconnect are still required. |
| High, USB disconnect | A steering diode could let the USB pull-up keep VBUS detection active after unplugging. D1–D3 now clamp each line independently to ground. |
| High, core supply | Core load current passed through the narrow regulator sense route. The feedback trace now ends at C7 and a separate rear feed supplies DVDD. |
| High, assembly yield | Ground fill encroached on the flash opening and shared solder windows. The board now keeps the pour clear and checks the filled polygons. Larger 0603 parts at C6 and C7 improve end overlap without exposing the switch node. |
| High, sensor performance and soldering | A via and routing under the IMU, traces under the pressure sensor and exposed copper between lands conflicted with the package guidance. Both sensor escapes changed. Top pours and vias are excluded. The IMU stencil now prints 81% of land area. |
| Medium, measurement | The disabled battery monitor left a divider drawing current. Its high source impedance also made the reading sampling-rate dependent. The switch now feeds a lower-resistance divider with a reservoir at the ADC node. |
| Medium, power and assembly margin | Shortened the VINA bypass loop, improved the core ground return, cleared ground under L1, added covered return vias at U2 and U4 and local radio capacitance, and reduced module centre-pad paste to limit float. |
| Medium, printing | The legend was too close to a capacitor and two orientation dots lacked space. Moved the markings and added a check of the plotted ink against the coverlay. |
| Low, documentation | Corrected the crystal land comparison and the USB resistors’ tolerance. |
| High, wrong build or unavailable parts | Updated the stack, formed sections and fab data to the quoted process. Changed purchasing lines with missing or depleted stock, matched the placement file, and included supplier minimums. |

The [electrical checks](docs/electrical.md) and [fit analysis](docs/fit.md) define the first-board tests. Neither the hinge nor radio performance in the folded assembly has been qualified.

## Earlier versions

Revision 2 extended the original 43 × 43 mm board to 80 mm to fit the components. Revision 3 arranged the islands side by side. It introduced the fixed 3.3 V supply, SPI motion sensor, pressure sensor and bare service contacts. The power switch and charger remain external. This board records measurements only.
