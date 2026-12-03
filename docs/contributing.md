# Contribution strategy and manufacturer workflow

## Open registry

- This toolkit is the public repo
  [`global-robot-index/robot-models`](https://github.com/global-robot-index/robot-models) (public since
  30 Nov 2026; Apache-2.0 for our code, CC BY 4.0 for GRI's data, every package keeps its source
  licence). Built binaries are release assets, manifests and `catalog.py` are versioned.
- Anyone can propose a package with a pull request that adds one `catalog.py` entry pointing to
  a pinned public source. CI runs `build` + `pytest` + validation; a GRI reviewer checks identity,
  variant, licence and the preview before merging; the site still publishes as review first.
- `registry/inventory.json` is regenerated weekly so people can see which robots still lack a
  model.

## Upstream contributions (only with Julien's approval)

| Target | What we could give back | Status |
|---|---|---|
| MuJoCo Menagerie | MJCF for maker descriptions we already import (e.g. Doosan, Techman, Dobot, Booster K1) with tuned visuals | not submitted |
| robot_descriptions.py | new entries for official maker repos (Deep Robotics, LinkerBot, Booster, Dobot, Techman, Rokae, FANUC CRX) | not submitted |
| maker repos | missing/ambiguous licences and source defects | Permission/identity requests sent 2 Dec; see `docs/permission-requests.md` and `registry/permissions.json`. Nine additional targeted HighLevel source requests sent 3 Dec; see `registry/coverage-outreach-2026-12-03.json`. Code-fix PRs are separate. |

GRI never depends on acceptance upstream: the catalog points at pinned commits and keeps working.

### Source and licence policy (owner approval, 3 December 2026)

Accurate manufacturer exterior-only models are acceptable with explicit
limitations and no invented motion or internal structure. Non-commercial
licences remain excluded. GPL/CC BY-SA can be accepted with their obligations
fulfilled; approval is not a blanket licence-policy override.

The implemented GPL path requires a per-package public corresponding-source
archive, local and remote hash/size validation, retained licence/notices, and
an independent `corresponding_source_complete` pass bound to the current
manifest and packet. Archive inventories alone are not proof of completeness.
The GLB's README links its corresponding source next to the model download.
CC BY-SA needs its own applicable attribution/share-alike checks; the new
GPL-specific code does not automatically approve it.

Requests sent through HighLevel are recorded with `highlevel:<id>` and exact
listing slugs. Check both permission and coverage-outreach registries before
new contact. Neither a request nor a reply makes a listing manufacturer-verified.

## Manufacturer workflow

1. **Entry points** (to build): "Add or improve your 3D model" on `/for-manufacturers` and on
   every robot page without a model; the existing lead form records maker, robot, contact.
2. **What we ask for**, in order of preference: public URDF/MJCF repo link; STEP of the external
   shell + kinematic description; photos for a Level 1–2 model as last resort.
3. **Rights**: a short written grant (licence choice: an open licence, or a "display on GRI +
   embed" licence that we record as `license_info` with the signed grant stored privately).
4. **Pipeline**: same 14 steps; origin `maker`, fidelity 3 or 4; the maker gets a private preview
   link (review dashboard row) and must approve before go-live.
5. **Configurator data**: editions, options and prices come only from the maker's documents
   (see the website's `docs/configurator.md`); a 3D file never creates an option.
6. **Embeddable viewer** (live 30 Nov 2026): `/embed/<locale>/<slug>/3d` shows the same viewer,
   model, source and licence notice as the robot page, in a bare noindex page that any site may
   frame (the `/embed/*` frame-ancestors exception already used by the spec card). The snippet is
   offered as "Embed 3D model" in the robot page's "Cite this page" box, with a plain link to the
   robot page under the iframe. On phones and Data Saver it shows the still image until tapped.

## Reviewer checklist

Identity and variant · scale and height vs spec · colours plausible · component groups right ·
explode only separates real links · joints move the right way within limits · licence covers
meshes · source pinned · no AI used (or labelled).
