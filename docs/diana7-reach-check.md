# Diana 7 reach comparison — 4 December 2026

Independent source FK inspection found that the apparent 1034.6 versus 923 mm
reach discrepancy compares different endpoints. No geometry was rescaled.

For the pinned source `b7c51d45ffa77602676b8536c0a0e7cbd0ffb3e6`:

- Zero-pose J2 shoulder: (0, 0, 285.6) mm.
- J4 elbow: (65, 0, 744.2) mm.
- J6 wrist pivot: (0, 0, 1199.6) mm.
- Flange: (−87, 0, 1316.5) mm.
- Zero-pose shoulder-to-flange distance: 1034.5646 mm, not maximum reach.
- Maximum shoulder-to-J6 radius:
  `hypot(458.6, 65) + hypot(455.4, 52.8 + 12.2) = 923.1989 mm`.
  Independently calculated joint angles in degrees
  `[0, 81.932875, 0, 16.190181, 0, 0, 0]` attain this bound within limits.

Maker drawing page 2 has 285/458/455 mm shoulder/elbow/wrist spans. Its workspace
top is 1208 mm, consistent with 285 + 923. Source maximum wrist elevation is
1208.7989 mm. This supports a wrist-reference interpretation, but the sheet does
not explicitly define a flange/TCP reach convention.

The maker PDF says 26 kg; the Chinese maker page
https://www.agile-robots.cn/product/3 says 28 kg, matching the listing. PDF
metadata dated 2024-03-26 does not establish a specification revision or justify
overwriting 28 kg.

Source joint velocities are 170/150/150/150/180/180/220 degrees per second.
Both maker references state 170/170/170/170/210/210/210. Preserve the source
values and disclose that they are description-file limits, not verified
hardware maxima.

This diagnostic is supporting evidence, not independent publication approval.
Original drawing and conversion records are retained under
`review/agile-robots-diana-7/sources/`.
