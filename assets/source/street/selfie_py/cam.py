# The reference camera the figure was modeled against (Blender frame, 1 unit = 1 m): project() and
# unproject() map between its pixels and the world, which is how prints and lettering find their place.
import bpy, math
from mathutils import Matrix, Vector
F=708.0; W,H_=768,1020
CAM=dict(x=-0.085,d=1.40,h=1.45,pitch=16.8,yaw=0.0,roll=2.8)
def cam_matrix():
    c=CAM
    # camera looks +Y
    R=Matrix.Rotation(math.radians(c['yaw']),4,'Z')@Matrix.Rotation(math.radians(90-c['pitch']),4,'X')@Matrix.Rotation(math.radians(c['roll']),4,'Z')
    return Matrix.Translation((c['x'],-c['d'],c['h']))@R
def project(p):
    q=cam_matrix().inverted()@Vector(p)
    return (W/2+F*q.x/-q.z, H_/2-F*q.y/-q.z)
def unproject(px,py,y):
    M=cam_matrix(); o=M.translation
    d=(M.to_3x3()@Vector(((px-W/2)/F,-(py-H_/2)/F,-1)))
    return o+d*((y-o.y)/d.y)
