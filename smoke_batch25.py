import bpy
for n in ("GeometryNodeCgalUnionOfBalls","GeometryNodeCgalMinSphereOfSpheres"):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    ng=bpy.data.node_groups.new("t","GeometryNodeTree")
    try:
        ng.nodes.new(n); print(n,"REGISTERED")
    except Exception as e:
        print(n,"FAIL",e)

# Union of balls - few points
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.5)
obj=bpy.context.active_object
mod=obj.modifiers.new("GN","NODES")
ng=bpy.data.node_groups.new("U","GeometryNodeTree")
mod.node_group=ng
ng.interface.new_socket(name="Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
ng.interface.new_socket(name="Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
ni=ng.nodes.new("NodeGroupInput"); no=ng.nodes.new("NodeGroupOutput")
m2p=ng.nodes.new("GeometryNodeMeshToPoints")
ub=ng.nodes.new("GeometryNodeCgalUnionOfBalls")
ub.inputs["Radius"].default_value=0.25
ub.inputs["Subdivisions"].default_value=0
ub.inputs["Max Points"].default_value=32
ng.links.new(ni.outputs[0], m2p.inputs["Mesh"])
ng.links.new(m2p.outputs["Points"], ub.inputs["Points"])
ng.links.new(ub.outputs["Mesh"], no.inputs[0])
deps=bpy.context.evaluated_depsgraph_get()
me=obj.evaluated_get(deps).to_mesh()
print("Union faces", len(me.polygons), "verts", len(me.vertices), "OK" if len(me.polygons)>0 else "BAD")
obj.evaluated_get(deps).to_mesh_clear()

# Min sphere of spheres
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.mesh.primitive_cube_add(size=1)
obj=bpy.context.active_object
mod=obj.modifiers.new("GN","NODES")
ng=bpy.data.node_groups.new("M","GeometryNodeTree")
mod.node_group=ng
ng.interface.new_socket(name="Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
ng.interface.new_socket(name="Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
ni=ng.nodes.new("NodeGroupInput"); no=ng.nodes.new("NodeGroupOutput")
ms=ng.nodes.new("GeometryNodeCgalMinSphereOfSpheres")
ms.inputs["Ball Radius"].default_value=0.2
ng.links.new(ni.outputs[0], ms.inputs["Points"])
ng.links.new(ms.outputs["Mesh"], no.inputs[0])
deps=bpy.context.evaluated_depsgraph_get()
me=obj.evaluated_get(deps).to_mesh()
print("MinSphereSpheres faces", len(me.polygons), "OK" if len(me.polygons)>0 else "BAD")
obj.evaluated_get(deps).to_mesh_clear()
print("DONE")
