# Skinny jeans grown from the legs: wrinkles stacked at the ankle and behind the knee, side seams.
me=skin.data; armv={v.index for v in me.vertices if isarm(v)}
bm=bmesh.new(); bm.from_mesh(me)
CUFF=.185
legw=lambda v: v.co.z<1.0 and v.co.z>.02
bmesh.ops.delete(bm,geom=[v for v in bm.verts if not(legw(v)) or v.index in armv],context='VERTS')
# keep the island with the pelvis
biggest()
bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=2,use_grid_fill=True,smooth=.5)
ank={s:J["foot."+s][0] for s in "RL"}; kn={s:J["lowerleg01."+s][0] for s in "RL"}; hp={s:J["upperleg01."+s][0] for s in "RL"}
for s in "RL":
    a,k=ank[s],kn[s]; d=(a-k).normalized(); c=a-d*.008
    side=-1 if s=="R" else 1
    pr=lambda v:(v.co.x-.03)*side>0 and v.co.z<.4
    g=[f for f in bm.faces if all(pr(v) for v in f.verts)]; gs=set(g)
    for f in g: gs.update(f.verts); gs.update(f.edges)
    bmesh.ops.bisect_plane(bm,geom=list(gs),plane_co=c,plane_no=d)
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if pr(v) and (v.co-c).dot(d)>1e-5],context='VERTS')
biggest()
for _ in range(10): bmesh.ops.smooth_vert(bm,verts=[v for v in bm.verts if not v.is_boundary],factor=.5,use_axis_x=True,use_axis_y=True,use_axis_z=True)
bm.normal_update()
rnd=random.Random(4); W_=[]
for s in "RL":   # (leg, height along shin/thigh 0..1.9, angle, tilt, arc half-width, amp, thickness)
    for k in range(9): W_.append((s,1.62+k*.034+rnd.uniform(-.01,.01),rnd.uniform(0,6.28),rnd.uniform(-.35,.35),rnd.uniform(.9,1.9),rnd.uniform(.006,.010),.011))
    for k in range(6): W_.append((s,.84+k*.06+rnd.uniform(-.02,.02),(-1.57 if k%2 else 1.57)+rnd.uniform(-.7,.7),rnd.uniform(-.5,.5),rnd.uniform(.7,1.2),rnd.uniform(.005,.009),.014))
    for k in range(5): W_.append((s,.18+k*.12+rnd.uniform(-.02,.02),rnd.uniform(0,6.28),rnd.uniform(-.8,.8),rnd.uniform(.5,.9),rnd.uniform(.003,.006),.016))
mv={}
for v in bm.verts:
    s="R" if v.co.x<.5*(kn["R"].x+kn["L"].x) else "L"
    p=v.co
    if p.z>kn[s].z: t_=(hp[s].z-p.z)/(hp[s].z-kn[s].z); c=hp[s].lerp(kn[s],t_)
    else: t_=1+(kn[s].z-p.z)/(kn[s].z-ank[s].z); c=kn[s].lerp(ank[s],t_-1)
    th=math.atan2(p.y-c.y,p.x-c.x); d=.007+.004*max(0,t_-1)+.004*math.exp(-((t_-1.75)/.15)**2)
    for (s2,tw,a0,tilt,hw,amp,wd) in W_:
        if s2!=s: continue
        da=(th-a0+math.pi)%(2*math.pi)-math.pi
        if abs(da)<hw:
            q=(t_-(tw+tilt*da*.06))*.45/wd; d+=amp*(math.cos(da/hw*math.pi/2)**1.2)*(math.exp(-q*q)-.5*math.exp(-(q-1.6)**2))
    # inseam and outseam welt
    for a0 in ((0.0,math.pi)):
        da=(th-a0+math.pi)%(2*math.pi)-math.pi; r=math.hypot(p.x-c.x,p.y-c.y); d+=.0022*math.exp(-((da*r)/.006)**2)*(1 if t_>.12 else 0)
    mv[v]=d
for v,d in mv.items(): v.co+=v.normal*d
for _ in range(2): bmesh.ops.smooth_vert(bm,verts=[v for v in bm.verts if not v.is_boundary],factor=.35,use_axis_x=True,use_axis_y=True,use_axis_z=True)
jeans=mkobj("jeans",bm); print("jeans",len(jeans.data.polygons))
