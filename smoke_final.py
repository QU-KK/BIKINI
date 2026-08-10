import bpy

print("SOUP_IN_TYPES", hasattr(bpy.types, "GeometryNodeCgalOrientPolygonSoup"))
print("LSCM_IN_TYPES", hasattr(bpy.types, "GeometryNodeCgalLscmUV"))

bpy.ops.mesh.primitive_grid_add(x_subdivisions=6, y_subdivisions=6, size=2)
obj = bpy.context.active_object
mod = obj.modifiers.new("GN", "NODES")
ng = bpy.data.node_groups.new("LSCMField", "GeometryNodeTree")
mod.node_group = ng
ng.interface.new_socket(name="Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
ng.interface.new_socket(name="Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
ni = ng.nodes.new("NodeGroupInput")
no = ng.nodes.new("NodeGroupOutput")
lscm = ng.nodes.new("GeometryNodeCgalLscmUV")
store = ng.nodes.new("GeometryNodeStoreNamedAttribute")
store.data_type = "FLOAT2"
store.domain = "CORNER"
store.inputs["Name"].default_value = "UVMap"
print("SOCKETS_IN", [s.name for s in lscm.inputs])
print("SOCKETS_OUT", [s.name for s in lscm.outputs])
ng.links.new(ni.outputs[0], store.inputs["Geometry"])
ng.links.new(lscm.outputs["UV"], store.inputs["Value"])
ng.links.new(store.outputs["Geometry"], no.inputs[0])
deps = bpy.context.evaluated_depsgraph_get()
me = obj.evaluated_get(deps).to_mesh()
a = me.attributes.get("UVMap")
nz = 0
if a:
    for item in a.data:
        v = item.vector
        if abs(v.x) > 1e-8 or abs(v.y) > 1e-8:
            nz += 1
print("CORNER_UVMAP", a.domain if a else None, a.data_type if a else None, "nonzero", nz, "of", len(a.data) if a else 0)
obj.evaluated_get(deps).to_mesh_clear()
print("OK")