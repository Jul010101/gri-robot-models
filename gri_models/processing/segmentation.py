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
                 'leg': ['walking_speed_ms', 'actuation', 'locomotion', 'peak_joint_torque_nm'], 'foot': ['locomotion']},
    'quadruped': {'head': ['max_slope_deg'], 'body': ['runtime_h', 'payload_kg', 'weight_kg'],
                  'leg': ['max_speed_ms', 'max_step_cm', 'dof'], 'foot': ['max_slope_deg', 'max_step_cm']},
    'cobot': {'base': ['mounting', 'controller'], 'joint': ['joint_speed_dps', 'dof', 'force_sensing'],
              'wrist': ['repeatability_mm', 'max_tcp_speed_ms'], 'flange': ['payload_kg', 'reach_mm']},
    'dexterous-hand': {'thumb': ['active_dof', 'fingertip_force_n'], 'fingers': ['dof', 'fingertip_force_n', 'tactile_sensing'],
                       'palm': ['grip_force_n', 'payload_kg', 'tactile_sensing'], 'wrist': ['drive', 'weight_kg']},
    'mobile-manipulator': {'arm': ['payload_kg', 'reach_mm'], 'base': ['base_payload_kg', 'runtime_h'],
                           'gripper': ['payload_kg'], 'head': []},
}
# categories that share a part scheme
SCHEME = {'industrial-arm': 'cobot', 'industrial-robot': 'cobot', 'robot-arm': 'cobot', 'gripper': 'dexterous-hand'}


def scheme(cat: str) -> str:
    return SCHEME.get(cat, cat)


def classify(cat: str, name: str, depth: int, maxdepth: int) -> str:
    cat, n = scheme(cat), name.lower()
    if cat == 'humanoid':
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
        if re.search(r'gripper|finger|hand|flange|tool|ee|tcp|end', n) and depth >= maxdepth - 1: return 'flange'
        if depth == 0: return 'base'
        if depth >= maxdepth: return 'flange'
        if depth >= maxdepth - 2: return 'wrist'
        return 'joint'
    if cat == 'dexterous-hand':
        if re.search(r'th(proximal|middle|distal|base|hub)|thumb|_th', n): return 'thumb'
        if re.search(r'ff|mf|rf|lf|finger|index|middle|ring|little', n): return 'fingers'
        if re.search(r'palm', n): return 'palm'
        return 'wrist'
    if cat == 'mobile-manipulator':
        if re.search(r'gripper|finger|grasp|hand', n): return 'gripper'
        if re.search(r'head|camera|pan|tilt', n): return 'head'
        if re.search(r'arm|lift|shoulder|elbow|wrist|telescop', n): return 'arm'
        return 'base'
    return 'body'


def assign(cat: str, names: dict[str, str], gdepth: dict[str, int], overrides: dict[str, str] | None = None) -> dict[str, str]:
    """body key -> part. overrides: {regex on body name: part}."""
    maxd = max(gdepth.values(), default=0)
    out = {}
    for k, nm in names.items():
        part = next((p for rx, p in (overrides or {}).items() if re.search(rx, nm, re.I)), None)
        out[k] = part or classify(cat, nm, gdepth[k], maxd)
    return out
