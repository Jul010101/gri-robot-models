"""MJCF (MuJoCo XML) importer: bodies, visual geoms and joints at the first keyframe."""
from __future__ import annotations

from pathlib import Path

import mujoco
import numpy as np
import trimesh

from ..ir import Body, Joint, Piece, RobotIR

JTYPE = {0: 'free', 1: 'ball', 2: 'prismatic', 3: 'revolute'}


def _geom(m, d, g):
    t = m.geom_type[g]
    if t == mujoco.mjtGeom.mjGEOM_MESH:
        mid = m.geom_dataid[g]
        va, vn = m.mesh_vertadr[mid], m.mesh_vertnum[mid]
        fa, fn = m.mesh_faceadr[mid], m.mesh_facenum[mid]
        v = m.mesh_vert[va:va + vn].astype(np.float64)
        f = m.mesh_face[fa:fa + fn].astype(np.int64)
    else:
        s = m.geom_size[g]
        if t == mujoco.mjtGeom.mjGEOM_BOX:
            tm = trimesh.creation.box(extents=2 * s)
        elif t == mujoco.mjtGeom.mjGEOM_SPHERE:
            tm = trimesh.creation.icosphere(subdivisions=2, radius=s[0])
        elif t == mujoco.mjtGeom.mjGEOM_CAPSULE:
            tm = trimesh.creation.capsule(height=2 * s[1], radius=s[0], count=[16, 8])
        elif t == mujoco.mjtGeom.mjGEOM_CYLINDER:
            tm = trimesh.creation.cylinder(radius=s[0], height=2 * s[1], sections=24)
        elif t == mujoco.mjtGeom.mjGEOM_ELLIPSOID:
            tm = trimesh.creation.icosphere(subdivisions=2, radius=1.0)
            tm.vertices *= s
        else:
            return None
        v, f = np.asarray(tm.vertices), np.asarray(tm.faces)
    R = d.geom_xmat[g].reshape(3, 3)
    return v @ R.T + d.geom_xpos[g], f


def _tex_mean(m, g, mat):
    """Mean texture colour seen by a geom (textures are not shipped; their average colour is)."""
    ids = np.atleast_1d(m.mat_texid[mat])
    t = next((int(i) for i in ids if i >= 0), -1)
    if t < 0:
        return None
    w, h, nc = int(m.tex_width[t]), int(m.tex_height[t]), int(m.tex_nchannel[t])
    img = m.tex_data[m.tex_adr[t]: m.tex_adr[t] + w * h * nc].reshape(h, w, nc)[..., :3].astype(float) / 255
    mid = m.geom_dataid[g]
    if m.geom_type[g] == mujoco.mjtGeom.mjGEOM_MESH and mid >= 0 and m.mesh_texcoordnum[mid] > 0 \
            and m.tex_type[t] == mujoco.mjtTexture.mjTEXTURE_2D:
        a, n = m.mesh_texcoordadr[mid], m.mesh_texcoordnum[mid]
        uv = m.mesh_texcoord[a:a + n]
        x = np.clip((uv[:, 0] % 1) * w, 0, w - 1).astype(int)
        y = np.clip((uv[:, 1] % 1) * h, 0, h - 1).astype(int)
        return img[y, x].mean(0)
    return img.reshape(-1, 3).mean(0)


def _rgba(m, g):
    mat = m.geom_matid[g]
    if mat < 0:
        return np.clip(m.geom_rgba[g], 0, 1)
    c = np.array(m.mat_rgba[mat], float)
    tex = _tex_mean(m, g, mat)
    if tex is not None:
        c[:3] *= tex
    return np.clip(c, 0, 1)


def load(path: str | Path, keyframe: int | None = 0, cfg: dict | None = None) -> RobotIR:
    """cfg: joint name -> value (rad/m), applied after the keyframe, for files that ship without a rest pose."""
    m = mujoco.MjModel.from_xml_path(str(path))
    d = mujoco.MjData(m)
    if keyframe is not None and m.nkey > keyframe:
        mujoco.mj_resetDataKeyframe(m, d, keyframe)
    for name, val in (cfg or {}).items():
        j = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_JOINT, name)
        if j < 0:
            raise KeyError(f'cfg joint {name!r} not in {path}')
        d.qpos[m.jnt_qposadr[j]] = val
    mujoco.mj_forward(m, d)

    def is_vis(g):
        # groups 3+ hold collision/debug shapes (e.g. Apollo's translucent hulls), never visuals
        if m.geom_group[g] >= 3:
            return False
        return m.geom_group[g] == 2 or (m.geom_contype[g] == 0 and m.geom_conaffinity[g] == 0)

    by_body: dict[int, list[int]] = {}
    for g in range(m.ngeom):
        if m.geom_bodyid[g] == 0 or m.geom_type[g] == mujoco.mjtGeom.mjGEOM_PLANE or m.geom_rgba[g][3] < 0.05:
            continue
        by_body.setdefault(int(m.geom_bodyid[g]), []).append(g)

    name = lambda b: mujoco.mj_id2name(m, mujoco.mjtObj.mjOBJ_BODY, b) or f'b{b}'
    bodies = []
    for b in range(1, m.nbody):
        gs = by_body.get(b, [])
        vis = [g for g in gs if is_vis(g)] or [g for g in gs if m.geom_group[g] in (0, 1)]
        pieces = []
        for g in vis:
            r = _geom(m, d, g)
            if r is not None:
                pieces.append(Piece(r[0], r[1], _rgba(m, g)))
        p = int(m.body_parentid[b])
        bodies.append(Body(key=f'b{b}', name=name(b), parent=f'b{p}' if p > 0 else None,
                           origin=d.xpos[b].copy(), pieces=pieces))

    joints = []
    for j in range(m.njnt):
        t = JTYPE.get(int(m.jnt_type[j]), 'fixed')
        b = int(m.jnt_bodyid[j])
        p = int(m.body_parentid[b])
        lim = tuple(float(x) for x in m.jnt_range[j]) if m.jnt_limited[j] else None
        if t == 'revolute' and lim is None:
            t = 'continuous'
        joints.append(Joint(name=mujoco.mj_id2name(m, mujoco.mjtObj.mjOBJ_JOINT, j) or f'j{j}', type=t,
                            parent=f'b{p}' if p > 0 else None, child=f'b{b}',
                            origin=d.xanchor[j].copy(), axis=d.xaxis[j].copy(), limit=lim))
    # joint couplings: <equality><joint joint1 joint2 polycoef="c0 c1 0 0 0"/> means q1 = c0 + c1 * q2
    for e in range(m.neq):
        if int(m.eq_type[e]) != mujoco.mjtEq.mjEQ_JOINT or int(m.eq_obj2id[e]) < 0 or not bool(m.eq_active0[e]):
            continue
        c = m.eq_data[e][:5]
        if any(abs(float(x)) > 1e-9 for x in c[2:]):
            continue  # non-linear coupling: leave the joint independent
        jname = lambda i: mujoco.mj_id2name(m, mujoco.mjtObj.mjOBJ_JOINT, i) or f'j{i}'
        follower, leader = jname(int(m.eq_obj1id[e])), jname(int(m.eq_obj2id[e]))
        for k, jt in enumerate(joints):
            if jt.name == follower:
                joints[k].mimic = (leader, float(c[1]), float(c[0]))
    return RobotIR(bodies=bodies, joints=joints, up='z', source_format='mjcf')
