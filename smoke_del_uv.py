import bpy
gone = [
 "GeometryNodeCgalDiscreteConformalUV",
 "GeometryNodeCgalMeanValueUV",
 "GeometryNodeCgalDiscreteAuthalicUV",
 "GeometryNodeCgalBarycentricUV",
 "GeometryNodeCgalIterativeAuthalicUV",
]
keep = ["GeometryNodeCgalLscmUV", "GeometryNodeCgalArapUV", "GeometryNodeCgalUVDistortion"]
ng = bpy.data.node_groups.new("t","GeometryNodeTree")
for n in gone:
    try:
        ng.nodes.new(n); print(n, "STILL_THERE")
    except: print(n, "GONE")
for n in keep:
    try:
        ng.nodes.new(n); print(n, "OK")
    except Exception as e: print(n, "MISSING", e)
print("DONE")
