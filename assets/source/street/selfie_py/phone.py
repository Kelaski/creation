# The phone in its rugged case with bumpers and a card sleeve.
PM=Matrix([BODY["phone"][i*4:i*4+4] for i in range(4)])
def rbox(n,cx,cy,cz,w,h,t,r,c,e=.0018,seg=6,skip=(),lo=(),hi=()):
    """rounded box; skip: the ends (0 low, 1 high) that are buried; lo/hi: (x,y,w,h) covered by parts
    lying on that end, cut out so that no face lies hidden right under another"""
    o=[]
    for (sx,sy,a0) in ((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)):
        for k in range(seg+1): a=math.radians(a0+90*k/seg); o.append((sx*(w/2-r),sy*(h/2-r),math.cos(a),math.sin(a)))
    R_=[]
    for dz,ins in ((-t/2,e),(-t/2+e*.3,e*.3),(-t/2+e,0),(t/2-e,0),(t/2-e*.3,e*.3),(t/2,e)):
        R_.append([PM@V((cx+x+(r-ins)*ca_,cy+y+(r-ins)*sa_,cz+dz)) for x,y,ca_,sa_ in o])
    b=loftbm(R_,caps=False)
    for end,z,holes in ((0,-t/2,lo),(1,t/2,hi)):
        if end in skip: continue
        pts=[V((cx+x+(r-e)*ca_,cy+y+(r-e)*sa_)) for x,y,ca_,sa_ in o]; fs=[list(range(len(pts)))]; m_=.0007
        for hx_,hy_,hw,hh in holes:
            k=len(pts); a_,b_=hw/2-m_,hh/2-m_; pts+=[V((hx_+sx*a_,hy_+sy*b_)) for sx,sy in ((1,1),(-1,1),(-1,-1),(1,-1))]; fs.append([k,k+1,k+2,k+3])
        P,_,F_,_,_,OF=geometry.delaunay_2d_cdt(pts,[],fs,0,1e-7); vs=[b.verts.new(PM@V((p.x,p.y,cz+z))) for p in P]
        for q,own in zip(F_,OF):
            if list(own)==[0]: b.faces.new([vs[i] for i in q])
        for v in vs:
            if not v.link_faces: b.verts.remove(v)
    bmesh.ops.remove_doubles(b,verts=b.verts[:],dist=1e-5); return mk(n,b,c)
pw,ph_,pt=.080,.160,.013
BUMP=[(sx*(pw/2-.007),sy*(ph_/2-.012),.0165-.006,.028-.006) for sx in (-1,1) for sy in (-1,1)]   # inside their round corners
CARDP=[(x,.0125,.006,.005) for x in (-.017,-.004,.010)]
rbox("ph_case",0,0,0,pw,ph_,pt,.011,"gunmetal",.003,lo=[(0,0,.070,.150)]+BUMP,hi=[(0,.0505,.0645,.0195),(0,-.018,.0605,.0825)]+BUMP)
for sx in (-1,1):
    for sy in (-1,1): rbox("ph_bump%d%d"%(sx,sy),sx*(pw/2-.007),sy*(ph_/2-.012),0,.0165,.028,pt+.0024,.0075,"steel_dk",.0022,5)
rbox("ph_bar",0,.0505,pt/2,.066,.021,.0026,.006,"black",.0008,skip=(0,))
for x in (-.021,-.009): rbox("ph_lens%d"%(x*1000),x,.0505,pt/2+.0012,.0085,.0085,.0018,.0042,"gunmetal",.0005,5)
rbox("ph_lensw",.003,.0505,pt/2+.0012,.009,.006,.0018,.0015,"gunmetal",.0005,3)
rbox("ph_flash",.022,.0505,pt/2+.0012,.0062,.0062,.0020,.0031,"paper",.0006,5)
rbox("ph_wallet",0,-.018,pt/2,.062,.084,.0040,.004,"black",.001,skip=(0,),hi=[(0,.0135,.052,.014)])
rbox("ph_card",0,.0135,pt/2+.0018,.054,.016,.0016,.002,"amber",.0004,skip=(0,),hi=CARDP)
for i,(x,c) in enumerate(((-.017,"purple"),(-.004,"paper"),(.010,"red"))): rbox("ph_cardp%d"%i,x,.0125,pt/2+.0028,.010,.008,.0012,.004,c,.0003,4,skip=(0,))
rbox("ph_screen",0,0,-pt/2,.072,.152,.0012,.008,"black",.0004,skip=(1,),lo=BUMP)
for y,h in ((.030,.014),(.002,.030)): rbox("ph_btn%d"%(y*1000),pw/2,y,0,.0022,h,.004,.001,"black",.0005,2)
