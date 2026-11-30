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
| maker repos | issues/PRs: missing LICENSE files (FAIR Innovation, JAKA, AUBO, EngineAI), broken DAE headers (Doosan H2017), relative `meshdir` in Doosan MJCF | not submitted |

GRI never depends on acceptance upstream: the catalog points at pinned commits and keeps working.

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
