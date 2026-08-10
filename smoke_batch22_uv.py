"""Smoke: register + run new UV parameterizer nodes + distortion."""
import bpy
from collections import Counter

NODES = [
    "GeometryNodeCgalMeanValueUV",
    "GeometryNodeCgalDiscreteAuthalicUV",
    "GeometryNodeCgalBarycentricUV",
    "GeometryNodeCgalIterativeAuthalicUV",
    "GeometryNodeCgalUVDistortion",
]

def run_uv(node_type):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=6, y_subdivisions=6, size=2)
    obj = bpy.context.active_object
    mod = obj.modifiers.new("GN", "NODES")
    ng = bpy.data.node_groups.new(node_type, "GeometryNodeTree")
    mod.node_group = ng
    ng.interface.new_socket(name="Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket(name="Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    ni = ng.nodes.new("NodeGroupInput")
    no = ng.nodes.new("NodeGroupOutput")
    uvn = ng.nodes.new(node_type)
    st = ng.nodes.new("GeometryNodeStoreNamedAttribute")
    st.data_type = "FLOAT_VECTOR"
    st.domain = "CORNER"
    st.inputs["Name"].default_value = "UVMap"
    ng.links.new(ni.outputs[0], st.inputs["Geometry"])
    ng.links.new(uvn.outputs["UV"], st.inputs["Value"])
    ng.links.new(st.outputs["Geometry"], no.inputs[0])
    deps = bpy.context.evaluated_depsgraph_get()
    me = obj.evaluated_get(deps).to_mesh()
    a = me.attributes.get("UVMap")
    c = Counter()
    nz = 0
    for it in a.data:
        v = it.vector
        if abs(v.x) > 1e-8 or abs(v.y) > 1e-8:
            nz += 1
        c[(round(v.x, 3), round(v.y, 3))] += 1
    print(node_type, "corners", len(a.data), "nz", nz, "unique", len(c), "OK" if nz > 10 else "BAD")
    obj.evaluated_get(deps).to_mesh_clear()

def run_distortion():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=6, y_subdivisions=6, size=2)
    obj = bpy.context.active_object
    mod = obj.modifiers.new("GN", "NODES")
    ng = bpy.data.node_groups.new("Dist", "GeometryNodeTree")
    mod.node_group = ng
    ng.interface.new_socket(name="Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket(name="Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    ni = ng.nodes.new("NodeGroupInput")
    no = ng.nodes.new("NodeGroupOutput")
    uvn = ng.nodes.new("GeometryNodeCgalLscmUV")
    dist = ng.nodes.new("GeometryNodeCgalUVDistortion")
    st_uv = ng.nodes.new("GeometryNodeStoreNamedAttribute")
    st_uv.data_type = "FLOAT_VECTOR"
    st_uv.domain = "CORNER"
    st_uv.inputs["Name"].default_value = "UVMap"
    st_a = ng.nodes.new("GeometryNodeStoreNamedAttribute")
    st_a.data_type = "FLOAT"
    st_a.domain = "FACE"
    st_a.inputs["Name"].default_value = "AreaStretch"
    ng.links.new(ni.outputs[0], st_uv.inputs["Geometry"])
    ng.links.new(uvn.outputs["UV"], st_uv.inputs["Value"])
    ng.links.new(uvn.outputs["UV"], dist.inputs["UV"])
    ng.links.new(st_uv.outputs["Geometry"], st_a.inputs["Geometry"])
    ng.links.new(dist.outputs["Area Stretch"], st_a.inputs["Value"])
    ng.links.new(st_a.outputs["Geometry"], no.inputs[0])
    deps = bpy.context.evaluated_depsgraph_get()
    me = obj.evaluated_get(deps).to_mesh()
    a = me.attributes.get("AreaStretch")
    vals = [it.value for it in a.data]
    mean = sum(vals) / max(len(vals), 1)
    print(
        "UVDistortion faces",
        len(vals),
        "mean_area_stretch",
        round(mean, 4),
        "min",
        round(min(vals), 4),
        "max",
        round(max(vals), 4),
        "OK" if mean > 0 else "BAD",
    )
    obj.evaluated_get(deps).to_mesh_clear()

# registration check
for n in NODES:
    ok = n in dir(bpy.types) or hasattr(bpy.types, n)
    # better: try create node
print("TYPES CHECK via create:")
for n in NODES:
    try:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        ng = bpy.data.node_groups.new("t", "GeometryNodeTree")
        ng.nodes.new(n)
        print(n, "REGISTERED")
    except Exception as e:
        print(n, "FAIL", e)

for n in NODES[:-1]:
    try:
        run_uv(n)
    except Exception as e:
        print(n, "EXC", e)

try:
    run_distortion()
except Exception as e:
    print("dist EXC", e)

print("DONE")
