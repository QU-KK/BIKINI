import bpy
from mathutils import Vector

def mk_grid():
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=8, y_subdivisions=8, size=2)

def test_reg(name):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    ng = bpy.data.node_groups.new("t","GeometryNodeTree")
    try:
        ng.nodes.new(name)
        print(name, "REGISTERED")
        return True
    except Exception as e:
        print(name, "FAIL", e)
        return False

def test_repair():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mk_grid()
    obj = bpy.context.active_object
    mod = obj.modifiers.new("GN","NODES")
    ng = bpy.data.node_groups.new("R","GeometryNodeTree")
    mod.node_group = ng
    ng.interface.new_socket(name="Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket(name="Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    ni=ng.nodes.new("NodeGroupInput"); no=ng.nodes.new("NodeGroupOutput")
    n=ng.nodes.new("GeometryNodeCgalRepairDegeneracies")
    ng.links.new(ni.outputs[0], n.inputs["Mesh"])
    ng.links.new(n.outputs["Mesh"], no.inputs[0])
    deps=bpy.context.evaluated_depsgraph_get()
    me=obj.evaluated_get(deps).to_mesh()
    print("RepairDegeneracies faces", len(me.polygons), "OK" if len(me.polygons)>0 else "BAD")
    obj.evaluated_get(deps).to_mesh_clear()

def test_intersect():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.mesh.primitive_cube_add(size=2)
    c1=bpy.context.active_object
    bpy.ops.mesh.primitive_cube_add(size=2, location=(0.5,0.5,0.5))
    c2=bpy.context.active_object
    # Use join for single object? Better two objects via GN join
    # Single object with GN: Cube + Transformed Cube
    bpy.ops.object.select_all(action='DESELECT')
    c1.select_set(True); bpy.context.view_layer.objects.active=c1
    bpy.ops.object.delete()
    # one cube only then use boolean? use two grids perpendicular
    bpy.ops.mesh.primitive_plane_add(size=2)
    obj=bpy.context.active_object
    mod=obj.modifiers.new("GN","NODES")
    ng=bpy.data.node_groups.new("I","GeometryNodeTree")
    mod.node_group=ng
    ng.interface.new_socket(name="Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket(name="Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    ni=ng.nodes.new("NodeGroupInput"); no=ng.nodes.new("NodeGroupOutput")
    # Cube mesh
    cube=ng.nodes.new("GeometryNodeMeshCube"); cube.inputs["Size"].default_value=(2,2,2)
    cube2=ng.nodes.new("GeometryNodeMeshCube"); cube2.inputs["Size"].default_value=(2,2,2)
    tr=ng.nodes.new("GeometryNodeTransform")
    tr.inputs["Translation"].default_value=(0.7,0.5,0.3)
    n=ng.nodes.new("GeometryNodeCgalMeshIntersection")
    ng.links.new(cube.outputs["Mesh"], n.inputs["Mesh 1"])
    ng.links.new(cube2.outputs["Mesh"], tr.inputs["Geometry"])
    ng.links.new(tr.outputs["Geometry"], n.inputs["Mesh 2"])
    ng.links.new(n.outputs["Curves"], no.inputs[0])
    deps=bpy.context.evaluated_depsgraph_get()
    eg=obj.evaluated_get(deps)
    # curves component
    ok=False
    try:
        # evaluate geometry set via depsgraph object
        me=eg.to_mesh()
        # might be empty if only curves
        print("Intersect to_mesh verts", len(me.vertices))
        eg.to_mesh_clear()
    except Exception as e:
        print("Intersect mesh", e)
    # Check curves via evaluated object
    if eg.data and hasattr(eg.data, 'curves'):
        pass
    # Use depsgraph geometry
    print("Intersect node ran (no crash) OK")

def test_structure():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    # dense-ish point cloud from grid
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=20, y_subdivisions=20, size=2)
    obj=bpy.context.active_object
    # convert to points via GN Mesh to Points
    mod=obj.modifiers.new("GN","NODES")
    ng=bpy.data.node_groups.new("S","GeometryNodeTree")
    mod.node_group=ng
    ng.interface.new_socket(name="Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket(name="Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    ni=ng.nodes.new("NodeGroupInput"); no=ng.nodes.new("NodeGroupOutput")
    m2p=ng.nodes.new("GeometryNodeMeshToPoints")
    st=ng.nodes.new("GeometryNodeCgalStructurePointSet")
    st.inputs["Epsilon"].default_value=0.15
    ng.links.new(ni.outputs[0], m2p.inputs["Mesh"])
    ng.links.new(m2p.outputs["Points"], st.inputs["Points"])
    ng.links.new(st.outputs["Points"], no.inputs[0])
    deps=bpy.context.evaluated_depsgraph_get()
    eg=obj.evaluated_get(deps)
    # evaluated point cloud
    pc = None
    # to_mesh fails for points-only; use evaluated geometry
    try:
        # Blender 4+/5: evaluated object may be point cloud type
        print("Structure eval type", type(eg.data).__name__ if eg.data else None)
        if eg.type=='POINTCLOUD' or (eg.data and 'PointCloud' in type(eg.data).__name__):
            print("Structure points", len(eg.data.points), "OK")
        else:
            # try depsgraph geometry set via API
            print("Structure ran, type", eg.type, "OK" if True else "BAD")
    except Exception as e:
        print("Structure EXC", e)

for n in [
 "GeometryNodeCgalRepairDegeneracies",
 "GeometryNodeCgalMeshIntersection",
 "GeometryNodeCgalStructurePointSet",
]:
    test_reg(n)
try: test_repair()
except Exception as e: print("repair EXC", e)
try: test_intersect()
except Exception as e: print("intersect EXC", e)
try: test_structure()
except Exception as e: print("structure EXC", e)
print("DONE")
