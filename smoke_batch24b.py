import bpy
# Isolevel
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.mesh.primitive_grid_add(x_subdivisions=8,y_subdivisions=8,size=2)
obj=bpy.context.active_object
mod=obj.modifiers.new("GN","NODES")
ng=bpy.data.node_groups.new("I","GeometryNodeTree")
mod.node_group=ng
ng.interface.new_socket(name="Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
ng.interface.new_socket(name="Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
ni=ng.nodes.new("NodeGroupInput"); no=ng.nodes.new("NodeGroupOutput")
pos=ng.nodes.new("GeometryNodeInputPosition")
sep=ng.nodes.new("ShaderNodeSeparateXYZ")
iso=ng.nodes.new("GeometryNodeCgalRefineIsolevel")
iso.inputs["Isovalue"].default_value=0.0
ng.links.new(pos.outputs["Position"], sep.inputs["Vector"])
ng.links.new(sep.outputs["X"], iso.inputs["Value"])
ng.links.new(ni.outputs[0], iso.inputs["Mesh"])
ng.links.new(iso.outputs["Mesh"], no.inputs[0])
deps=bpy.context.evaluated_depsgraph_get()
me=obj.evaluated_get(deps).to_mesh()
print("Isolevel faces", len(me.polygons), "verts", len(me.vertices), "OK" if len(me.polygons)>=49 else "BAD")
obj.evaluated_get(deps).to_mesh_clear()

# Geodesic: Index==0 via Integer Math or just first vertex selection
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=1)
obj=bpy.context.active_object
mod=obj.modifiers.new("GN","NODES")
ng=bpy.data.node_groups.new("G","GeometryNodeTree")
mod.node_group=ng
ng.interface.new_socket(name="Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
ng.interface.new_socket(name="Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
ni=ng.nodes.new("NodeGroupInput"); no=ng.nodes.new("NodeGroupOutput")
idx=ng.nodes.new("GeometryNodeInputIndex")
cmp=ng.nodes.new("FunctionNodeCompare")
cmp.data_type='INT'
cmp.operation='EQUAL'
# find integer B socket
for s in cmp.inputs:
    print(" cmp sock", s.identifier, s.type, s.name)
# Blender 5: A/B for int
for s in cmp.inputs:
    if s.identifier in ("B_INT", "B"):
        try: s.default_value=0
        except: pass
ng.links.new(idx.outputs["Index"], cmp.inputs.get("A") or cmp.inputs[0])
geo=ng.nodes.new("GeometryNodeCgalExactGeodesic")
st=ng.nodes.new("GeometryNodeStoreNamedAttribute")
st.data_type='FLOAT'; st.domain='POINT'; st.inputs["Name"].default_value="D"
ng.links.new(cmp.outputs["Result"], geo.inputs["Source"])
ng.links.new(ni.outputs[0], st.inputs["Geometry"])
ng.links.new(geo.outputs["Distance"], st.inputs["Value"])
ng.links.new(st.outputs["Geometry"], no.inputs[0])
deps=bpy.context.evaluated_depsgraph_get()
me=obj.evaluated_get(deps).to_mesh()
a=me.attributes.get("D")
vals=[it.value for it in a.data]
print("Geodesic n", len(vals), "min", round(min(vals),4), "max", round(max(vals),4), "OK" if max(vals)>0.1 else "CHECK")
obj.evaluated_get(deps).to_mesh_clear()
print("DONE")
