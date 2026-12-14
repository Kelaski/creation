# The ball cap: six-panel crown with button and eyelets, curved brim with its bright underside, the crest.
hv=[v.co for v in skin.data.vertices if v.co.z>1.72 and v.co.z<2.1 and abs(v.co.x-.01)<.14]
ztop=max(v.z for v in hv); eyez=(J["eye.R"][0].z+J["eye.L"][0].z)/2; hx=(J["eye.R"][0].x+J["eye.L"][0].x)/2
sk=[v for v in hv if v.z>eyez+.045]; print("head top",ztop,"eye z",eyez,"skull x",min(v.x for v in sk),max(v.x for v in sk),"y",min(v.y for v in sk),max(v.y for v in sk))
CT=math.radians(CAP["tilt"]); X=V((1,0,0)); U=V((0,math.sin(CT),math.cos(CT))); Y=V((0,math.cos(CT),-math.sin(CT)))
C0=V((.5*(min(v.x for v in sk)+max(v.x for v in sk)),.5*(min(v.y for v in sk)+max(v.y for v in sk)),eyez+CAP["rim"]))
ca=.5*(max(v.x for v in sk)-min(v.x for v in sk))+CAP["gx"]; cb=.5*(max(v.y for v in sk)-min(v.y for v in sk))+CAP["gy"]; cH=(ztop-C0.z)+CAP["gz"]
def crown(th,h):
    s_=math.sin(th); fr=max(0,-s_); p=2.5+1.6*fr; q=1.9+.3*fr
    r=max(0,1-max(0,h)**p)**(1/q); seam=0
    for k in range(6):
        d=(th-(math.pi/2+k*math.pi/3)+math.pi)%(2*math.pi)-math.pi
        if not(k==3): seam-=.0016*math.exp(-(d*r*ca/.004)**2)
    taper=1-.05*h
    return C0+X*((ca*r*taper+seam)*math.cos(th))+Y*((cb*r*taper+seam)*s_)+U*(cH*h+max(0,cb*r*taper*s_+.06)*.24*max(0,h)**1.5)
N=72; hs=[-.11,-.05,0,.06,.14,.24,.35,.46,.57,.67,.76,.84,.90,.945,.975,.992]
rings=[[crown(2*math.pi*i/N,h) for i in range(N)] for h in hs]
inner=[[C0+(p-C0)*.955+U*.001 for p in rings[k]] for k in (0,3,6)]
bm=loftbm(inner[::-1]+rings,caps=False); bm.verts.ensure_lookup_table(); bm.faces.new(bm.verts[:N]); top=bm.verts.new(crown(0,1.0)); bm.verts.ensure_lookup_table()
last=[v for v in bm.verts][-1-N:-1]
for i in range(N): bm.faces.new((last[i],last[(i+1)%N],top))
cap=mk("cap",bm,"black")
# skull inside the crown: gone, it can never show
bm=bmesh.new(); bm.from_mesh(skin.data); dl=[]
for v in bm.verts:
    q=v.co-C0; h=q.dot(U)/cH
    if v.co.z>1.7 and h>.10 and math.hypot(q.dot(X)/ca,q.dot(Y)/cb)<1.2: dl.append(v)
bmesh.ops.delete(bm,geom=dl,context='VERTS')
ft=[f for f in bm.faces if all(v.co.z<.22 for v in f.verts)]; es={e for f in ft for e in f.edges}
bmesh.ops.subdivide_edges(bm,edges=list(es),cuts=1,use_grid_fill=True,smooth=1.0)
bm.to_mesh(skin.data); bm.free()
for p in skin.data.polygons: p.use_smooth=True
out=0
for v in hv:
    q=v-C0; h=q.dot(U)/cH
    if 0<h<1:
        th=math.atan2(q.dot(Y)/cb,q.dot(X)/ca); c=crown(th,h)-C0; r=math.hypot(c.dot(X),c.dot(Y)); 
        if math.hypot(q.dot(X),q.dot(Y))>r-.003: out+=1
print("skull verts outside crown",out)
def ball(n,c,r,mat,ax=None,sq=1,seg=12):
    bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=seg,v_segments=max(4,seg//2+1),radius=r)
    M=(ax or V((0,0,1))).to_track_quat('Z','Y').to_matrix().to_4x4()
    for v in bm.verts: v.co.z*=sq
    bm.transform(Matrix.Translation(c)@M); return mk(n,bm,mat)
ball("cap_button",crown(0,1)+U*.001,.009,"black",U,.55)
for k in range(6):
    if k in(2,3): pass
    th=math.pi/2+math.pi/6+k*math.pi/3; p=crown(th,.62); n_=(crown(th+.05,.62)-crown(th-.05,.62)).cross(crown(th,.67)-crown(th,.57)).normalized()
    bm=bmesh.new(); R_=[]
    M=Matrix.Translation(p)@n_.to_track_quat('Z','Y').to_matrix().to_4x4()
    for i in range(14):
        a=2*math.pi*i/14; R_.append([M@V(((.0042+.0016*math.cos(b))*math.cos(a),(.0042+.0016*math.cos(b))*math.sin(a),.0014*math.sin(b)+.0004)) for b in (0,1.57,3.14,4.71)])
    bm=loftbm(R_,closed=True); mk("cap_eyelet%d"%k,bm,"black")
# brim: curved, black on top, yellow under
NU,NV=40,8; B=CAP
def brim(u,v,t):
    th=-math.pi/2+u*B["bw"]; p0=C0+X*(ca*.985*math.cos(th))+Y*(cb*.985*math.sin(th))
    L=B["bl"]*max(0,1-abs(u)**2.6)**.55
    sx=(1+.06*v)
    p=V((C0.x,0,0))+X*((p0.x-C0.x)*sx)+V((0,p0.y,p0.z))
    p=p-Y*(L*v)-U*(B["droop"]*(u*u)*(.35+.65*v)+B["pitch"]*L*v*1.0)-U*.005
    return p+U*t
def brimlayer(n,t0,t1,c,k_,e0=0,e1=1.0):   # k_: the side that shows (the two layers lie on each other)
    bm=bmesh.new(); g={}
    for i in range(NU+1):
        u=-1+2*i/NU
        for j in range(NV+1):
            for k,t in ((0,t0),(1,t1)): g[i,j,k]=bm.verts.new(brim(u*.999,e0+(e1-e0)*j/NV,t))
    for i in range(NU):
        for j in range(NV):
            bm.faces.new((g[i,j,k_],g[i+1,j,k_],g[i+1,j+1,k_],g[i,j+1,k_]))
        bm.faces.new((g[i,NV,0],g[i+1,NV,0],g[i+1,NV,1],g[i,NV,1])); bm.faces.new((g[i,0,0],g[i+1,0,0],g[i+1,0,1],g[i,0,1]))
    for i in (0,NU):
        for j in range(NV): bm.faces.new((g[i,j,0],g[i,j+1,0],g[i,j+1,1],g[i,j,1]))
    bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=2e-4); bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    up=sum((f.normal*f.calc_area() for f in bm.faces),V((0,0,0))).dot(U)   # an open sheet: the recalculation can leave it inside out
    if (up>0)!=(k_==1): bmesh.ops.reverse_faces(bm,faces=bm.faces[:])
    return mk(n,bm,c,fixn=False)
brimlayer("cap_brim",.0005,.0040,"black",1); brimlayer("cap_under",-.0030,.0006,"amber",0,e1=.985)
CT_=bvh(cap)
pl=cam_place(CT_,HP)
def circ(cx,cy,rx,ry,n=36,a0=0,a1=2*math.pi): return [V((cx+rx*math.cos(a0+(a1-a0)*i/n),cy+ry*math.sin(a0+(a1-a0)*i/n))) for i in range(n)]
# a sewn patch on the front: green, yellow, green bars in a cream edge (our own design, no badge)
def bar(x0,x1,y0,y1,r,n=6):
    """rounded bar in head-crop px, bowed up in the middle like the cap's front"""
    o=[]
    for cx,cy,a0 in ((x1-r,y1-r,0),(x0+r,y1-r,90),(x0+r,y0+r,180),(x1-r,y0+r,270)):
        for k in range(n+1): a=math.radians(a0+90*k/n); o.append((cx+r*math.cos(a),cy+r*math.sin(a)))
    out=[]
    for p,q in zip(o,o[1:]+o[:1]):
        m=max(1,int(abs(q[0]-p[0])/12)); out+=[(p[0]+(q[0]-p[0])*k/m,p[1]+(q[1]-p[1])*k/m) for k in range(m)]
    c=(x0+x1)/2; return [V((x,y+16*((x-c)/((x1-x0)/2))**2)) for x,y in out]
decal("crest_edge",[bar(394,566,114,208,16)],pl,"wall_mustard",.0010,10)
decal("crest_green",[bar(402,558,122,200,10)],pl,"green_dk",.0020,10)
decal("crest_bar",[bar(402,558,149,173,2)],pl,"yellow",.0029,10)
