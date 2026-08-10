import bpy
names = [
 "GeometryNodeCgalArapUV",
 "GeometryNodeCgalDiscreteConformalUV",
 "GeometryNodeCgalPointRegionGrowing",
 "GeometryNodeCgalLscmUV",
 "GeometryNodeCgalJetSmooth",
 "GeometryNodeCgalArapDeform",
]
for n in names:
    print(n, "OK" if hasattr(bpy.types, n) else "MISSING")

# LSCM field still works
bpy.ops.mesh.primitive_grid_add(x_subdivisions=5, y_subdivisions=5, size=2)
obj = bpy.context.active_object
mod = obj.modifiers.new("GN", "NODES")
ng = bpy.data.node_groups.new("T", "GeometryNodeTree")
mod.node_group = ng
ng.interface.new_socket(name="Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
ng.interface.new_socket(name="Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
ni = ng.nodes.new("NodeGroupInput")
no = ng.nodes.new("NodeGroupOutput")
for type_name in ["GeometryNodeCgalArapUV", "GeometryNodeCgalDiscreteConformalUV"]:
    n = ng.nodes.new(type_name)
    print(type_name, "inputs", [s.name for s in n.inputs], "outputs", [s.name for s in n.outputs])
    ng.nodes.remove(n)
prg = ng.nodes.new("GeometryNodeCgalPointRegionGrowing")
print("PointRG inputs", [s.name for s in prg.inputs])
store = ng.nodes.new("GeometryNodeStoreNamedAttribute")
store.data_type = "FLOAT2"
store.domain = "CORNER"
store.inputs["Name"].default_value = "UVMap"
lscm = ng.nodes.new("GeometryNodeCgalLscmUV")
ng.links.new(ni.outputs[0], store.inputs["Geometry"])
ng.links.new(lscm.outputs["UV"], store.inputs["Value"])
ng.links.new(store.outputs["Geometry"], no.inputs[0])
deps = bpy.context.evaluated_depsgraph_get()
me = obj.evaluated_get(deps).to_mesh()
a = me.attributes.get("UVMap")
nz = 0
if a:
    for it in a.data:
        v = it.vector
        if abs(v.x) > 1e-8 or abs(v.y) > 1e-8:
            nz += 1
print("LSCM_CORNER_NZ", nz)
obj.evaluated_get(deps).to_mesh_clear()
print("SMOKE_OK")