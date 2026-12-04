# MiR250 readiness audit — 2026-12-04

Decision: HOLD original pinned assembly for substantive visible scanner mismatch.
This is not a revision-name hold, a prohibition on static exteriors, or a rejection
of ordinary primitive-wheel simplification.

## Exact source and maker identity

GRI slug: mir-mobile-industrial-robots-mir250.
Source: DFKI-NI/mir_robot at 0f32785392019e19dc8919e573f63ab3c85b5c0c,
mir_description/urdf/mir.urdf.xacro with mir_type:=mir_250.
The maker is Mobile Industrial Robots; DFKI explicitly identifies its work as
an unaffiliated community project. Source closure: Xacro expands; all five
unique referenced visual/collision STL payloads parse. Original bytes retained.

Live maker specs:
https://mobile-industrial-robots.com/products/robots/mir250/specifications
Live listing photo and its source metadata retained in live-listing.json.
Maker-authored July 2020 user guide, v1.1, page 13, retained from distributor:
https://download.astor.com.pl/dokumentacja/Mobile%20Industrial%20Robots/Roboty%20MIR/MiR250/Podr%C4%99czniki/mir250-user-guide-11-en.pdf

Both current maker specs and that historical guide explicitly identify two
nanoScan3 scanners. Page 13 labels their exposed opposite-corner locations.
The listing photo corroborates compact scanner windows below the top plate.

## Original transforms and physical scale

Independent traversal of expanded URDF at zero joint positions:
- Ground/base_footprint is z=0; wheel bottoms are z=0 within floating-point noise.
- Base visual mesh footprint: 800.330 x 580.330 mm; top z=303.046 mm.
- Maker nominal overall dimensions: 800 x 580 x 300 mm.
- Whole source assembly is 307.124 mm high, specifically due to scanner meshes.
- Base-link mesh minimum z=34.336 mm is shell clearance, NOT overall model height.
  Maker ground clearance is 25–28 mm; the lowest relevant physical underbody
  feature is not established simply by taking the shell minimum.
- The nonvisual `surface` attachment frame is z=352 mm, a stale value; it does
  not define actual top geometry. It must not be used as a height measurement.
- Drive-wheel cylinders: diameter 200 mm. Four caster-wheel cylinders:
  diameter 125 mm. These match the cited maker specification PDF dimensions
  found in initial research; primitive wheels omit tread/hub detail.
- Caster supports reuse the older MiR100 package geometry. Exact hardware
  equivalence remains unverified; the maker shows swivel wheels with foot guards.

## Scanner mismatch is geometric, not just a filename

Both scanner visuals call sick_s300 but load sick_lms-100.stl, introduced in
2018, before the MiR250 mesh addition in 2022. They receive a pi X rotation,
then original front/rear link transforms; no audit repositioning or rescaling.
Each scanner's world z envelope is 154.855–307.124 mm. Their actual triangles
extend ABOVE the entire base visual maximum (303.046 mm), producing exposed
protrusions above the top plate. The original assembly comparison highlights
scanner triangles in red for identification only. Matplotlib projection can
have depth-sort artifacts; numerical transformed bounds independently establish
the protrusions. Maker imagery shows no such top-plate protrusions.

The source scanner is approximately 152.269 mm tall and is not simply a
cylinder approximation of the documented compact nanoScan3 housing. Calling
the model static, recoloring it, or disclosing a missing revision does not fix
this incorrect component/exterior. Do not delete, shrink, relocate, or invent
scanner geometry to obtain a pass.

## Rights evidence

The pinned repository retains complete BSD-3-Clause terms, copyright
"2018-2026, Martin Günther (DFKI GmbH) and contributors". mir_description
declares BSD-3-Clause and its CMakeLists installs meshes as part of the package.
No conflicting asset-specific terms were found in this bounded source audit.
This is positive package-level licence coverage evidence, not proof of maker
CAD authorship.

History:
- 592396caa28f27bbdb670227dbabceae741dfb2d, 2022-06-01, Martin Günther:
  "Add mir_250 meshes". Only the two base STL files were added.
  Full contemporaneous LICENSE retained: copyright 2018 DFKI GmbH, BSD terms.
- 9db51b05ba261d760b11b0c14b3de560d42899c3, 2018-06-29, Martin Günther:
  "urdf: Replace by Mobipick's version", includes scanner/caster files.
  Historical package.xml retained; root LICENSE fetch at this commit returned
  HTTP error. No conclusion that later licensing is invalid follows.
- STL metadata identifies Blender exports / VCG, not an original CAD author.
  Commit messages do not explain imported mesh authorship or third-party rights.

If proceeding later, preserve both current full licence and historical source
notices. Source/binary redistribution notice retention and nonendorsement
conditions apply. Geometry provenance remains an evidence gap, not an
established infringement or reason to disregard the express BSD package grant.

## Minimum evidence to resume

1. An attributable licensed corrected upstream MiR250 assembly with the actual
   nanoScan3 exterior and original mounting transforms, or verifiable source/
   maker evidence establishing that the retained geometry accurately represents
   actual hardware without the proven protrusions. Merely asserting "scanner
   simplification" is insufficient.
2. Resolve the imported base/scanner/caster mesh provenance from source history
   or an existing author statement and preserve applicable notices. No outreach
   was performed.
3. Recheck corrected assembly against retained maker photo/manual, including
   caster foot guards and ground clearance. Primitive wheel detail can be
   explicitly limited in a static exterior; no blanket full-CAD requirement.

No catalog/package/project changes made. Scratch renders are audit evidence,
not toolkit builds or independent reviews.
