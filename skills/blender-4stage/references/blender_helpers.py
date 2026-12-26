"""
Reusable Blender 4.2 Cycles helpers for the `blender-4stage` skill.
Import or copy into any `build_4stage_<subject>.py` script.
"""
import math
import bpy
import bmesh
from mathutils import Vector, Euler


def setup_cycles_metal(res_x=960, res_y=960, look="AgX - Medium High Contrast", exposure=0.0):
    """Reset scene and configure Cycles Metal GPU + OIDN + AgX."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"

    prefs = bpy.context.preferences.addons["cycles"].preferences
    try:
        prefs.compute_device_type = "METAL"
        prefs.get_devices()
        if any(d.type == "METAL" for d in prefs.devices):
            for d in prefs.devices:
                d.use = (d.type == "METAL")
            scene.cycles.device = "GPU"
    except Exception:
        scene.cycles.device = "CPU"

    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.02
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = "OPENIMAGEDENOISE"
    scene.cycles.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 4
    scene.cycles.glossy_bounces = 4
    scene.cycles.transmission_bounces = 6

    scene.render.resolution_x = res_x
    scene.render.resolution_y = res_y
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"

    scene.view_settings.view_transform = "AgX"
    try:
        scene.view_settings.look = look
    except Exception:
        pass
    scene.view_settings.exposure = exposure
    return scene


def link_bmesh(scene, name, bm, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), smooth=True):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    if smooth:
        for p in mesh.polygons:
            p.use_smooth = True
    obj = bpy.data.objects.new(name, mesh)
    obj.location = loc
    obj.rotation_euler = Euler(rot, "XYZ")
    if parent:
        obj.parent = parent
    scene.collection.objects.link(obj)
    return obj


def make_capsule_limb(scene, name, r1, r2, length, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), segs=24):
    """Smooth tapered capsule centered at origin along local Z."""
    bm = bmesh.new()
    half = length * 0.5
    rings = []
    for i in range(6):
        phi = -math.pi * 0.5 + (math.pi * 0.5) * (i / 6.0)
        z = -half + math.sin(phi) * r1
        rad = max(0.002, math.cos(phi) * r1)
        rings.append([bm.verts.new((math.cos(2 * math.pi * k / segs) * rad, math.sin(2 * math.pi * k / segs) * rad, z)) for k in range(segs)])
    for t in (0.0, 0.33, 0.66, 1.0):
        z = -half + t * length
        rad = r1 + (r2 - r1) * t
        rings.append([bm.verts.new((math.cos(2 * math.pi * k / segs) * rad, math.sin(2 * math.pi * k / segs) * rad, z)) for k in range(segs)])
    for i in range(1, 7):
        phi = (math.pi * 0.5) * (i / 6.0)
        z = half + math.sin(phi) * r2
        rad = max(0.002, math.cos(phi) * r2)
        rings.append([bm.verts.new((math.cos(2 * math.pi * k / segs) * rad, math.sin(2 * math.pi * k / segs) * rad, z)) for k in range(segs)])
    for i in range(len(rings) - 1):
        r0, r1_ring = rings[i], rings[i + 1]
        for k in range(segs):
            kn = (k + 1) % segs
            bm.faces.new([r0[k], r0[kn], r1_ring[kn], r1_ring[k]])
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    return link_bmesh(scene, name, bm, parent=parent, loc=loc, rot=rot, smooth=True)


def make_limb_between(scene, name, p1, p2, r1, r2, parent=None, segs=24):
    """Exact endpoint-to-endpoint tapered capsule so joints NEVER float or gap."""
    v1, v2 = Vector(p1), Vector(p2)
    diff = v2 - v1
    mid = (v1 + v2) * 0.5
    rot = diff.normalized().to_track_quat('Z', 'Y').to_euler('XYZ')
    return make_capsule_limb(scene, name, r1, r2, diff.length, parent=parent, loc=mid, rot=rot, segs=segs)


def make_curve_tube(scene, name, pts, parent=None, bevel_depth=0.015, bevel_res=6):
    """Build NURBS tube and safely convert to a clean Mesh object."""
    curve_data = bpy.data.curves.new(name, type='CURVE')
    curve_data.dimensions = '3D'
    curve_data.resolution_u = 18
    curve_data.bevel_depth = bevel_depth
    curve_data.bevel_resolution = bevel_res
    curve_data.use_fill_caps = True
    sp = curve_data.splines.new('NURBS')
    sp.points.add(len(pts) - 1)
    for i, (px, py, pz, rad) in enumerate(pts):
        sp.points[i].co = (px, py, pz, 1.0)
        sp.points[i].radius = rad
    sp.use_endpoint_u = True
    sp.order_u = min(4, len(pts))
    tmp = bpy.data.objects.new(name, curve_data)
    if parent:
        tmp.parent = parent
    scene.collection.objects.link(tmp)
    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(deps))
    for p in me.polygons:
        p.use_smooth = True
    mesh_obj = bpy.data.objects.new(name, me)
    if parent:
        mesh_obj.parent = parent
    scene.collection.objects.link(mesh_obj)
    scene.collection.objects.unlink(tmp)
    bpy.data.objects.remove(tmp)
    return mesh_obj


def build_pbr_mat(name, base_col, dark_col, metallic=0.0, rough_min=0.30, rough_max=0.55,
                  noise_scale=18.0, bump_strength=0.04, coat=0.0, coat_rough=0.12,
                  bevel_rad=0.015, ao_dist=0.18, emit_col=None, emit_strength=0.0,
                  voronoi_bump=False):
    """Procedural PBR material with AO crevice dirt, roughness breakup, Bevel & micro-bump."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    n, l = nt.nodes, nt.links
    n.clear()

    out = n.new("ShaderNodeOutputMaterial")
    bsdf = n.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = metallic
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = coat_rough
    if emit_col is not None and emit_strength > 0.0:
        bsdf.inputs["Emission Color"].default_value = emit_col
        bsdf.inputs["Emission Strength"].default_value = emit_strength

    tex_coord = n.new("ShaderNodeTexCoord")
    noise = n.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = noise_scale
    noise.inputs["Detail"].default_value = 6.0
    noise.inputs["Roughness"].default_value = 0.58
    l.new(tex_coord.outputs["Object"], noise.inputs["Vector"])

    ao = n.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = ao_dist

    mix_wear = n.new("ShaderNodeMix")
    mix_wear.data_type = 'RGBA'
    mix_wear.inputs["A"].default_value = dark_col
    mix_wear.inputs["B"].default_value = base_col

    math_ao = n.new("ShaderNodeMath")
    math_ao.operation = 'MULTIPLY'
    l.new(ao.outputs["AO"], math_ao.inputs[0])
    ramp_n = n.new("ShaderNodeMapRange")
    ramp_n.inputs["From Min"].default_value = 0.25
    ramp_n.inputs["From Max"].default_value = 0.78
    ramp_n.inputs["To Min"].default_value = 0.55
    ramp_n.inputs["To Max"].default_value = 1.0
    l.new(noise.outputs["Fac"], ramp_n.inputs["Value"])
    l.new(ramp_n.outputs["Result"], math_ao.inputs[1])
    l.new(math_ao.outputs["Value"], mix_wear.inputs["Factor"])
    l.new(mix_wear.outputs["Result"], bsdf.inputs["Base Color"])

    rough_map = n.new("ShaderNodeMapRange")
    rough_map.inputs["From Min"].default_value = 0.25
    rough_map.inputs["From Max"].default_value = 0.75
    rough_map.inputs["To Min"].default_value = rough_min
    rough_map.inputs["To Max"].default_value = rough_max
    l.new(noise.outputs["Fac"], rough_map.inputs["Value"])
    l.new(rough_map.outputs["Result"], bsdf.inputs["Roughness"])

    bev = n.new("ShaderNodeBevel")
    bev.samples = 4
    bev.inputs["Radius"].default_value = bevel_rad

    bump = n.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = bump_strength
    bump.inputs["Distance"].default_value = 0.015
    if voronoi_bump:
        vor = n.new("ShaderNodeTexVoronoi")
        vor.inputs["Scale"].default_value = noise_scale * 2.2
        l.new(tex_coord.outputs["Object"], vor.inputs["Vector"])
        l.new(vor.outputs["Distance"], bump.inputs["Height"])
    else:
        l.new(noise.outputs["Fac"], bump.inputs["Height"])
    l.new(bev.outputs["Normal"], bump.inputs["Normal"])
    l.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    l.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def add_area_light(scene, name, loc, target, energy, color, size, spread_deg=80.0):
    ld = bpy.data.lights.new(name, type="AREA")
    ld.energy = energy
    ld.color = color
    ld.size = size
    ld.spread = math.radians(spread_deg)
    lo = bpy.data.objects.new(name, ld)
    lo.location = loc
    lo.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(lo)
    return lo


def setup_fog_glow(scene, threshold=2.2, size=7, mix=-0.55):
    """Restrained FOG_GLOW bloom strictly for emissive accents."""
    scene.use_nodes = True
    cn, cl = scene.node_tree.nodes, scene.node_tree.links
    cn.clear()
    rl = cn.new("CompositorNodeRLayers")
    glare = cn.new("CompositorNodeGlare")
    glare.glare_type = 'FOG_GLOW'
    glare.quality = 'HIGH'
    glare.threshold = threshold
    glare.size = size
    glare.mix = mix
    comp = cn.new("CompositorNodeComposite")
    cl.new(rl.outputs["Image"], glare.inputs["Image"])
    cl.new(glare.outputs["Image"], comp.inputs["Image"])


def audit_topology(objs):
    """Run bmesh cleanup & print exact TOPOLOGY_AUDIT stats."""
    total_verts = 0
    total_faces = 0
    total_non_manifold = 0
    for o in objs:
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-4)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        total_non_manifold += sum(1 for e in bm.edges if not e.is_manifold)
        total_verts += len(bm.verts)
        total_faces += len(bm.faces)
        bm.to_mesh(o.data)
        bm.free()
        o.data.update()
    stats = {
        "parts": len(objs),
        "verts": total_verts,
        "faces": total_faces,
        "non_manifold_edges": total_non_manifold,
    }
    print(f"TOPOLOGY_AUDIT: parts={stats['parts']} verts={stats['verts']} faces={stats['faces']} non_manifold_edges={stats['non_manifold_edges']}")
    return stats
