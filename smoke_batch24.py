import bpy
names = [
 "GeometryNodeCgalRefineIsolevel",
 "GeometryNodeCgalExactGeodesic",
 "GeometryNodeCgalSkinSurface",
]
for n in names:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    ng = bpy.data.node_groups.new("t","GeometryNodeTree")
    try:
        ng.nodes.new(n)
        print(n, "REGISTERED")
    except Exception as e:
        print(n, "FAIL", e)

# Skin surface smoke
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.mesh.primitive_uv_sphere_add(segments=8, ring_count=6, radius=0.5)
# sample a few verts as points via mesh
obj=bpy.context.active_object
mod=obj.modifiers.new("GN","NODES")
ng=bpy.data.node_groups.new("S","GeometryNodeTree")
mod.node_group=ng
ng.interface.new_socket(name="Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
ng.interface.new_socket(name="Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
ni=ng.nodes.new("NodeGroupInput"); no=ng.nodes.new("NodeGroupOutput")
m2p=ng.nodes.new("GeometryNodeMeshToPoints")
skin=ng.nodes.new("GeometryNodeCgalSkinSurface")
skin.inputs["Radius"].default_value=0.15
skin.inputs["Shrink"].default_value=0.5
skin.inputs["Subdivisions"].default_value=0
ng.links.new(ni.outputs[0], m2p.inputs["Mesh"])
ng.links.new(m2p.outputs["Points"], skin.inputs["Points"])
ng.links.new(skin.outputs["Mesh"], no.inputs[0])
deps=bpy.context.evaluated_depsgraph_get()
me=obj.evaluated_get(deps).to_mesh()
print("Skin faces", len(me.polygons), "verts", len(me.vertices), "OK" if len(me.polygons)>0 else "BAD")
obj.evaluated_get(deps).to_mesh_clear()

# Exact geodesic smoke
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
cmp=ng.nodes.new("FunctionNodeCompare"); cmp.data_type='INT'; cmp.operation='EQUAL'
cmp.inputs[3].default_value=0  # B integer - need check
geo=ng.nodes.new("GeometryNodeCgalExactGeodesic")
st=ng.nodes.new("GeometryNodeStoreNamedAttribute")
st.data_type='FLOAT'; st.domain='POINT'; st.inputs["Name"].default_value="D"
# simpler: Index == 0 as source via compare
# FunctionNodeCompare INT: input A is socket 2, B is 3 for INT in some versions
try:
    cmp.inputs["A"].default_value = 0
except: pass
# Use Boolean Math: only index 0 - use Compare with Index
ng.links.new(idx.outputs["Index"], cmp.inputs[2])  # A
# set B to 0
for s in cmp.inputs:
    if s.name=="B" and s.type=='INT':
        s.default_value=0
ng.links.new(cmp.outputs["Result"], geo.inputs["Source"])
ng.links.new(ni.outputs[0], st.inputs["Geometry"])
ng.links.new(geo.outputs["Distance"], st.inputs["Value"])
ng.links.new(st.outputs["Geometry"], no.inputs[0])
deps=bpy.context.evaluated_depsgraph_get()
me=obj.evaluated_get(deps).to_mesh()
a=me.attributes.get("D")
vals=[it.value for it in a.data]
print("Geodesic n", len(vals), "min", min(vals), "max", max(vals), "OK" if max(vals)>0 else "BAD")
obj.evaluated_get(deps).to_mesh_clear()

# Isolevel smoke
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
print("Isolevel faces", len(me.polygons), "verts", len(me.vertices), "OK" if len(me.polygons)>0 else "BAD")
obj.evaluated_get(deps).to_mesh_clear()
print("DONE")
