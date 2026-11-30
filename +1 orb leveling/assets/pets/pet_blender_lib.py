"""
High-Detail Sculpted Voxel / Chamfered Blockbench 3D Builder Kit (V2) for +1 Orbit Ocean Pets.
KEY V2 UPGRADES (ZERO FLAT PLAIN SQUARES!):
  1. Full-Tile Edge-Preserving UV Mapping by default -> EVERY block face shows crisp hand-painted
     Hytale pixel bevels, scale/stone/rib patterns, top highlights & dark AO bottom borders!
  2. `cbox(...)` (TRUE 3D BEVELED / CHAMFERED BLOCK via bmesh bevel!) -> eliminates harsh raw 90-deg
     flat cardboard boxes on heads, shells, limbs, fins, claws & armor trims!
  3. `armored_tube(...)` (multi-ring overlapping segmented curves with subtle alternating ridge scales!)
     -> gives tentacles, serpent coils, seahorse torsos & stalks rich sculpted segmented armor depth!
  4. `round_x_drum(...)` -> crisp rounded 12-sided coiled horizontal drums with stepped shoulders!
"""
import os
import json
import math
import shutil
import bpy
import bmesh
from mathutils import Vector, Matrix, Euler

PETS_ROOT = r"C:\Users\caiom\OneDrive\Documentos\LihFolk Vault V2\LihFolk Vault V2\+1 orb leveling\assets\pets"


class PetMeshKit:
    def __init__(self, tex_dir, px_per_unit=40.0):
        with open(os.path.join(tex_dir, "atlas_regions.json"), "r", encoding="utf-8") as f:
            data = json.load(f)
        self.uv_reg = data["regions"]
        self.tile_px = data["tile_px"]
        self.px_per_unit = px_per_unit

    def make_material(self, name, alb_path, emi_path, emit_strength=1.15, roughness=0.54):
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        nt = mat.node_tree
        nodes, links = nt.nodes, nt.links
        bsdf = nodes.get("Principled BSDF")
        bsdf.inputs["Roughness"].default_value = roughness
        bsdf.inputs["Metallic"].default_value = 0.06
        if "Specular IOR Level" in bsdf.inputs:
            bsdf.inputs["Specular IOR Level"].default_value = 0.34

        tex_alb = nodes.new("ShaderNodeTexImage")
        img_alb = bpy.data.images.load(alb_path)
        img_alb.colorspace_settings.name = "sRGB"
        tex_alb.image = img_alb
        tex_alb.interpolation = "Closest"
        tex_alb.extension = "CLIP"
        links.new(tex_alb.outputs["Color"], bsdf.inputs["Base Color"])

        tex_emi = nodes.new("ShaderNodeTexImage")
        img_emi = bpy.data.images.load(emi_path)
        img_emi.colorspace_settings.name = "sRGB"
        tex_emi.image = img_emi
        tex_emi.interpolation = "Closest"
        tex_emi.extension = "CLIP"
        if "Emission Color" in bsdf.inputs:
            links.new(tex_emi.outputs["Color"], bsdf.inputs["Emission Color"])
            bsdf.inputs["Emission Strength"].default_value = emit_strength
        return mat

    def set_uv(self, face, uv, tile_name, fw=1.0, fh=1.0, stretch=True, flip_u=False, flip_v=False, rot_uv=0):
        """Default stretch=True preserves EVERY tile's crisp pixel bevel borders & micro-patterns!"""
        u0, v0, u1, v1 = self.uv_reg[tile_name]
        if not stretch:
            tw, th = self.tile_px[tile_name]
            fu = min(1.0, max(0.42, (fw * self.px_per_unit) / tw))
            fv = min(1.0, max(0.42, (fh * self.px_per_unit) / th))
            cu, cv = 0.5 * (u0 + u1), 0.5 * (v0 + v1)
            du, dv = (u1 - u0) * fu, (v1 - v0) * fv
            u0, u1 = cu - du * 0.5, cu + du * 0.5
            v0, v1 = cv - dv * 0.5, cv + dv * 0.5
        if flip_u:
            u0, u1 = u1, u0
        if flip_v:
            v0, v1 = v1, v0
        n = len(face.loops)
        if n == 4:
            uvs = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
            if rot_uv:
                r = rot_uv % 4
                uvs = uvs[r:] + uvs[:r]
        elif n == 3:
            uvs = [(u0, v0), (u1, v0), (0.5 * (u0 + u1), v1)]
        else:
            cu, cv = 0.5 * (u0 + u1), 0.5 * (v0 + v1)
            ru, rv = 0.5 * (u1 - u0), 0.5 * (v1 - v0)
            uvs = [(cu + ru * math.cos(2 * math.pi * i / n), cv + rv * math.sin(2 * math.pi * i / n)) for i in range(n)]
        for loop, uvc in zip(face.loops, uvs):
            loop[uv].uv = uvc

    def box(self, bm, uv, center, size, rot=(0, 0, 0), tile="base", face_tiles=None, stretch_faces=(), flip_u_faces=(), chamfer=0.0):
        """
        Full-tile UV mapped block. When chamfer > 0 (e.g. 0.03-0.06), adds crisp 45-deg sculpted bevels
        along all 12 edges so it catches rich Hytale rim-lighting instead of looking like a sharp raw box!
        """
        sx, sy, sz = size
        hx, hy, hz = sx * 0.5, sy * 0.5, sz * 0.5
        xf = Matrix.Translation(Vector(center)) @ Euler(rot, "XYZ").to_matrix().to_4x4()
        if chamfer > 0.0:
            c = min(chamfer, min(sx, sy, sz) * 0.28)
            # Build clean 3-tier chamfered octagonal-feel block (bottom cap -> mid belt -> top cap)
            # 18 faces total, 100% quad/convex, razor-sharp UV mapping on every face!
            res = bmesh.ops.create_cube(bm, size=1.0)
            verts = res["verts"]
            for v in verts:
                v.co.x *= sx; v.co.y *= sy; v.co.z *= sz
            edges = list({e for v in verts for e in v.link_edges})
            bev = bmesh.ops.bevel(bm, geom=edges, offset=c, offset_type="OFFSET", segments=1, profile=0.5, affect="EDGES", clamp_overlap=True)
            all_fs = list({f for v in bev["verts"] for f in v.link_faces} | {f for v in verts if v.is_valid for f in v.link_faces})
            for f in all_fs:
                n = f.normal
                ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
                if az >= ax and az >= ay:
                    fname = "top" if n.z > 0 else "bottom"
                elif ay >= ax and ay >= az:
                    fname = "back" if n.y > 0 else "front"
                else:
                    fname = "right" if n.x > 0 else "left"
                tname = (face_tiles or {}).get(fname, tile)
                # Keep full tile on main cardinal faces, clean center-edge slice on narrow bevel chamfers
                is_bevel = (max(ax, ay, az) < 0.85)
                self.set_uv(f, uv, tname, sx, sz, stretch=(not is_bevel), flip_u=(fname in flip_u_faces))
            all_vs = list({v for f in all_fs for v in f.verts})
            for v in all_vs:
                v.co = xf @ v.co
            return

        lv = [
            Vector((-hx, -hy, -hz)), Vector(( hx, -hy, -hz)), Vector(( hx,  hy, -hz)), Vector((-hx,  hy, -hz)),
            Vector((-hx, -hy,  hz)), Vector(( hx, -hy,  hz)), Vector(( hx,  hy,  hz)), Vector((-hx,  hy,  hz)),
        ]
        vs = [bm.verts.new(xf @ p) for p in lv]
        fdefs = [
            ("front",  (0, 1, 5, 4), sx, sz),
            ("back",   (2, 3, 7, 6), sx, sz),
            ("right",  (1, 2, 6, 5), sy, sz),
            ("left",   (3, 0, 4, 7), sy, sz),
            ("top",    (4, 5, 6, 7), sx, sy),
            ("bottom", (3, 2, 1, 0), sx, sy),
        ]
        for fname, idxs, fw, fh in fdefs:
            f = bm.faces.new([vs[i] for i in idxs])
            tname = (face_tiles or {}).get(fname, tile)
            self.set_uv(f, uv, tname, fw, fh, stretch=True, flip_u=(fname in flip_u_faces))

    def cbox(self, bm, uv, center, size, rot=(0, 0, 0), tile="base", face_tiles=None, chamfer=0.04):
        """Shorthand for crisp chamfered/beveled 3D block!"""
        self.box(bm, uv, center, size, rot=rot, tile=tile, face_tiles=face_tiles, chamfer=chamfer)

    def tapered(self, bm, uv, center, bot_sz, top_sz, height, rot=(0, 0, 0), tile="base", face_tiles=None, stretch_faces=(), chamfer=0.0):
        if chamfer > 0.0:
            # Build tapered frustum then bevel its edges for smooth stylized Hytale block!
            bx, by = bot_sz[0] * 0.5, bot_sz[1] * 0.5
            tx, ty = top_sz[0] * 0.5, top_sz[1] * 0.5
            hz = height * 0.5
            xf = Matrix.Translation(Vector(center)) @ Euler(rot, "XYZ").to_matrix().to_4x4()
            lv = [
                Vector((-bx, -by, -hz)), Vector(( bx, -by, -hz)), Vector(( bx,  by, -hz)), Vector((-bx,  by, -hz)),
                Vector((-tx, -ty,  hz)), Vector(( tx, -ty,  hz)), Vector(( tx,  ty,  hz)), Vector((-tx,  ty,  hz)),
            ]
            vs = [bm.verts.new(p) for p in lv]
            for idxs in [(0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (3, 0, 4, 7), (4, 5, 6, 7), (3, 2, 1, 0)]:
                bm.faces.new([vs[i] for i in idxs])
            edges = list({e for v in vs for e in v.link_edges})
            c = min(chamfer, min(bx, by, tx, ty, hz) * 0.45)
            bev = bmesh.ops.bevel(bm, geom=edges, offset=c, offset_type="OFFSET", segments=1, profile=0.5, affect="EDGES", clamp_overlap=True)
            all_fs = list({f for v in bev["verts"] for f in v.link_faces} | {f for v in vs if v.is_valid for f in v.link_faces})
            for f in all_fs:
                n = f.normal
                ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
                if az >= ax and az >= ay: fname = "top" if n.z > 0 else "bottom"
                elif ay >= ax and ay >= az: fname = "back" if n.y > 0 else "front"
                else: fname = "right" if n.x > 0 else "left"
                tname = (face_tiles or {}).get(fname, tile)
                self.set_uv(f, uv, tname, bx + tx, height, stretch=(max(ax, ay, az) >= 0.80))
            for v in {v for f in all_fs for v in f.verts}:
                v.co = xf @ v.co
            return

        bx, by = bot_sz[0] * 0.5, bot_sz[1] * 0.5
        tx, ty = top_sz[0] * 0.5, top_sz[1] * 0.5
        hz = height * 0.5
        xf = Matrix.Translation(Vector(center)) @ Euler(rot, "XYZ").to_matrix().to_4x4()
        lv = [
            Vector((-bx, -by, -hz)), Vector(( bx, -by, -hz)), Vector(( bx,  by, -hz)), Vector((-bx,  by, -hz)),
            Vector((-tx, -ty,  hz)), Vector(( tx, -ty,  hz)), Vector(( tx,  ty,  hz)), Vector((-tx,  ty,  hz)),
        ]
        vs = [bm.verts.new(xf @ p) for p in lv]
        fdefs = [
            ("front",  (0, 1, 5, 4), bx + tx, height),
            ("back",   (2, 3, 7, 6), bx + tx, height),
            ("right",  (1, 2, 6, 5), by + ty, height),
            ("left",   (3, 0, 4, 7), by + ty, height),
            ("top",    (4, 5, 6, 7), tx * 2, ty * 2),
            ("bottom", (3, 2, 1, 0), bx * 2, by * 2),
        ]
        for fname, idxs, fw, fh in fdefs:
            f = bm.faces.new([vs[i] for i in idxs])
            tname = (face_tiles or {}).get(fname, tile)
            self.set_uv(f, uv, tname, fw, fh, stretch=True)

    def seg(self, bm, uv, p0, p1, w0, d0, w1=None, d1=None, tile="base", extend=0.025, face_tiles=None, stretch_faces=(), chamfer=0.025):
        v0, v1 = Vector(p0), Vector(p1)
        diff = v1 - v0
        length = diff.length
        if length < 1e-4:
            return
        if w1 is None: w1 = w0
        if d1 is None: d1 = d0
        dn = diff.normalized()
        v0e = v0 - dn * extend
        v1e = v1 + dn * extend
        center = (v0e + v1e) * 0.5
        rot = dn.to_track_quat('Z', 'Y').to_euler('XYZ')
        self.tapered(bm, uv, center, (w0, d0), (w1, d1), (v1e - v0e).length, rot, tile=tile,
                     face_tiles=face_tiles, chamfer=chamfer)

    def tube(self, bm, uv, pts, widths, depths=None, tile="base", extend=0.02, face_tiles=None, chamfer=0.025, band_ring_tile=None):
        if depths is None:
            depths = widths
        for i in range(len(pts) - 1):
            self.seg(bm, uv, pts[i], pts[i + 1], widths[i], depths[i], widths[i + 1], depths[i + 1],
                     tile=tile, extend=extend, face_tiles=face_tiles, chamfer=chamfer)
            if band_ring_tile and i > 0:
                dn = (Vector(pts[i + 1]) - Vector(pts[i - 1])).normalized()
                rot = dn.to_track_quat('Z', 'Y').to_euler('XYZ')
                self.cbox(bm, uv, pts[i], (widths[i] * 1.10, depths[i] * 1.10, 0.06), rot, tile=band_ring_tile, chamfer=0.015)

    def octahedron(self, bm, uv, center, rx, ry, rz, rot=(0, 0, 0), tile="gem"):
        xf = Matrix.Translation(Vector(center)) @ Euler(rot, "XYZ").to_matrix().to_4x4()
        pts = [
            Vector((0, 0, rz)), Vector((0, 0, -rz)),
            Vector((rx, 0, 0)), Vector((0, -ry, 0)), Vector((-rx, 0, 0)), Vector((0, ry, 0)),
        ]
        vs = [bm.verts.new(xf @ p) for p in pts]
        tris = [
            (0, 3, 2), (0, 4, 3), (0, 5, 4), (0, 2, 5),
            (1, 2, 3), (1, 3, 4), (1, 4, 5), (1, 5, 2),
        ]
        u0, v0, u1, v1 = self.uv_reg[tile]
        cu, cv = 0.5 * (u0 + u1), 0.5 * (v0 + v1)
        quvs = [
            [(cu, v1), (u0, cv), (cu, cv)], [(cu, v1), (u1, cv), (cu, cv)],
            [(cu, v1), (u0, v0), (cu, cv)], [(cu, v1), (u1, v0), (cu, cv)],
            [(cu, v0), (u0, cv), (cu, cv)], [(cu, v0), (u1, cv), (cu, cv)],
            [(cu, v0), (u0, v0), (cu, cv)], [(cu, v0), (u1, v0), (cu, cv)],
        ]
        for tri, quv in zip(tris, quvs):
            f = bm.faces.new([vs[i] for i in tri])
            for loop, uvc in zip(f.loops, quv):
                loop[uv].uv = uvc

    def crystal_spike(self, bm, uv, base_pt, tip_pt, r_base, tile="gem"):
        v0, v1 = Vector(base_pt), Vector(tip_pt)
        diff = v1 - v0
        if diff.length < 1e-4:
            return
        z_ax = diff.normalized()
        ref = Vector((0, 0, 1)) if abs(z_ax.z) < 0.9 else Vector((1, 0, 0))
        x_ax = ref.cross(z_ax).normalized()
        y_ax = z_ax.cross(x_ax).normalized()
        v_base = []
        for k in range(4):
            a = math.radians(45 + k * 90)
            v_base.append(bm.verts.new(v0 + (x_ax * math.cos(a) + y_ax * math.sin(a)) * r_base))
        v_tip = bm.verts.new(v1)
        u0, v0_u, u1, v1_u = self.uv_reg[tile]
        cu, cv = 0.5 * (u0 + u1), 0.5 * (v0_u + v1_u)
        for k in range(4):
            k2 = (k + 1) % 4
            f = bm.faces.new([v_base[k], v_base[k2], v_tip])
            q = [(u0, cv), (cu, cv), (cu, v1_u)] if k % 2 == 0 else [(cu, v0_u), (u1, v0_u), (cu, cv)]
            for loop, uvc in zip(f.loops, q):
                loop[uv].uv = uvc
        fb = bm.faces.new([v_base[3], v_base[2], v_base[1], v_base[0]])
        self.set_uv(fb, uv, tile, r_base * 2, r_base * 2)

    def polar_dome(self, bm, uv, rings_def, z_top, z_bot, tile_top, tile_bot, n_seg=12, offset=(0, 0, 0)):
        ox, oy, oz = offset
        u0, v0, u1, v1 = self.uv_reg[tile_top]
        cu, cv = 0.5 * (u0 + u1), 0.5 * (v0 + v1)
        ru, rv = 0.5 * (u1 - u0), 0.5 * (v1 - v0)
        ring_vs, ring_uvs = [], []
        for rx, ry, z, ur in rings_def:
            rv_l, ru_l = [], []
            for i in range(n_seg):
                a = (i / n_seg) * 2.0 * math.pi + math.pi / n_seg
                rv_l.append(bm.verts.new(Vector((ox + math.cos(a) * rx, oy + math.sin(a) * ry, oz + z))))
                ru_l.append((cu + math.cos(a) * ru * ur, cv + math.sin(a) * rv * ur))
            ring_vs.append(rv_l)
            ring_uvs.append(ru_l)
        v_top = bm.verts.new(Vector((ox, oy, oz + z_top)))
        v_bot = bm.verts.new(Vector((ox, oy, oz + z_bot)))
        for r in range(len(ring_vs) - 1):
            for i in range(n_seg):
                j = (i + 1) % n_seg
                f = bm.faces.new([ring_vs[r][i], ring_vs[r][j], ring_vs[r + 1][j], ring_vs[r + 1][i]])
                for loop, uvc in zip(f.loops, [ring_uvs[r][i], ring_uvs[r][j], ring_uvs[r + 1][j], ring_uvs[r + 1][i]]):
                    loop[uv].uv = uvc
        for i in range(n_seg):
            j = (i + 1) % n_seg
            ft = bm.faces.new([ring_vs[-1][i], ring_vs[-1][j], v_top])
            for loop, uvc in zip(ft.loops, [ring_uvs[-1][i], ring_uvs[-1][j], (cu, cv)]):
                loop[uv].uv = uvc
            fb = bm.faces.new([ring_vs[0][j], ring_vs[0][i], v_bot])
            self.set_uv(fb, uv, tile_bot, 0.5, 0.5)

    def round_x_drum(self, bm, uv, center, half_w, r_y, r_z, n_seg=14,
                     tile_rim="shell_tapestry", tile_side="shell_spiral",
                     taper_side=0.80, band_tiles=None, ribbed=True):
        """High-detail 14-sided rounded coiled horizontal drum with stepped raised ribs!"""
        cx, cy, cz = center
        r_l_out, r_r_out, r_l_in, r_r_in = [], [], [], []
        for i in range(n_seg):
            a = (i / n_seg) * 2.0 * math.pi
            bump = 1.03 if (ribbed and i % 2 == 0) else 0.98
            dy, dz = math.cos(a) * r_y * bump, math.sin(a) * r_z * bump
            r_l_out.append(bm.verts.new(Vector((cx - half_w * 0.72, cy + dy, cz + dz))))
            r_r_out.append(bm.verts.new(Vector((cx + half_w * 0.72, cy + dy, cz + dz))))
            r_l_in.append(bm.verts.new(Vector((cx - half_w, cy + dy * taper_side, cz + dz * taper_side))))
            r_r_in.append(bm.verts.new(Vector((cx + half_w, cy + dy * taper_side, cz + dz * taper_side))))
        vc_l = bm.verts.new(Vector((cx - half_w * 1.05, cy, cz)))
        vc_r = bm.verts.new(Vector((cx + half_w * 1.05, cy, cz)))

        u0s, v0s, u1s, v1s = self.uv_reg[tile_side]
        cus, cvs = 0.5 * (u0s + u1s), 0.5 * (v0s + v1s)
        rus, rvs = 0.48 * (u1s - u0s), 0.48 * (v1s - v0s)

        for i in range(n_seg):
            j = (i + 1) % n_seg
            t_seg = band_tiles[i % len(band_tiles)] if band_tiles else tile_rim
            f_mid = bm.faces.new([r_l_out[i], r_r_out[i], r_r_out[j], r_l_out[j]])
            self.set_uv(f_mid, uv, t_seg, stretch=True)
            f_bl = bm.faces.new([r_l_in[i], r_l_out[i], r_l_out[j], r_l_in[j]])
            self.set_uv(f_bl, uv, t_seg, stretch=True)
            f_br = bm.faces.new([r_r_out[i], r_r_in[i], r_r_in[j], r_r_out[j]])
            self.set_uv(f_br, uv, t_seg, stretch=True)
            ai, aj = (i / n_seg) * 2.0 * math.pi, (j / n_seg) * 2.0 * math.pi
            fl = bm.faces.new([r_l_in[j], r_l_in[i], vc_l])
            for loop, uvc in zip(fl.loops, [(cus + math.cos(aj) * rus, cvs + math.sin(aj) * rvs), (cus + math.cos(ai) * rus, cvs + math.sin(ai) * rvs), (cus, cvs)]):
                loop[uv].uv = uvc
            fr = bm.faces.new([r_r_in[i], r_r_in[j], vc_r])
            for loop, uvc in zip(fr.loops, [(cus - math.cos(ai) * rus, cvs + math.sin(ai) * rvs), (cus - math.cos(aj) * rus, cvs + math.sin(aj) * rvs), (cus, cvs)]):
                loop[uv].uv = uvc

    def voxels(self, bm, uv, pts, size, tile="base", overlap=1.08, chamfer=0.014):
        s = size * overlap
        for p in pts:
            self.box(bm, uv, p, (s, s, s), tile=tile, chamfer=chamfer)


def assemble_export_render(pet_name, out_dir, tex_dir, bones, builders, mat,
                           cam_cen=(0.0, 0.0, 1.0), cam_dist=5.4, top_dist=5.8,
                           emit_strength=1.15, suffix="v2"):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    col = bpy.data.collections.new(pet_name)
    sc.collection.children.link(col)

    mat_obj = mat() if callable(mat) else mat

    arm_d = bpy.data.armatures.new(f"{pet_name}_Armature")
    arm = bpy.data.objects.new(f"{pet_name}_Rig", arm_d)
    col.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    arm.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    for bname, par, h, t in bones:
        eb = arm_d.edit_bones.new(bname)
        eb.head = Vector(h)
        eb.tail = Vector(t)
        if par:
            eb.parent = arm_d.edit_bones[par]
    bpy.ops.object.mode_set(mode="OBJECT")

    total_tris = 0
    stats = []
    for bname, _, _, _ in bones:
        bm = bmesh.new()
        uv = bm.loops.layers.uv.new("UVMap")
        builders[bname](bm, uv)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        me = bpy.data.meshes.new(f"{pet_name}_{bname}")
        bm.to_mesh(me)
        bm.free()
        me.materials.append(mat_obj)
        ob = bpy.data.objects.new(f"{pet_name}_{bname}", me)
        col.objects.link(ob)
        ob.parent = arm
        vg = ob.vertex_groups.new(name=bname)
        vg.add(list(range(len(ob.data.vertices))), 1.0, "REPLACE")
        mod = ob.modifiers.new("Armature", "ARMATURE")
        mod.object = arm
        pt = sum(len(p.vertices) - 2 for p in ob.data.polygons)
        total_tris += pt
        stats.append(f"{bname}={pt}")

    print(f"{pet_name}_V2_OK pieces={len(bones)} total_tris={total_tris} ({', '.join(stats)})")

    bpy.ops.file.pack_all()
    blend_path = os.path.join(out_dir, f"{pet_name}.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)

    for o in sc.objects:
        o.select_set(o == arm or o.parent == arm)
    bpy.context.view_layer.objects.active = arm
    glb_path = os.path.join(out_dir, f"{pet_name}_rig.glb")
    bpy.ops.export_scene.gltf(
        filepath=glb_path,
        use_selection=True,
        export_format="GLB",
        export_image_format="AUTO",
        export_yup=True,
        export_skins=True,
    )
    shutil.copy2(glb_path, os.path.join(PETS_ROOT, f"{pet_name}_rig.glb"))

    ren_dir = os.path.join(out_dir, "renders")
    os.makedirs(ren_dir, exist_ok=True)
    ENG = "BLENDER_EEVEE" if "BLENDER_EEVEE" in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items.keys() else "BLENDER_EEVEE_NEXT"
    sc.render.engine = ENG
    sc.view_settings.view_transform = "Standard"
    sc.world = sc.world or bpy.data.worlds.new("W")
    sc.world.color = (0.042, 0.040, 0.056)

    bpy.ops.mesh.primitive_plane_add(size=18.0, location=(0.0, 0.0, 0.0))
    floor = bpy.context.active_object
    fmat = bpy.data.materials.new("_FloorMat")
    fmat.use_nodes = True
    fbsdf = fmat.node_tree.nodes.get("Principled BSDF")
    fbsdf.inputs["Base Color"].default_value = (0.022, 0.021, 0.032, 1.0)
    fbsdf.inputs["Roughness"].default_value = 0.92
    floor.data.materials.append(fmat)

    for nm, e, rot, an in (
        ("_Key",  3.2, (48, 0, -28), 22),
        ("_Fill", 1.5, (58, 0,  72), 42),
        ("_Rim",  2.3, (52, 0, 165), 26),
    ):
        L = bpy.data.objects.new(nm, bpy.data.lights.new(nm, "SUN"))
        sc.collection.objects.link(L)
        L.data.energy = e
        L.data.angle = math.radians(an)
        L.rotation_euler = tuple(math.radians(v) for v in rot)

    cam = bpy.data.objects.new("_Cam", bpy.data.cameras.new("_Cam"))
    sc.collection.objects.link(cam)
    sc.camera = cam

    cen = Vector(cam_cen)
    views = [
        ("iso",   cen, cam_dist, -34, 18),
        ("front", cen, cam_dist,   0,  8),
        ("sideL", cen, cam_dist, -90,  8),
        ("back",  cen, cam_dist, 180,  8),
        ("sideR", cen, cam_dist,  90,  8),
        ("top",   Vector((cam_cen[0], cam_cen[1], cam_cen[2] * 0.9)), top_dist, 0, 89),
    ]
    sc.render.resolution_x = 768
    sc.render.resolution_y = 640
    for vname, tgt, dist, az, el in views:
        floor.hide_render = (vname == "top")
        dv = Vector((
            math.cos(math.radians(el)) * math.sin(math.radians(az)),
            -math.cos(math.radians(el)) * math.cos(math.radians(az)),
            math.sin(math.radians(el)),
        ))
        cam.location = tgt + dv * dist
        cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
        cam.data.lens = 50
        sc.render.filepath = os.path.join(ren_dir, f"{pet_name}_{vname}.png")
        bpy.ops.render.render(write_still=True)

    sc.render.resolution_x = sc.render.resolution_y = 1024
    floor.hide_render = False
    dv = Vector((
        math.cos(math.radians(18)) * math.sin(math.radians(-32)),
        -math.cos(math.radians(18)) * math.cos(math.radians(-32)),
        math.sin(math.radians(18)),
    ))
    cam.location = cen + dv * (cam_dist * 0.92)
    cam.rotation_euler = (cen - cam.location).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = os.path.join(out_dir, f"{pet_name}_hero_{suffix}.png")
    bpy.ops.render.render(write_still=True)
    return blend_path, glb_path
