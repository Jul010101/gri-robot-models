"""Group bodies into the parts shown in the viewer (head, arm, leg, ...).

Rule-based on body names and the kinematic tree; per-model overrides win. The part keys must exist
in the website's part dictionary (src/components/site/parts.ts) so labels are translated.
Geometric/AI segmentation of fused meshes is a separate step (see docs/ai-segmentation.md).
"""
from __future__ import annotations

import re

# part -> spec fields shown on hover (keys of the GRI spec taxonomy)
FIELDS = {
    'humanoid': {'head': ['compute'], 'torso': ['runtime_h', 'battery_swappable', 'compute'],
                 'arm': ['payload_kg', 'peak_joint_torque_nm', 'dof_total'], 'hand': ['dof_hand', 'payload_kg'],
                 'leg': ['walking_speed_ms', 'actuation', 'locomotion', 'peak_joint_torque_nm'], 'foot': ['locomotion'],
                 'base': ['locomotion', 'runtime_h']},
    'quadruped': {'head': ['max_slope_deg'], 'body': ['runtime_h', 'payload_kg', 'weight_kg'],
                  'leg': ['max_speed_ms', 'max_step_cm', 'dof'], 'foot': ['max_slope_deg', 'max_step_cm']},
    'cobot': {'base': ['mounting', 'controller'], 'arm': ['joint_speed_dps', 'dof', 'force_sensing'],
              'wrist': ['repeatability_mm', 'max_tcp_speed_ms'], 'flange': ['payload_kg', 'reach_mm']},
    'dexterous-hand': {'thumb': ['active_dof', 'fingertip_force_n'], 'fingers': ['dof', 'fingertip_force_n', 'tactile_sensing'],
                       'palm': ['grip_force_n', 'payload_kg', 'tactile_sensing'], 'wrist': ['drive', 'weight_kg']},
    'mobile-manipulator': {'arm': ['payload_kg', 'reach_mm'], 'base': ['base_payload_kg', 'runtime_h'],
                           'gripper': ['payload_kg'], 'head': [], 'torso': []},
}
# categories that share a part scheme
SCHEME = {'industrial-arm': 'cobot', 'industrial-robot': 'cobot', 'robot-arm': 'cobot', 'gripper': 'dexterous-hand'}


def scheme(cat: str) -> str:
    return SCHEME.get(cat, cat)


def classify(cat: str, name: str, depth: int, maxdepth: int) -> str:
    cat, n = scheme(cat), name.lower()
    if cat == 'humanoid':
        if re.search(r'chest', n): return 'torso'
        if re.search(r'head|neck|camera|lidar|eye|^h[12]$', n): return 'head'
        if re.search(r'hand|finger|thumb|palm|index|middle|ring|pinky|little|gripper|_th_|_ff|_mf|_rf', n): return 'hand'
        if re.search(r'ankle|foot|toe|sole', n): return 'foot'
        if re.search(r'hip|knee|thigh|calf|shin|leg|tibia|femur', n): return 'leg'
        if re.search(r'shoulder|elbow|wrist|arm|forearm|clavicle|^a[lr]\d', n): return 'arm'
        return 'torso'
    if cat == 'quadruped':
        if re.search(r'foot|toe', n): return 'foot'
        if re.search(r'hip|thigh|calf|knee|leg|shank|haa|hfe|kfe|abad|_uleg|_lleg|_hip', n): return 'leg'
        if re.search(r'head|camera|face', n): return 'head'
        return 'body'
    if cat == 'cobot':
        if re.search(r'gripper|finger|knuckle|jaw', n): return 'gripper'
        if re.search(r'hand|flange|tool|ee|tcp|end', n) and depth >= maxdepth - 1: return 'flange'
        if depth == 0: return 'base'
        if depth >= maxdepth: return 'flange'
        if depth >= maxdepth - 2: return 'wrist'
        return 'arm'
    if cat == 'dexterous-hand':
        if re.search(r'th(proximal|middle|distal|base|hub)|thumb|_th', n): return 'thumb'
        if re.search(r'ff|mf|rf|lf|finger|index|middle|ring|little|pinky', n): return 'fingers'
        if re.search(r'palm', n): return 'palm'
        if re.search(r'wrist|forearm|flange|mount|adapter', n): return 'wrist'
        return 'palm'  # the hand's base link (base_link, hand_base, ability_hand...) is the palm shell
    if cat == 'mobile-manipulator':
        if re.search(r'gripper|finger|grasp|hand', n): return 'gripper'
        if re.search(r'head|pan|tilt', n): return 'head'
        if re.search(r'torso|lift|mast|column', n): return 'torso'
        if re.search(r'arm|shoulder|elbow|wrist|telescop', n): return 'arm'
        return 'base'
    return 'body'


LIMBS = {'arm', 'leg', 'hand', 'foot', 'gripper', 'head', 'fingers', 'thumb'}
# part a link falls back to when its name says nothing
DEFAULT = {'humanoid': 'torso', 'quadruped': 'body', 'mobile-manipulator': 'base', 'dexterous-hand': 'palm'}


def _refine(cat: str, out: dict[str, str], parent: dict[str, str | None], fixed: set[str]) -> None:
    """Link names are inconsistent (Shank_Left, end_effector_link, rubber_tip...); use the tree as
    well: an unnamed link hanging off a limb belongs to that limb, and a humanoid link that carries
    two or more finger links is the palm."""
    kids: dict[str, list[str]] = {}
    for k, p in parent.items():
        if p is not None:
            kids.setdefault(p, []).append(k)
    for _ in range(4):
        for k in out:
            p = parent.get(k)
            if k in fixed or p is None or p not in out:
                continue
            if out[k] == DEFAULT[cat] and out[p] in LIMBS:
                out[k] = out[p]
            if cat == 'humanoid' and out[k] == 'arm' and sum(out.get(c) == 'hand' for c in kids.get(k, [])) >= 2:
                out[k] = 'hand'


def _forearm(out: dict[str, str], sizes: dict[str, float], fixed: set[str]) -> None:
    """Arms are classified by depth, so on arms whose forearm rolls at joint 4 (FANUC CRX, Doosan,
    UFACTORY Lite 6) the long forearm would be called 'wrist'. A 'wrist' link at least twice as long
    as the smallest wrist link and half as long as the longest arm link is the forearm."""
    wrists = [k for k, p in out.items() if p == 'wrist' and k in sizes]
    arm = max((sizes[k] for k, p in out.items() if p == 'arm' and k in sizes), default=0.0)
    if len(wrists) < 2 or not arm:
        return
    small = min(sizes[k] for k in wrists)
    for k in wrists:
        if k not in fixed and sizes[k] >= 2 * small and sizes[k] >= 0.5 * arm:
            out[k] = 'arm'


def assign(cat: str, names: dict[str, str], gdepth: dict[str, int], overrides: dict[str, str] | None = None,
           parent: dict[str, str | None] | None = None, sizes: dict[str, float] | None = None) -> dict[str, str]:
    """body key -> part. overrides: {regex on body name: part}; parent: geometry-tree parent (body keys);
    sizes: largest extent of each body's geometry in metres."""
    maxd = max(gdepth.values(), default=0)
    out, fixed = {}, set()
    for k, nm in names.items():
        part = next((p for rx, p in (overrides or {}).items() if re.search(rx, nm, re.I)), None)
        if part:
            fixed.add(k)
        out[k] = part or classify(cat, nm, gdepth[k], maxd)
    if parent and scheme(cat) in DEFAULT:
        _refine(scheme(cat), out, parent, fixed)
    if sizes and scheme(cat) == 'cobot':
        _forearm(out, sizes, fixed)
    return out
