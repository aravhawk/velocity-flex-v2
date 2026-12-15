# Velocity Flex 2350 · revision 4

The 43 × 41 mm outline and two flat islands carry over from revision 3. Use the [revision 4 quote sheet](docs/quote.md), [BOM](fab/BOM.csv), [Gerbers](fab/velocity-flex-v2-gerbers.zip) and separate [rear FR4 layer](fab/velocity-flex-v2-B_FR4_0.40.gbr) together.

| Consequence | Finding and change |
| --- | --- |
| High, possible electrical damage | The bare battery pads had no protection against swapped leads. Q1 now blocks a reversed cell on an otherwise unpowered board. A protected pack and external disconnect are still required. |
| High, assembly yield | A ground pour reached a shared flash opening. Other windows lacked clearance. The plot check now includes the filled ground polygons and the board gives them more clearance. |
| High, sensor performance and soldering | A via and routing under the IMU, traces under the pressure sensor and exposed copper between lands conflicted with the package guidance. Both sensor escapes changed. Top pours and vias are excluded. The IMU stencil now prints 81% of land area. |
| Medium, measurement | The disabled battery monitor left a divider drawing current. Its high source impedance also made the reading sampling-rate dependent. The switch now feeds a lower-resistance divider with a reservoir at the ADC node. |
| Medium, power and assembly margin | Shortened the VINA bypass loop, improved the core regulator ground return, cleared the inductor area and reduced the module centre-pad paste to limit float. |
| High, wrong build or unavailable parts | Updated the stack, formed sections and fab data to the quoted process. Changed purchasing lines with missing or depleted stock, matched the placement file, and included supplier minimums. |

The [electrical checks](docs/electrical.md) and [fit analysis](docs/fit.md) define the first-board tests. Neither the hinge nor radio performance in the folded assembly has been qualified.

## Earlier versions

Revision 2 extended the original 43 × 43 mm board to 80 mm to fit the components. Revision 3 arranged the islands side by side. It introduced the fixed 3.3 V supply, SPI motion sensor, pressure sensor and bare service contacts. The power switch and charger remain external. This board records measurements only.
