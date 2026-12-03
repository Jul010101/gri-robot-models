# Coverage handoff — 3 December 2026

## Status: PARTIAL

Live database reconciliation: 2,052 published listings, **192 with published 3D**.
Since the A3 Ultra complaint, seven additions are published: A3 Ultra, Reachy 2,
and RealSense D405, D415, D435, D435i and D455. Five of these are cameras,
not complete robots. D435i passed both reviews and publication; its first
post-publication smoke check raised an SSL handshake timeout. The separate
retry **passed** for version `1cf5ebf489e8`, including the public page,
GLB download, preview and front image.

Nine new targeted requests were sent through GRI HighLevel, covering 27 named
listings. See `registry/coverage-outreach-2026-12-03.json`; do not resend.

## Remaining queue

- 1,798 source audits pending (not evidence of unavailable sources).
- 27 listings awaiting the new manufacturer requests.
- 34 linked to earlier permission or identity requests.
- Fourier GR-1 held for independent corresponding-source verification.

GR-1 passed visual, identity and specification checks. Its final source capsule
was independently rebuilt to byte-identical GLB output, but the evidence
reviewer's text tools cannot inspect binary STL members. Two evidence reviews
remain uncertain. The source gate has not been overridden and GR-1 is not live.
The last publication run also stopped because the site's health probe timed out.

## Verification and saved work

139 Python tests and five viewer tests passed; targeted viewer ESLint passed.
All six additions after A3 Ultra passed publication smoke checks. Website viewer
and licence changes were deployed through Vercel CLI; browser verification was
unavailable. Toolkit commits include `7409c17` and `b2d7390`; website commits
include `8d22e53` and `8717ea5`.

## Exact resume point

1. Recheck site health before more publication; D435i's retry succeeded,
   resolving its post-publication verification.
2. Enable independent byte-level verification of GR-1's exact source capsule
   and all URDF mesh references. Existing reports are
   `review/fourier-gr-1/source-completeness-audit.json` and
   `review/fourier-gr-1/source-rebuild-audit.json`. Rerun the source evidence gate
   only after the reviewer can inspect the missing evidence.
3. Continue exact-source audits from `registry/coverage-queue.json`, prioritizing
   complete robots with clean official sources. No credible eventual import
   count is established for the unaudited remainder.
4. Monitor existing manufacturer replies without duplicate outreach. No retry
   scheduler was added in this task.

No further owner confirmation is needed within the approved scope. NC assets
remain excluded; CC BY-SA publication still requires its own compliance path.
Working copies remain under `worktrees/models-coverage-batch` and
`worktrees/models-a3-notice` with runtime assets; other sessions' main-checkout
changes were preserved.
