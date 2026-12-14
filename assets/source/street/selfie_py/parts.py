# Shared helpers of the figure's stages: meshes from rings, and decal(): flat artwork (prints, letters,
# a crest) triangulated as one outline and laid on a curved surface, its walls sunk into it.
def mkobj(n,bm):
    m=bpy.data.meshes.new(n); bm.to_mesh(m); bm.free(); o=bpy.data.objects.new(n,m); col.objects.link(o)
    for p in m.polygons: p.use_smooth=True
    return o
def ctx(o):
    for x in bpy.context.selected_objects: x.select_set(False)
    bpy.context.view_layer.objects.active=o; o.select_set(True)
def apply(o):
    dg=bpy.context.evaluated_depsgraph_get(); m=bpy.data.meshes.new_from_object(o.evaluated_get(dg),depsgraph=dg); o.modifiers.clear(); old=o.data; o.data=m; bpy.data.meshes.remove(old)
def loft(rings,close=True):
    bm=bmesh.new(); R=[[bm.verts.new(p) for p in r] for r in rings]
    for a,b in zip(R,R[1:]):
        for i in range(len(a)): j=(i+1)%len(a); bm.faces.new((a[i],a[j],b[j],b[i]))
    if close: bm.faces.new(R[0][::-1]); bm.faces.new(R[-1])
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]); return bm
# ---- tee
def se(a,b,e,n=64):
    out=[]
    for i in range(n):
        t=2*math.pi*i/n; c,s_=math.cos(t),math.sin(t); out.append((a*math.copysign(abs(c)**(2/e),c),b*math.copysign(abs(s_)**(2/e),s_)))
    return out
CAMO=cam_matrix().translation
tree_me={}
def bvh(o):
    t=BVHTree.FromPolygons([v.co for v in o.data.vertices],[p.vertices[:] for p in o.data.polygons]); tree_me[id(t)]=o.data; return t
def mk(n,bm,c,smooth=True,fixn=True):
    if fixn: bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    m=bpy.data.meshes.new(n); bm.to_mesh(m); bm.free(); o=bpy.data.objects.new(n,m); col.objects.link(o)
    for p in m.polygons: p.use_smooth=smooth
    m["c"]=c; o["c"]=c; PARTS[n]=o; return o
def loftbm(rings,closed=False,caps=True):
    bm=bmesh.new(); R=[[bm.verts.new(p) for p in r] for r in rings]
    prs=list(zip(R,R[1:]))+([(R[-1],R[0])] if closed else [])
    for a,b in prs:
        for i in range(len(a)): j=(i+1)%len(a); bm.faces.new((a[i],a[j],b[j],b[i]))
    if caps and not closed: bm.faces.new(R[0][::-1]); bm.faces.new(R[-1])
    return bm
def union2d(polys,step,extra=()):
    """CDT of overlapping polygons -> (points, triangles) of their union, with grid points for curvature"""
    vs=[];fs=[]
    for p in polys:
        if sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(p,p[1:]+p[:1]))<0: p=p[::-1]
        q=[]
        for a,b in zip(p,p[1:]+p[:1]):
            n=max(1,int((V(b)-V(a)).length/step)); q+=[V(a).lerp(V(b),k/n) for k in range(n)]
        fs.append(list(range(len(vs),len(vs)+len(q)))); vs+=q
    x0,x1=min(v.x for v in vs),max(v.x for v in vs); y0,y1=min(v.y for v in vs),max(v.y for v in vs)
    g=[]; y=y0+step*.5
    while y<y1:
        x=x0+step*.5
        while x<x1: g.append(V((x,y))); x+=step
        y+=step
    out=geometry.delaunay_2d_cdt(vs+g,[],fs,0,1e-4*step)
    P,_,F,_,_,OF=out
    keep=[f for f,o in zip(F,OF) if o]
    return P,keep
def decal(name,polys,place,c,off,step,under=.002):
    """place(p2)->(point,normal) on a surface; raised by off with walls sunk under it"""
    P,F=union2d(polys,step); bm=bmesh.new(); used=sorted({i for f in F for i in f}); top={}; bot={}
    for i in used:
        r=place(P[i])
        if r is None: continue
        h,n=r; top[i]=bm.verts.new(h+n*off); bot[i]=h-n*under
    cnt={}
    for f in F:
        if all(i in top for i in f):
            try: bm.faces.new([top[i] for i in f])
            except ValueError: continue
            for a,b in zip(f,f[1:]+f[:1]): cnt[(a,b)]=1
    low={}
    for a,b in list(cnt):
        if (b,a) not in cnt:
            for i in (a,b):
                if i not in low: low[i]=bm.verts.new(bot[i])
            bm.faces.new((top[b],top[a],low[a],low[b]))
    bm.normal_update()
    o=mk(name,bm,c,smooth=False,fixn=False)
    # outward check against the placement normal
    me=o.data; s_=0
    r=[place(P[i]) for i in used[:40]]; nn=sum((q[1] for q in r if q),V((0,0,0)))
    tot=sum((p.normal*p.area for p in me.polygons),V((0,0,0)))
    a=0
    for p in list(me.polygons)[:len(F)]: a+=p.normal.dot(nn)*p.area
    if a<0: me.flip_normals()
    for p in me.polygons: p.use_smooth=True
    me.set_sharp_from_angle(angle=.9)
    return o
def cam_place(tree,unit=lambda p:p,sm=None):
    M=cam_matrix().to_3x3()
    def f(p):
        x,y=unit(p); d=(M@V(((x-W/2)/F,-(y-H_/2)/F,-1))).normalized(); h,n,i,dd=tree.ray_cast(CAMO,d)
        if h is None: return None
        if n.dot(d)>0: n=-n
        p_=tree_me[id(tree)].polygons[i] if id(tree) in tree_me else None
        if p_:
            me_=tree_me[id(tree)]; s_=V((0,0,0))
            for k in p_.vertices: s_+=me_.vertices[k].normal/max(1e-4,(me_.vertices[k].co-h).length)
            s_.normalize(); n=s_ if s_.dot(d)<0 else -s_
        return h,n
    return f
def HP(p): return (368+p[0]/5, 20+p[1]/5)    # head crop px -> photo px
def TP(p): return (260+p[0]/3, 210+p[1]/3)   # torso crop px -> photo px
def textpolys(s,font=None,**kw):
    cu=bpy.data.curves.new("t","FONT"); cu.body=s; cu.resolution_u=3
    if font: cu.font=font
    for k,v in kw.items(): setattr(cu,k,v)
    o=bpy.data.objects.new("t",cu); col.objects.link(o); bpy.context.view_layer.update()
    m=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); 
    P=[V(v.co[:2]) for v in m.vertices]; polys=[[P[i] for i in p.vertices] for p in m.polygons]
    bpy.data.objects.remove(o); x0,x1=min(p.x for p in P),max(p.x for p in P); y0,y1=min(p.y for p in P),max(p.y for p in P)
    return [[V(((p.x-x0)/(x1-x0),(p.y-y0)/(y1-y0))) for p in q] for q in polys]   # unit box, y up
