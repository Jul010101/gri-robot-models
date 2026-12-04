# Bounded AMR continuation — 2026-12-04

Baseline supplied by parent: 217 live models / 2142 published listings.
No fresh database census in this slice. Read-only project access; scratch only.

## MiR250

Hold preserved. No attributable corrected whole assembly established in:
- All nine nondefault upstream branch heads, representing five unique commits.
  Each inspected scanner macro still references sick_lms-100.stl.
  Full refs/pins in branches.json and bounded-results.json.
- Both open PR heads returned by GitHub: #96 Galactic development,
  774934a81b4b171a9124273cfb7a5950752e5e12; #78 architecture docs,
  d2d12d90d6e8dff1ed88d103636eef8efae1fc76. Both retain LMS100.
- Eight most recently pushed default branches among the first 100
  newest-created forks returned by the forks API. This does NOT inspect all
  forks, all fork branches, or all historical commits. Sample:
  oscar-lima, Shivansh2703, orka375, KeerthiSagarSN, daoran, wicanr2,
  PeterWANGHK, jagmohanmeher1. Pins and retained scanner/assembly text hashes
  are in bounded-results.json. No nanoScan correction established.
- Search-returned AmmarAlbakri/mir_robot at
  b2b4521251c33ca414de07895bbb6b44e7bfc510 retains LMS100.
- giangalv/MIR_250 at d622d84ab6421497b2b2052a9646f948ad7b9066:
  mir_250_v1.urdf.xacro instantiates sick_s300 twice, whose visual/collision
  geometry remains sick_lms-100.stl. Tree and original Xacros retained.

Searches: github "mir_robot" "nanoscan"; github "mir250" "nanoscan3" URDF.
No guessed mounting, standalone sensor substitution, or source modification.
Existing geometric evidence remains in sibling gri-mir250-audit/READINESS.md.

## Three previously pending AMR listings

Confirmed all three queue rows were source_audit_pending, with null source,
blocker and outreach; no OTTO matches in the scoped docs search.

### otto-motors-otto-100
Source: https://github.com/boxer-cpr/boxer
Default branch noetic-devel; pin 6998d896ba8bf99740824cc8b23efbff6551951b.
Entry: boxer_description/urdf/boxer.urdf.xacro.
Full root BSD-3-Clause, copyright 2021 Boxer, retained.
Package describes Boxer 2.4 URDF/STLs. BOXER_PC=0 is an authentic supported
configuration, but removing the backpack does not establish exact OTTO 100.
Official Clearpath guide:
https://www.clearpathrobotics.com/assets/guides/noetic/boxer/BoxerOverview.html
Explicitly identifies Boxer as a collaboration with OTTO and says its top
plate is thicker/heavier and has different mounting holes. This is a documented
physical difference, beyond cosmetic paint. URDF lines 62–66 state the top
plate remains fused into chassis STL; its TODO requests separation.
Disposition: exact-identity hold on this source route. Need an attributable
original OTTO 100 deck/whole-assembly variant or evidence that the actual mesh
is OTTO-specific despite the Boxer description. Do not shave/replace deck.
Mesh closure not claimed; identity blocker established before full conversion.
Direct guide HTTP fetch returned 403; webfetch successfully read official page.

### otto-motors-otto-600
### otto-motors-otto-1500
Source: https://github.com/RobotecAI/o3de-otto-robots-gem
Pin: 355da0c819ba68dfa0d982a77fb89a22692d3c46.
README and NOTICE explicitly attribute original files to OTTO Motors.
Assets: OTTO600 lifting platform; OTTO1500 v2 basic and lifting platforms.
README: physical structure developed independently; actual design not public.
Source explicitly omits some sensors, including 1500 MicroScan3 and perception
cameras, and 600 perception cameras. These limitations are not independently
interpreted as licence failures.
Decisive rights evidence: LICENSE.txt lines 10–15 applies CC BY-NC 4.0 to
Assets and workspace meshes. Apache-2.0 OR MIT applies to code/ROS description
packages EXCEPT meshes. NOTICE corroborates; README release 3.0.1 expressly
records fixed licensing inconsistencies.
Disposition: this maker-supplied engineering source is not an eligible
commercial redistribution route under its current asset grant. No permission
request sent. Need an existing broader asset grant or separate eligible source.
Do not use an older ambiguous licence state to bypass explicit current terms.
No complete mesh/texture closure claimed because rights gate fails first.

These are bounded source dispositions, not claims that other sources do not exist.
