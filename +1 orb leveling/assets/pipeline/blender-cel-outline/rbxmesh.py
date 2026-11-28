"""rbxmesh.py: read Roblox mesh files (version 2.00 - 7.00) from Roblox Studio's local content cache.

Used to rebuild in-game MeshPart models in Blender (voxel remakes of the egg pets, 2026-11-12).
- parse(body) -> (verts float32 (N,3), faces int32 (M,3)), LOD 0 only. v7 COREMESH is Draco: decoded with the
  Draco bridge DLL that ships with Blender's glTF add-on.
- index_cache(...) -> {(sx, sy, sz rounded): [cache ids]} keyed by the mesh's bounding-box size, which equals
  MeshPart.MeshSize in Studio, so a part can be matched to its cached mesh without the asset id.
"""
import json
import os
import sqlite3
import struct
import tempfile
from ctypes import c_bool, c_char_p, c_size_t, c_uint32, c_void_p, cdll

import numpy as np

LA = os.environ.get("LOCALAPPDATA", "")
STORE = os.path.join(LA, "Roblox", "rbx-storage")
DB = os.path.join(LA, "Roblox", "rbx-storage.db")
_dll = None


def _draco():
    global _dll
    if _dll is None:
        from io_scene_gltf2.io.com.library import dll_path
        d = cdll.LoadLibrary(str(dll_path('bf_intern_draco_bridge', 'Draco').resolve()))
        d.decoderCreate.restype = c_void_p
        d.decoderRelease.argtypes = [c_void_p]
        d.decoderDecode.restype = c_bool
        d.decoderDecode.argtypes = [c_void_p, c_void_p, c_size_t]
        d.decoderReadAttribute.restype = c_bool
        d.decoderReadAttribute.argtypes = [c_void_p, c_uint32, c_size_t, c_char_p]
        d.decoderGetVertexCount.restype = c_uint32
        d.decoderGetVertexCount.argtypes = [c_void_p]
        d.decoderGetIndexCount.restype = c_uint32
        d.decoderGetIndexCount.argtypes = [c_void_p]
        d.decoderGetAttributeByteLength.restype = c_size_t
        d.decoderGetAttributeByteLength.argtypes = [c_void_p, c_uint32]
        d.decoderCopyAttribute.argtypes = [c_void_p, c_uint32, c_void_p]
        d.decoderReadIndices.restype = c_bool
        d.decoderReadIndices.argtypes = [c_void_p, c_size_t]
        d.decoderGetIndicesByteLength.restype = c_size_t
        d.decoderGetIndicesByteLength.argtypes = [c_void_p]
        d.decoderCopyIndices.argtypes = [c_void_p, c_void_p]
        _dll = d
    return _dll


def _decode_draco(buf):
    d = _draco()
    dec = d.decoderCreate()
    try:
        if not d.decoderDecode(dec, buf, len(buf)):
            raise ValueError("draco decode failed")
        if not d.decoderReadAttribute(dec, 0, 5126, b"VEC3"):
            raise ValueError("draco: no position attribute 0")
        n = d.decoderGetAttributeByteLength(dec, 0)
        pos = bytes(n)
        d.decoderCopyAttribute(dec, 0, pos)
        if not d.decoderReadIndices(dec, 5125):
            raise ValueError("draco: indices")
        m = d.decoderGetIndicesByteLength(dec)
        idx = bytes(m)
        d.decoderCopyIndices(dec, idx)
    finally:
        d.decoderRelease(dec)
    v = np.frombuffer(pos, dtype=np.float32).reshape(-1, 3)
    f = np.frombuffer(idx, dtype=np.uint32).reshape(-1, 3).astype(np.int32)
    return v, f


def _lod0(faces, offsets):
    if offsets and len(offsets) >= 2 and offsets[1] > offsets[0]:
        return faces[offsets[0]:offsets[1]]
    return faces


def parse(body):
    """body starts with b'version x.xx\\n'. Returns (verts, faces) of LOD 0."""
    nl = body.index(b"\n")
    ver = body[8:nl].decode("latin1").strip()
    p = nl + 1
    major = int(ver.split(".")[0])
    if major in (6, 7):
        verts = faces = None
        offs = None
        while p + 16 <= len(body):
            name = body[p:p + 8].rstrip(b"\0")
            cver, size = struct.unpack_from("<II", body, p + 8)
            data = body[p + 16:p + 16 + size]
            if name == b"COREMESH":
                if cver == 2:
                    n = struct.unpack_from("<I", data, 0)[0]
                    verts, faces = _decode_draco(data[4:4 + n])
                else:
                    nv = struct.unpack_from("<I", data, 0)[0]
                    vb = np.frombuffer(data, dtype=np.uint8, count=nv * 40, offset=4).reshape(nv, 40)
                    verts = vb[:, :12].copy().view(np.float32).reshape(nv, 3)
                    nf = struct.unpack_from("<I", data, 4 + nv * 40)[0]
                    faces = np.frombuffer(data, dtype=np.uint32, count=nf * 3, offset=8 + nv * 40).reshape(nf, 3).astype(np.int32)
            elif name == b"LODS":
                cnt = struct.unpack_from("<I", data, 3)[0]
                offs = list(struct.unpack_from("<%dI" % cnt, data, 7))
            p += 16 + size
        return verts, _lod0(faces, offs)
    if major == 1:
        raise ValueError("mesh v1 not supported")
    if major == 2:
        hs, vs, fs, nv, nf = struct.unpack_from("<HBBII", body, p)
        p += hs
        vb = np.frombuffer(body, dtype=np.uint8, count=nv * vs, offset=p).reshape(nv, vs)
        verts = vb[:, :12].copy().view(np.float32).reshape(nv, 3)
        p += nv * vs
        faces = np.frombuffer(body, dtype=np.uint32, count=nf * 3, offset=p).reshape(nf, 3).astype(np.int32)
        return verts, faces
    if major == 3:
        hs, vs, fs, lods, nl_, nv, nf = struct.unpack_from("<HBBHHII", body, p)
        p += hs
        vb = np.frombuffer(body, dtype=np.uint8, count=nv * vs, offset=p).reshape(nv, vs)
        verts = vb[:, :12].copy().view(np.float32).reshape(nv, 3)
        p += nv * vs
        faces = np.frombuffer(body, dtype=np.uint32, count=nf * 3, offset=p).reshape(nf, 3).astype(np.int32)
        p += nf * fs
        offs = list(struct.unpack_from("<%dI" % nl_, body, p)) if nl_ else None
        return verts, _lod0(faces, offs)
    # v4 / v5
    hs, lodtype, nv, nf, nl_, nb, bns, nsub, nhq, _ = struct.unpack_from("<HHIIHHIHBB", body, p)
    p += hs
    vb = np.frombuffer(body, dtype=np.uint8, count=nv * 40, offset=p).reshape(nv, 40)
    verts = vb[:, :12].copy().view(np.float32).reshape(nv, 3)
    p += nv * 40
    if nb:
        p += nv * 8
    faces = np.frombuffer(body, dtype=np.uint32, count=nf * 3, offset=p).reshape(nf, 3).astype(np.int32)
    p += nf * 12
    offs = list(struct.unpack_from("<%dI" % nl_, body, p)) if nl_ else None
    return verts, _lod0(faces, offs)


def _copy_db():
    import shutil
    import time
    tmp = os.path.join(tempfile.gettempdir(), "rbxs_copy_%d.db" % int(time.time()))
    for ext in ("", "-wal", "-shm"):
        if os.path.exists(DB + ext):
            shutil.copy(DB + ext, tmp + ext)
    return tmp


def load(cache_id, cur):
    r = cur.execute("select content from files where id=?", (bytes.fromhex(cache_id),)).fetchone()
    if r and r[0] is not None:
        b = r[0]
    else:
        with open(os.path.join(STORE, cache_id[:2], cache_id), "rb") as f:
            b = f.read()
    i = b.find(b"version ")
    return b[i:]


def key(size, nd=3):
    return tuple(round(float(s), nd) for s in size)


def index_cache(sizes, since_ms=0, out=None):
    """scan cached meshes (atime >= since_ms) and return {wanted size key: [(cache id, verts, faces), ...]} for the
    sizes asked for (MeshSize triples; mirrored twins share a size, so a key can hold several). Tolerance 2e-3."""
    tmp = _copy_db()
    con = sqlite3.connect(tmp)
    cur = con.cursor()
    want = [np.array(s, dtype=np.float64) for s in sizes]
    found = {}
    rows = cur.execute("select id, substr(content,1,64), atime from files where atime >= ?", (since_ms,)).fetchall()
    for idb, head, atime in rows:
        h = idb.hex()
        if head is None:
            p = os.path.join(STORE, h[:2], h)
            if not os.path.exists(p):
                continue
            with open(p, "rb") as f:
                head = f.read(64)
        if b"version " not in head:
            continue
        try:
            v, fc = parse(load(h, cur))
        except Exception:
            continue
        if v is None or len(v) == 0:
            continue
        sz = v.max(0) - v.min(0)
        for w in want:
            if np.all(np.abs(sz - w) <= np.maximum(2e-3 * np.abs(w), 2e-3)):
                lst = found.setdefault(key(w), [])
                if not any(len(x[1]) == len(v) and np.allclose(x[1], v) for x in lst):
                    lst.append((h, v, fc))
    return found
