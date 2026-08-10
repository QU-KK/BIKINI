import bpy

names = [
    "GeometryNodeCgalJetSmooth",
    "GeometryNodeCgalBilateralSmooth",
    "GeometryNodeCgalRemoveOutliers",
    "GeometryNodeCgalOrientPolygonSoup",
    "GeometryNodeCgalArapDeform",
    "GeometryNodeCgalLscmUV",
    "GeometryNodeCgalEfficientRansac",
]

# Ensure geo nodes modifier tree
bpy.ops.mesh.primitive_cube_add()
obj = bpy.context.active_object
mod = obj.modifiers.new("GN", "NODES")
# create new tree
ng = bpy.data.node_groups.new("SmokeCGAL", "GeometryNodeTree")
mod.node_group = ng
# interface
ng.interface.new_socket(name="Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
ng.interface.new_socket(name="Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
nodes = ng.nodes
links = ng.links
ni = nodes.new("NodeGroupInput")
no = nodes.new("NodeGroupOutput")

ok = []
fail = []
for name in names:
    try:
        n = nodes.new(name)
        ok.append(f"{name} ui={n.bl_label!r}")
        nodes.remove(n)
    except Exception as e:
        fail.append(f"{name}: {e}")

# Functional smoke: Jet Smooth on cube verts via Mesh to Points path - just execute a simple chain
# Grid mesh open for LSCM
bpy.ops.mesh.primitive_grid_add(x_subdivisions=8, y_subdivisions=8, size=2)
grid = bpy.context.active_object
mod2 = grid.modifiers.new("GN2", "NODES")
ng2 = bpy.data.node_groups.new("SmokeLSCM", "GeometryNodeTree")
mod2.node_group = ng2
ng2.interface.new_socket(name="Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
ng2.interface.new_socket(name="Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
inp = ng2.nodes.new("NodeGroupInput")
out = ng2.nodes.new("NodeGroupOutput")
lscm = ng2.nodes.new("GeometryNodeCgalLscmUV")
ng2.links.new(inp.outputs[0], lscm.inputs[0])
ng2.links.new(lscm.outputs[0], out.inputs[0])
# force depsgraph eval
deps = bpy.context.evaluated_depsgraph_get()
grid_eval = grid.evaluated_get(deps)
me = grid_eval.to_mesh()
has_uv = "UV" in me.attributes
print("LSCM_UV_ATTR", has_uv, "verts", len(me.vertices))
grid_eval.to_mesh_clear()

# Point cloud RANSAC: sample points from cube
bpy.ops.mesh.primitive_cube_add()
cube = bpy.context.active_object
mod3 = cube.modifiers.new("GN3", "NODES")
ng3 = bpy.data.node_groups.new("SmokeRansac", "GeometryNodeTree")
mod3.node_group = ng3
ng3.interface.new_socket(name="Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
ng3.interface.new_socket(name="Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
i3 = ng3.nodes.new("NodeGroupInput")
o3 = ng3.nodes.new("NodeGroupOutput")
dist = ng3.nodes.new("GeometryNodeDistributePointsOnFaces")
if "Density" in dist.inputs:
    try:
        dist.inputs["Density"].default_value = 50.0
    except Exception:
        pass
ransac = ng3.nodes.new("GeometryNodeCgalEfficientRansac")
ng3.links.new(i3.outputs[0], dist.inputs[0])
ng3.links.new(dist.outputs[0], ransac.inputs[0])
ng3.links.new(ransac.outputs[0], o3.inputs[0])
deps = bpy.context.evaluated_depsgraph_get()
try:
    ce = cube.evaluated_get(deps)
    print("RANSAC_EVAL_OK", ce is not None)
except Exception as e:
    print("RANSAC_EVAL_ERR", e)

print("OK_COUNT", len(ok))
for line in ok:
    print("OK", line)
print("FAIL_COUNT", len(fail))
for line in fail:
    print("FAIL", line)