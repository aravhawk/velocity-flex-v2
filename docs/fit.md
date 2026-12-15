# Formed logger fit

Both bores clear the nominal populated board in the poses below. **The 24.8 mm fit depends on the supplier accepting a tight static bend and a short transition.** Verify with a formed coupon and a populated assembly before release. All lengths are mm.

Orient the 41 mm axis along the bore. Keep both islands flat, components facing each other, FR4 facing the wall. Form the bare hinge once around an axis parallel to the tube. Choose one pose before assembly. The turn is the change in tangent from the flat board, with 0° flat.

| Tube ID | Inside radius | Flat lead per end | Curved span on flat X | Turn | Minimum ID for pose | Radial clearance | Opposing parts gap |
| ---: | ---: | ---: | --- | ---: | ---: | ---: | ---: |
| 24.8 | 3.00 | 0.50 | 18.50–26.00 | 140.43° | 23.362 | 0.719 | 0.715 |
| 41.6 | 8.00 | 1.00 | 19.00–25.50 | 46.21° | 40.264 | 0.668 | 5.920 |

Minimum IDs are rounded up to 0.001 for reproducibility. They apply to the stated fixed shapes at optimal centring. The provisional lower limit for inside radius is the larger of 3.0 and 15 times finished flex thickness. At nominal thickness R3 gives 25 times thickness. This is a design assumption for one static installation. The fabricator must qualify the actual copper, coverlay, bend angle, stiffener bond and transition. Never crease the board or use the tube wall to force it into shape.

## Cross-section and checks

Run `python3 tools/fit.py` from the project root. The [calculator](../tools/fit.py) prints bore centres and free-edge coordinates. Its origin is the bend centre, +Y points toward the arc midpoint, and +X points toward the radio. For the small bore, position the tube centre at (−0.783, −8.525). For the large bore use (−0.690, 0.676). The board is asymmetric.

- Flat X runs from 0 to 43. Processor and radio occupy 0–18 and 26.5–43. Assume the maximum cross-section persists for all 41 mm, including a continuous 2.8 mm component envelope on each island and a 0.40 mm rear backing to every edge. This bounds local reliefs and rounded corners. No part overhang or hardware in the hinge is allowed.
- For inside radius R, flex thickness t = 0.12 and lead L, assume the neutral axis is at mid-thickness. The turn in radians is (8.5 − 2L) / (R + t/2). Let a be half that turn. Each arc endpoint has outward normal (±sin a, cos a) and departing tangent (±cos a, −sin a).
- Multiply the normal by the radial offset and add the tangent times distance along the flat. Leads span offsets R to R + t and distances 0 to L. Islands span offsets R − 2.8 to R + t + 0.40 and distances L to L + island width. Checking all four corners of each rectangle also bounds every edge and interior point.
- For turns up to 180°, the entire arc projects to nonpositive distance along each departing tangent. Each lead and island therefore clears the arc except at the intended join. All corners on each side must remain strictly on their own side of X = 0. The closest opposing island corners occur at the hinge ends, separated by 2[(R − 2.8) sin a + L cos a]. This also checks the side walls between the free ends and hinge.
- The smallest circle enclosing the corners gives a lower bound from its supporting pair or triple. For that centre, the farthest point on either arc is an endpoint or lies directly opposite the centre. Add any such extrema and repeat until the upper and lower radii agree within 1e−8 mm. This numerical tolerance says nothing about manufacturing precision.

## Installation limits

See the [generated results](../reports/fit.txt). For the smaller bore, R3.10 with 0.60 leads needs 24.260 ID, leaving just 0.270 radial clearance. R3 with 1.00 leads needs 25.635 ID. R3.80 with 0.50 leads needs 27.594 ID. If longer transitions or gentler bends are required, revise the geometry before using the small tube.

The margins assume a circular, unobstructed bore and exact forming. Measure minimum ID along the insertion path, including seams and ovality. Budget for position error, springback, actual flex and adhesive thickness, stiffener registration, component and solder height, retention and insulation. Check wires, strain relief, battery and end clearance separately. Support both flats without loading the hinge or parts. Verify installed radius, clearance, continuity and radio performance after installation.
