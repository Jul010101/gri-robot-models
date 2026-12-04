# ROBOTIS HX5-D20-MRT — independent-review candidate

Right-hand, XM335, tactile-fingertip configuration. This package is not publication approval.

## Source and licence

- Maker: [ROBOTIS-GIT/robotis_hand](https://github.com/ROBOTIS-GIT/robotis_hand).
- Pin: `7730b76bbac51786b122023a7ab2afc17afc7d12`.
- MJCF: `robotis_hand_description/mujoco/hx5_d20_rev2/hx5_d20_right.xml`.
- Corresponding URDF macro: `robotis_hand_description/urdf/hx5_d20_rev2/hx5_d20_right.urdf.xacro`.
- Apache-2.0, repository `LICENSE`; the description package also declares Apache 2.0.
  No nested licence or NOTICE override was found in the pinned tree.
- All 11 referenced STL files downloaded and compiled: 6,953,024 bytes, no missing files or LFS pointers.
  Nine visual mesh assets plus two palm collision assets; repeated fingers reuse meshes.

## Exact-product evidence

- [Maker product](https://robotis.us/products/hx5-d20-mrt-right-hand): HX5-D20-MRT, SKU `905-0058-000`, right.
  The product's public `.js` endpoint confirms its title and SKU; the description has a copied MLT
  component-list label, so that label is not used as identity evidence.
- [Maker drawing download 2239](https://en.robotis.com/service/download.php?no=2239) supplies `HX5-D20-MRT.pdf`, titled HX5-D20-MRT, dated 2025/11/20.
- [Pinned maker hardware documentation](https://github.com/ROBOTIS-GIT/docs/blob/d9eac762787b10f3bfe00309be1704bb24a814f5/docusaurus/docs/systems/hx5_d20/specifications/hardware.mdx) shows `hx5_d20_rev2.png`.
  Its lineup diagram explicitly decodes M=XM335, L=left, R=right, T=tactile.
- [Pinned maker resource page](https://github.com/ROBOTIS-GIT/docs/blob/d9eac762787b10f3bfe00309be1704bb24a814f5/docusaurus/docs/systems/hx5_d20/resources/open_source.mdx) links rev2 MJCFs and both named SKU drawings.
- CPU-rendered geometry matches the drawing's handedness, palm and thumb arrangement. At zero joint position,
  height/depth are 243.03/65.42 mm versus drawing 243/65.4 mm. Index/ring/little PIP heights are
  161.75/163.75/144.75 mm, matching the drawing; middle is 169.53 versus 169.5 mm.
  Finger inter-joint distances are 35.5 mm.

## Interpretation and limitations

`rev2` is the maker's source-geometry revision. Rev1 has different thumb origins and kinematics;
it is not treated as merely a renamed export. No evidence establishes a separately marketed retail
generation. Identity is tied to the current maker documentation and SKU-specific drawing, not every historical unit.

Native MuJoCo compilation gives 20 hinge joints, 20 position actuators, and no equality/mimic constraints.
The viewer preserves independently articulated fingers; it does not simulate tactile sensing or force performance.
Source joint limits use rounded radians, not exact integer-degree specifications.

The model is not manufacturing CAD: its spread width is 208.5 mm versus drawing 209.5 mm.
Source inertial mass is about 0.920 kg, versus shop 0.970 kg and manual 1.000 kg.
The separately illustrated wrist-frame set and supplied cables/accessories are not included.

Build with `python -m gri_models.build =robotis-hx5-d20-mrt`.
See `manifest.json`, `LICENSE`, `model.glb` and `preview.png` for the generated package.
