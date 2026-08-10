import bpy
from mathutils import Vector

# Clear default cube geo nodes path: create object with GN modifier
bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=1)
sphere = bpy.context.active_object
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1, location=(3,0,0))
ico = bpy.context.active_object

# Point cloud via mesh verts for 2D tests: cube corners
bpy.ops.mesh.primitive_cube_add(size=2, location=(6,0,0))
cube = bpy.context.active_object

names = [
    "GeometryNodeCgalVsaApproximate",
    "GeometryNodeCgalMinCircle2",
    "GeometryNodeCgalMinRectangle2",
]
# Check types registered
for n in names:
    t = bpy.types.Node.bl_rna_get_subclass_py(n) if hasattr(bpy.types.Node, 'bl_rna_get_subclass_py') else None
    # Blender 5: check via node tree
print("NODE TYPES:")
# create geo node tree and try add nodes
nt = bpy.data.node_groups.new("Smoke_B26", "GeometryNodeTree")
nt.interface.new_socket(name="Geometry", in_out='INPUT', socket_type='NodeSocketGeometry')
nt.interface.new_socket(name="Geometry", in_out='OUTPUT', socket_type='NodeSocketGeometry')
# find sockets
in_node = nt.nodes.new("NodeGroupInput")
out_node = nt.nodes.new("NodeGroupOutput")
results = {}
for n in names:
    try:
        node = nt.nodes.new(n)
        results[n] = f"OK type={node.bl_idname} name={node.name} ui={getattr(node, 'bl_label', '?')}"
    except Exception as e:
        results[n] = f"FAIL {e}"

# Wire VSA: Group Input -> VSA -> Group Output on sphere object
vsa = None
for n in nt.nodes:
    if n.bl_idname == "GeometryNodeCgalVsaApproximate":
        vsa = n
        break
if vsa:
    nt.links.new(in_node.outputs[0], vsa.inputs[0])
    nt.links.new(vsa.outputs[0], out_node.inputs[0])
    # attach to ico
    mod = ico.modifiers.new("GN_VSA", "NODES")
    mod.node_group = nt
    # evaluate
    dg = bpy.context.evaluated_depsgraph_get()
    ico_eval = ico.evaluated_get(dg)
    me = ico_eval.to_mesh()
    results["VSA_eval"] = f"verts={len(me.vertices)} faces={len(me.polygons)} proxies={vsa.outputs[1].default_value if hasattr(vsa.outputs[1],'default_value') else '?'}"
    ico_eval.to_mesh_clear()

# Min circle / rectangle on separate trees with cube
for ntype, label in [("GeometryNodeCgalMinCircle2","MC"), ("GeometryNodeCgalMinRectangle2","MR")]:
    ng = bpy.data.node_groups.new(f"Smoke_{label}", "GeometryNodeTree")
    ng.interface.new_socket(name="Geometry", in_out='INPUT', socket_type='NodeSocketGeometry')
    ng.interface.new_socket(name="Geometry", in_out='OUTPUT', socket_type='NodeSocketGeometry')
    gi = ng.nodes.new("NodeGroupInput")
    go = ng.nodes.new("NodeGroupOutput")
    try:
        node = ng.nodes.new(ntype)
        ng.links.new(gi.outputs[0], node.inputs[0])
        ng.links.new(node.outputs[0], go.inputs[0])
        mod = cube.modifiers.new(f"GN_{label}", "NODES")
        mod.node_group = ng
        dg = bpy.context.evaluated_depsgraph_get()
        ce = cube.evaluated_get(dg)
        me = ce.to_mesh()
        results[f"{label}_eval"] = f"verts={len(me.vertices)} faces={len(me.polygons)}"
        ce.to_mesh_clear()
    except Exception as e:
        results[f"{label}_eval"] = f"FAIL {e}"

for k,v in results.items():
    print(f"{k}: {v}")
print("SMOKE_DONE")
