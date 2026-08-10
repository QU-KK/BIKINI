import bpy

# 1) Soup type must be gone
soup_name = "GeometryNodeCgalOrientPolygonSoup"
print("SOUP_GONE", soup_name not in dir(bpy.types))

# 2) LSCM type exists
lscm_name = "GeometryNodeCgalLscmUV"
print("LSCM_TYPE", lscm_name in dir(bpy.types))

# 3) Open grid + field LSCM + Store Named Attribute corner UV
bpy.ops.mesh.primitive_grid_add(x_subdivisions=8, y_subdivisions=8, size=2)
obj = bpy.context.active_object
mod = obj.modifiers.new("GN", "NODES")
ng = bpy.data.node_groups.new("SmokeLSCMField", "GeometryNodeTree")
mod.node_group = ng
ng.interface.new_socket(name="Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
ng.interface.new_socket(name="Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
nodes = ng.nodes
links = ng.links
ni = nodes.new("NodeGroupInput")
no = nodes.new("NodeGroupOutput")
lscm = nodes.new("GeometryNodeCgalLscmUV")
# sockets
in_names = [s.name for s in lscm.inputs]
out_names = [s.name for s in lscm.outputs]
print("LSCM_INPUTS", in_names)
print("LSCM_OUTPUTS", out_names)
assert "Geometry" not in in_names and "Geometry" not in out_names
assert "Seam" in in_names and "Selection" in in_names and "UV" in out_names

store = nodes.new("GeometryNodeStoreNamedAttribute")
store.data_type = "FLOAT2"
store.domain = "CORNER"
# Blender version: name socket
if "Name" in store.inputs:
    store.inputs["Name"].default_value = "UVMap"
# Value may be FLOAT2 or Vector depending on data type
val_sock = None
for s in store.inputs:
    if s.name in ("Value", "Value "):
        val_sock = s
        break
if val_sock is None:
    # try last non-geometry input
    for s in store.inputs:
        if s.type != "GEOMETRY" and s.name not in ("Selection", "Name"):
            val_sock = s

links.new(ni.outputs[0], store.inputs["Geometry"])
links.new(lscm.outputs["UV"], store.inputs["Value"] if "Value" in store.inputs else val_sock)
links.new(store.outputs["Geometry"], no.inputs[0])

deps = bpy.context.evaluated_depsgraph_get()
obj_eval = obj.evaluated_get(deps)
me = obj_eval.to_mesh()
# Check corner UV attribute
attrs = [a.name for a in me.attributes]
print("ATTRS", attrs)
has = False
non_zero = 0
if "UVMap" in me.attributes:
    a = me.attributes["UVMap"]
    print("UVMAP_DOMAIN", a.domain, "TYPE", a.data_type, "LEN", len(a.data))
    has = True
    for i, item in enumerate(a.data):
        v = item.vector if hasattr(item, "vector") else None
        if v is None and hasattr(item, "value"):
            v = item.value
        if v is not None:
            # float2 or float3
            if hasattr(v, "x"):
                if abs(v.x) > 1e-8 or abs(v.y) > 1e-8:
                    non_zero += 1
            elif len(v) >= 2 and (abs(v[0]) > 1e-8 or abs(v[1]) > 1e-8):
                non_zero += 1
        if i > 500:
            break
print("UVMAP_HAS", has, "NONZERO_SAMPLES", non_zero)
obj_eval.to_mesh_clear()

# 4) Closed cube without seams should still not crash (may yield zeros)
bpy.ops.mesh.primitive_cube_add()
cube = bpy.context.active_object
mod2 = cube.modifiers.new("GN2", "NODES")
ng2 = bpy.data.node_groups.new("SmokeLSCMCube", "GeometryNodeTree")
mod2.node_group = ng2
ng2.interface.new_socket(name="Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
ng2.interface.new_socket(name="Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
i2 = ng2.nodes.new("NodeGroupInput")
o2 = ng2.nodes.new("NodeGroupOutput")
l2 = ng2.nodes.new("GeometryNodeCgalLscmUV")
s2 = ng2.nodes.new("GeometryNodeStoreNamedAttribute")
s2.data_type = "FLOAT_VECTOR"
s2.domain = "CORNER"
if "Name" in s2.inputs:
    s2.inputs["Name"].default_value = "UVMap"
ng2.links.new(i2.outputs[0], s2.inputs["Geometry"])
ng2.links.new(l2.outputs["UV"], s2.inputs["Value"])
ng2.links.new(s2.outputs["Geometry"], o2.inputs[0])
try:
    deps = bpy.context.evaluated_depsgraph_get()
    ce = cube.evaluated_get(deps)
    print("CUBE_EVAL_OK", ce is not None)
except Exception as e:
    print("CUBE_EVAL_ERR", e)

print("SMOKE_DONE")