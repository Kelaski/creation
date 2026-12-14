# The oversized tee: a torso and two sleeve tubes fused by a voxel remesh, pushed off the body, given
# its folds (tee_params.py), cut at the hems and neck; then the ribbed collar.
rings=[[(xc+x,yc+y,z) for x,y in se(a,b,e)] for z,xc,yc,a,b,e in T["torso"]]
torso=mkobj("t_torso",loft(rings)); parts=[torso]; AX={}
for sd in "RL":
    s0=J["upperarm01."+sd][0]; el=J["lowerarm01."+sd][0]; d=(el-s0); Ln=d.length; d.normalize()
    out=V((-1 if sd=="R" else 1,0,0)); u=(out-d*out.dot(d)).normalized(); w=d.cross(u); AX[sd]=(s0,d,Ln,u,w)
    rs=[]
    for t,ru,rw,off in T["sleeve"+sd]:
        c=s0+d*(Ln*t)+u*off; rs.append([c+u*x+w*y for x,y in se(ru,rw,2.1,40)])
    parts.append(mkobj("t_sl"+sd,loft(rs)))
ctx(torso)
for p in parts: p.select_set(True)
bpy.ops.object.join(); tee=torso; tee.name="tee"
m=tee.modifiers.new("r","REMESH"); m.mode='VOXEL'; m.voxel_size=T["voxel"]; apply(tee)
bm=bmesh.new(); bm.from_mesh(tee.data)
def smooth(n,vs=None,f=.5):
    for _ in range(n): bmesh.ops.smooth_vert(bm,verts=vs or bm.verts[:],factor=f,use_axis_x=True,use_axis_y=True,use_axis_z=True)
smooth(T["smooth"])
isarm=lambda v: bool(BODY["arm"][v.index])
def bvh_of(pred):
    ok=[pred(v) for v in me.vertices]
    return BVHTree.FromPolygons([v.co for v in me.vertices],[p.vertices[:] for p in me.polygons if all(ok[i] for i in p.vertices)])
bt=bvh_of(lambda v: not isarm(v)); ba=bvh_of(isarm)
def axd(p,s):
    s0,d,Ln,_,_=AX[s]; k=(p-s0).dot(d); return k,(p-(s0+d*k)).length
def keepout(gap=.007,armgap=.006):
    n0=n1=0
    for v in bm.verts:
        h,n,i,dd=bt.find_nearest(v.co)
        if dd is not None and dd<.10 and (v.co-h).dot(n)<gap: v.co=h+n*gap; n0+=1
        insl=any(0<axd(v.co,s)[0]<AX[s][2]*1.2 and axd(v.co,s)[1]<.125 for s in "RL")
        if not insl:
            h,n,i,dd=ba.find_nearest(v.co)
            if dd is not None and dd<.08 and (v.co-h).dot(n)<armgap:
                cd=(V((.012,0,v.co.z))-v.co).normalized(); v.co=v.co+cd*(dd+armgap if (v.co-h).dot(n)<0 else armgap-dd); n1+=1
    return n0,n1
for _ in range(3): print("keepout",keepout()); smooth(3)
keepout()
def ss(a,b,x): t=max(0,min(1,(x-a)/(b-a))); return t*t*(3-2*t)
bm.normal_update(); disp={}
for v in bm.verts:
    p=v.co; n=v.normal; d=0
    if not any(axd(p,s)[0]>.02 and axd(p,s)[1]<.125 and abs(p.x-.012)>.17 for s in "RL"):
        front=n.y<-.1
        for (x0,z0,x1,z1,wd,amp,ske,fr) in T["folds"]:
            if fr!=front: continue
            tt=(z0-p.z)/(z0-z1); xx=x0+(x1-x0)*tt; k=ss(0,.6,tt); q=(p.x-xx)/wd; q*=1.9 if q*ske>0 else .75
            d+=amp*k*(math.exp(-q*q)-.45*math.exp(-(q-1.9*(1 if ske>0 else -1))**2))
    for (cx,cz,ang,wd,ln,amp,fr) in T["creases"]:
        if (n.y<.15)!=fr: continue
        dx,dz=p.x-cx,p.z-cz; ca,sa=math.cos(math.radians(ang)),math.sin(math.radians(ang)); al=dx*ca+dz*sa; ac=-dx*sa+dz*ca
        if -.03<al<ln+.03: d+=amp*ss(-.03,.03,al)*(1-ss(ln*.4,ln+.03,al))*(math.exp(-(ac/wd)**2)-.5*math.exp(-((ac-1.7*wd)/wd)**2))
    for s in "RL":
        k,r=axd(p,s)
        if r<.135 and abs(p.x-.012)>.16 and k>0: d-=.0030*math.exp(-((k-AX[s][2]*.16)/.007)**2)+.0016*math.exp(-((k-AX[s][2]*T["len"+s]+.042)/.006)**2)
    if p.z<.95: d-=.0016*math.exp(-((p.z-T["hem"]-.022)/.006)**2)
    d+=T["nz"]*noise.noise(V((p.x*9,p.y*9,p.z*5))); disp[v]=d
for v,d in disp.items(): v.co+=v.normal*d
smooth(2); print("keepout",keepout()); smooth(1)
nk=V(T["neck_c"]); ra,rf,rk=T["neck_r"]
def nang(p): q=p-nk; r_=rf if q.y<0 else rk; return math.hypot(q.x/ra,q.y/r_), math.atan2(q.y/r_,q.x/ra)
def npt(a_,k=1.0):
    c_,s_=math.cos(a_),math.sin(a_); e=2/2.5; f=lambda q:math.copysign(abs(q)**e,q)
    return nk.x+k*ra*f(c_), nk.y+k*(rf if s_<0 else rk)*f(s_)
def cutplane(pred,co,no):
    g=[f for f in bm.faces if all(pred(v.co) for v in f.verts)]; gs=set(g)
    for f in g: gs.update(f.verts); gs.update(f.edges)
    bmesh.ops.bisect_plane(bm,geom=list(gs),plane_co=co,plane_no=no)
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if pred(v.co) and (v.co-co).dot(no)>1e-5],context='VERTS')
cutplane(lambda p: p.z<.95,V((0,0,T["hem"])),V((0,0,-1)))
dele=[]
for f in bm.faces:
    c=f.calc_center_median()
    for s in "RL":
        s0,d,Ln,u,w=AX[s]; k,r=axd(c,s)
        if k>Ln*T["len"+s]-.020 and k<Ln*T["len"+s]+.03 and r<.13 and not((c.x-T["tx"])**2/(.222**2)+(c.y/.15)**2<.97): dele.append(f)
bmesh.ops.delete(bm,geom=dele,context='FACES')
for v in bm.verts:   # sleeve hems onto their plane
    if v.is_boundary:
        for s in "RL":
            s0,d,Ln,u,w=AX[s]; k,r=axd(v.co,s)
            if r<.15 and abs(k-Ln*T["len"+s])<.04: v.co+=d*(Ln*T["len"+s]-.016-k)
bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z>1.42 and nang(v.co)[0]<1],context='VERTS')
def biggest():
    seen=set(); isl=[]
    for v in bm.verts:
        if v in seen: continue
        st=[v]; seen.add(v); c=[]
        while st:
            x=st.pop(); c.append(x)
            for e in x.link_edges:
                y=e.other_vert(x)
                if y not in seen: seen.add(y); st.append(y)
        isl.append(c)
    isl.sort(key=len); bmesh.ops.delete(bm,geom=[v for c in isl[:-1] for v in c],context='VERTS')
biggest()
NB=[v for v in bm.verts if v.is_boundary and v.co.z>1.42 and nang(v.co)[0]<1.5]
for v in NB: v.co.x,v.co.y=npt(nang(v.co)[1])
for _ in range(10):
    mv={}
    for v in bm.verts:
        if v.is_boundary:
            nb=[e.other_vert(v).co for e in v.link_edges if e.is_boundary]
            if len(nb)==2: mv[v]=(nb[0]+nb[1])*.25+v.co*.5
    for v,c in mv.items(): v.co=c
for v in NB: v.co.x,v.co.y=npt(nang(v.co)[1])
bm.to_mesh(tee.data)
BMT=bm.copy()
# collar: a ribbed band round the neck, half sunk into the tee
tb=BVHTree.FromBMesh(bm); bm.free(); N=96; rings=[]
prev=None
for i in range(N):
    a_=2*math.pi*i/N; pts=[]
    o_=V((*npt(a_,1.23),1.8)); h=tb.ray_cast(o_,V((0,0,-1))); pout=h[0]; no=h[1] if h[1].z>0 else -h[1]
    o2=V((*npt(a_,1.02),1.8)); h=tb.ray_cast(o2,V((0,0,-1))); pin=h[0]
    pts=[pout,pin,no]; rings.append(pts)
def sm(k,n=6):
    for _ in range(n):
        q=[r[k].copy() for r in rings]
        for i in range(N): rings[i][k]=(q[i-1]+q[(i+1)%N])*.25+q[i]*.5
for k in range(3): sm(k)
cb=[]
for i,(po,pi_,no) in enumerate(rings):
    no=no.normalized(); t_=(pi_-po); L_=t_.length; t_.normalize(); e=po+t_*.026; rib=.0005*(1 if i%2 else -1)
    w_=min(L_,.026); cb.append([po-no*.003, po+no*.0012, po+t_*.002+no*.0030, po+t_*w_*.5+no*(.0036+rib), po+t_*w_*.92+no*(.0036+rib), po+t_*w_+no*.002, po+t_*(w_+.0005)-no*.003, po+t_*w_*.5-no*.004])
collar=mkobj("collar",loft([r for r in cb]+[cb[0]],close=False))
bm=bmesh.new(); bm.from_mesh(collar.data); bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=1e-5); bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]); bm.to_mesh(collar.data); bm.free()
for p in tee.data.polygons: p.use_smooth=True
print("tee",len(tee.data.polygons))

# the tee's neck edge ends under the middle of the band, on a clean curve
MID=[r_[3].lerp(r_[7],.75) for r_ in cb]
def midat(a_):
    q=(a_%(2*math.pi))/(2*math.pi)*N; i=int(q)%N; return MID[i].lerp(MID[(i+1)%N],q-int(q))
km=lambda v: nang(midat(nang(v)[1]))[0]
for _ in range(2): bmesh.ops.delete(BMT,geom=[v for v in BMT.verts if v.co.z>1.42 and nang(v.co)[0]<1.6 and nang(v.co)[0]<km(v.co)+.01],context='VERTS')
lone=[v for v in BMT.verts if v.co.z>1.42 and nang(v.co)[0]<1.6 and v.is_boundary and len(v.link_faces)==1]; bmesh.ops.delete(BMT,geom=lone,context='VERTS')
for v in BMT.verts:
    if v.co.z>1.42 and nang(v.co)[0]<1.6 and v.is_boundary:
        m_=midat(nang(v.co)[1])
        if (m_-v.co).length<.03: v.co=m_
BMT.to_mesh(tee.data); BMT.free()
for p in tee.data.polygons: p.use_smooth=True
