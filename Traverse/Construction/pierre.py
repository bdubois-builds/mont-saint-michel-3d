"""Nef et croisée du Mont-Saint-Michel. Scène autonome en mètres."""
import bpy as b, math,random
from math import sin,cos,acos,sqrt,pi,atan2
from mathutils import Vector

R=random.Random(1058)
PITCH=5.725
WEST=-35.30
MID=-6.55
CY=14.32
TRANS=19.26
STONE,LIME,CREAM,PALE,OAKX,OAKY,OAKZ,DARK,IRON,GLASS,GOLD,WAX=range(12)
MATS=[]

class Mesh:
 def __init__(self):
  self.v=[];self.f=[];self.shade=[];self.s=[]
 def face(self,idx,material):
  self.f.append(idx);self.shade.append(material)
 def beam(self,rows,mat=0,tone=None):
  a=len(self.v);n=len(rows[0])
  for row in rows:self.v.extend([tuple(t) for t in row])
  self.s.extend([R.random() if tone is None else tone]*n*len(rows))
  self.face(tuple(range(a+n-1,a-1,-1)),mat)
  for j in range(len(rows)-1):
   for k in range(n):
    u=a+k;v=a+(k+1)%n
    self.face((u,v,v+n,u+n),mat)
   a+=n
  self.face(tuple(range(a,a+n)),mat)
 def slab(self,points,z0,z1,mat=0):
  self.beam([[(*p,z) for p in points] for z in (z0,z1)],mat)
 def obj(self,c,name,mats,bev=0,normals=True):
  m=b.data.meshes.new(name);m.from_pydata(self.v,[],self.f);m.update()
  for mat in mats:m.materials.append(mat)
  m.polygons.foreach_set("material_index",self.shade)
  if self.s:
   col=m.attributes.new('Patine','FLOAT','POINT')
   col.data.foreach_set("value",self.s)
  if normals:
   import bmesh
   bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);bm.to_mesh(m);bm.free()
  o=b.data.objects.new(name,m);c.objects.link(o)
  if bev:
   mod=o.modifiers.new("Adoucir les arêtes","BEVEL");mod.width=bev;mod.segments=2
   mod.use_clamp_overlap=False
   mod.harden_normals=True
   o.modifiers.new("Plans de taille","WEIGHTED_NORMAL")
  return o

class Surface:
 def __init__(self,name,rgb):
  self.mat=b.data.materials.new(name);self.mat.diffuse_color=(*rgb,1)
  self.mat.use_nodes=True
  self.tree=self.mat.node_tree
  self.bs=self.tree.nodes.get('Principled BSDF')
  self.set(self.bs,'Base Color',(*rgb,1));self.set(self.bs,'Roughness',.66)
 def set(self,n,key,value):
  if isinstance(value,b.types.NodeSocket): self.tree.links.new(value,n.inputs[key])
  else:n.inputs[key].default_value=value
 def node(self,kind,inputs=(),**modes):
  n=self.tree.nodes.new('ShaderNode'+kind)
  for a,v in modes.items():setattr(n,a,v)
  for a,v in dict(inputs).items():self.set(n,a,v)
  return n
 def calc(self,op,a,y):return self.node('Math',{0:a,1:y},operation=op).outputs[0]
 def vop(self,op,a,y):return self.node('VectorMath',{0:a,1:y},operation=op).outputs[0]
 def noise(self,vec,scale,detail=3):
  return self.node('TexNoise',{'Vector':vec,'Scale':scale,'Detail':detail,'Roughness':.65}).outputs[0]
 def ramp(self,input,stops):
  n=self.node('ValToRGB',{0:input})
  cr=n.color_ramp;cr.elements.remove(cr.elements[1])
  for k,(pos,col) in enumerate(stops):
   e=cr.elements.new(pos) if k else cr.elements[0]
   e.position=pos;e.color=(*col,1)
  return n.outputs[0]
 def bump(self,input,size,amount=.5,prior=None):
  n=self.node('Bump',{'Height':input,'Strength':amount,'Distance':size})
  if prior:self.set(n,'Normal',prior)
  return n.outputs['Normal']
 def setup(self):
  tone=self.node('Attribute',attribute_name='Patine').outputs['Fac']
  p=self.node('TexCoord').outputs['Object']
  return tone,self.vop('ADD',p,self.calc('MULTIPLY',tone,4.5))
 def finish(self,col,rough=None,norm=None):
  self.set(self.bs,"Base Color",col)
  if rough:self.set(self.bs,"Roughness",rough)
  if norm:self.set(self.bs,"Normal",norm)
  ranks={}
  def place(n,k):
   if ranks.get(n,-1)>=k:return
   ranks[n]=k
   for i in n.inputs:
    for l in i.links:place(l.from_node,k+1)
  place(self.tree.nodes.get('Material Output'),0)
  heights={}
  for n,k in ranks.items():
   n.location=(-320*k,-heights.get(k,0));heights[k]=heights.get(k,0)+530
  return self.mat

def oak(name,direction,vintage=False):
    colors=[(.029,.013,.005),(.205,.095,.039),(.432,.241,.122)]
    if vintage:
        colors=[(.011,.008,.006),(.056,.030,.019),(.151,.085,.055)]
    w=Surface(name,colors[1])
    tone,p=w.setup()
    q=w.vop("MULTIPLY",p,direction)
    grain=w.noise(q,14)
    fiber=w.noise(q,225,2.4)
    wavy=w.calc('ADD',w.calc('MULTIPLY',tone,.31),w.calc('MULTIPLY',grain,.69))
    col=w.ramp(wavy,list(zip([.22,.47,.78],colors)))
    pores=w.calc('ADD',w.calc("MULTIPLY",fiber,.66),.64)
    base=w.vop('MULTIPLY',col,pores)
    rough=w.calc('ADD',.32,w.calc('MULTIPLY',grain,.45))
    normal=w.bump(fiber,.00092,.48,w.bump(grain,.008 if vintage else .003,.56))
    return w.finish(base,rough,normal)

def leaf(m,p,q,w,bend=0,lobes=3,phase=0):
    """Stone palmette, with curled edge, scalloped lobes and an incised midrib."""
    p=Vector(p)
    d=Vector(q)-p
    side=Vector((-d.z,0,d.x)).normalized()
    front=Vector((0,-1,0))
    rings=[]
    n=5*lobes+5
    for i in range(n+1):
        t=(i+.12)/(n+.24)
        r=sin(pi*t)
        head=p+t*d+side*(bend*sin(pi*t))
        head+=front*(w*(.64*t*t+.39*sin(1.15*pi*t+phase)))
        radius=w*(r**.50)*(.63+t*.55)
        if lobes>1:
            radius*=1-.36*(.5+.5*cos(2*pi*t*lobes))**4
        transverse=(side-d.normalized()*(bend*pi*cos(pi*t)/max(.01,d.length))).normalized()
        profile=[(-1,0),(-.88,.16),(-.63,.13),(-.22,.25),(-.09,.31),(0,.16),
                 (.09,.31),(.22,.25),(.63,.13),(.88,.16),(1,0),(.87,-.40),(0,-.58),(-.87,-.40)]
        ring=[]
        for u,v in profile:
            droop=.12*sin(t*pi*1.6 + phase)*u
            ring.append(head+transverse*(u*radius)+front*(radius*(v+droop)))
        rings.append(ring)
    m.sweep(rings)

def petal(m,x,z,r,k,a,kind,y=-.077):
    for j in range(k):
        h=a+j*2*pi/k
        d=Vector((cos(h),0,sin(h)))
        p=Vector((x,y,z))
        if kind==0:
            leaf(m,p+d*r*.10,p+d*r,r*2.45/k,0,1,h*.04)
        elif kind==1:
            leaf(m,p+d*r*.09,p+d*r,r*2.12/k,.22*r,3,h*.045)
        else:
            leaf(m,p+d*r*.10,p+d*r,r*2.3/k,.14*r*(-1)**j,3)
    m.ball((x,y-.13*r,z),r*.185,r*.26,r*.185,12)
    if r>.04:
        for j in range(k):
            h=a+j*2*pi/k
            m.ball((x+r*.18*cos(h),y-.20*r,z+r*.18*sin(h)),.084*r,.105*r,.084*r,7)

def stonework():
    s=Surface('Nef • granit de taille, veines et reprises',(.284,.247,.208))
    t,p=s.setup()
    pos=s.node('NewGeometry').outputs['Position']
    patches=s.noise(pos,.55,4)
    rand=s.node('ObjectInfo').outputs['Random']
    t=s.calc('FRACT',s.calc('ADD',t,rand),0)
    palette=s.ramp(t,[(0,(.174,.109,.086)),(.035,(.249,.159,.104)),
                        (.061,(.236,.217,.178)),(.243,(.211,.212,.186)),
                        (.54,(.267,.251,.223)),(.91,(.307,.279,.219)),(1,(.38,.334,.261))])
    halo=s.ramp(patches,[(.26,(.47,.41,.38)),(.50,(.98,.96,.93)),(.71,(1.32,1.33,1.24))])
    chips=s.noise(p,29,4)
    grit=s.noise(p,236,2.2)
    g=s.node('TexVoronoi',{'Scale':345,'Vector':p}).outputs['Color']
    stone=s.calc('ADD',s.calc('MULTIPLY',g,.41),s.calc('MULTIPLY',grit,.59))
    sprinkle=s.ramp(stone,[(.25,(.17,)*3),(.44,(.795,)*3),(.68,(1.64,)*3)])
    mid=s.ramp(chips,[(.27,(.49,)*3),(.51,(1.03,)*3),(.73,(1.45,)*3)])
    color=s.vop('MULTIPLY',s.vop('MULTIPLY',s.vop('MULTIPLY',palette,sprinkle),halo),mid)
    norm=s.bump(grit,.0011,.62,s.bump(chips,.004,.61))
    rough=s.calc('ADD',.48,s.calc('MULTIPLY',stone,.49))
    return s.finish(color,rough,norm)

def powder(name,color,rough=.77):
    s=Surface(name,color)
    pos=s.node('NewGeometry').outputs['Position']
    patches=s.noise(pos,3,4)
    sand=s.noise(pos,185,2.8)
    tint=s.ramp(patches,[(.17,tuple(c*.64 for c in color)),(.51,color),(.77,tuple(c*1.19 for c in color))])
    norm=s.bump(sand,.0011,.42,s.bump(patches,.02,.67))
    s.set(s.bs,'Roughness',rough)
    return s.finish(tint,None,norm)

def materials():
    glass=Surface("Verre soufflé • grisaille et filets de plomb",(.55,.68,.71))
    coords=glass.node('TexCoord').outputs['Object']
    axes=glass.node('SeparateXYZ',{0:coords}).outputs
    def line(sign):
        diag=glass.calc("ADD",axes[0],glass.calc("MULTIPLY",axes[2],sign))
        stripe=glass.calc("FRACT",glass.calc('MULTIPLY',diag,7.65),0)
        return glass.calc("LESS_THAN",stripe,.033)
    lines=glass.calc('MAXIMUM',line(.84),line(-.84))
    wavy=glass.noise(coords,9,1.5)
    faint=glass.calc('ADD',.11,glass.calc('MULTIPLY',wavy,.102))
    glass.set(glass.bs,"Alpha",glass.calc('MAXIMUM',lines,faint))
    glass.set(glass.bs,'Roughness',.28)
    glass.set(glass.bs,'Emission Color',(.42,.68,.92,1))
    glass.set(glass.bs,'Emission Strength',glass.calc('MULTIPLY',1.75,glass.calc('SUBTRACT',1.,lines)))
    glass.finish(glass.ramp(lines,[(0,(.55,.68,.71)),(1,(.036,.037,.042))]))
    iron=Surface("Fers et plombs",(.041,.034,.027))
    iron.set(iron.bs,'Metallic',.74)
    brass=Surface("Bronze ciré",(.46,.327,.124))
    brass.set(brass.bs,'Metallic',.72)
    brass.set(brass.bs,'Roughness',.43)
    MATS.extend([stonework(),powder('Chaux • rejointoiement',(.558,.484,.371)),
                 powder('Enduit de chaux • voûtes',(.617,.546,.466)),powder('Calcaire • sculpture',(.348,.292,.223)),
                 oak("Lames de la nef",(.095,2.,2.)),oak("Liens de la nef",(1.9,.096,1.9),True),
                 oak("Chêne • battants",(2.,2.,.108),True),Surface("Gorge ombrée",(.031,.021,.019)).mat,
                 iron.mat,glass.mat,brass.mat,Surface('Cire naturelle',(.655,.548,.362)).mat])

class Work(Mesh):
    sweep=Mesh.beam
    def box(self,a,b,c,d,e,f,mat=0):
        if b-a <1e-5 or d-c<1e-5 or f-e<1e-5:return
        self.slab([(a,c),(b,c),(b,d),(a,d)],e,f,mat)
    def lathe(self,x,y,points,mat=0,n=24,rot=0):
        cs=[(cos(rot+i*2*pi/n),sin(rot+i*2*pi/n)) for i in range(n)]
        self.beam([[(x+c*r,y+s*r,z) for c,s in cs] for z,r in points],mat)
    def ball(self,pt,sx,sy,sz,n=10,mat=0):
        x,y,z=pt
        self.beam([[(x+sx*cos(a)*cos(2*pi*j/n),y+sy*cos(a)*sin(2*pi*j/n),z+sz*sin(a)) for j in range(n)]
                   for a in (-1.522,-1,-.55,-.27,0,.27,.55,1,1.522)],mat)
    def tube(self,pts,r,steps=7,mat=0):
        pts=list(map(Vector,pts))
        sections=[]
        prv=None
        for j,p in enumerate(pts):
            d=(pts[min(len(pts)-1,j+1)]-pts[max(0,j-1)]).normalized()
            e=d.cross(Vector((0,1,0)) if abs(d.y)<.95 else Vector((1,0,0))).normalized()
            if prv is not None: e=(prv-d.dot(prv)*d).normalized()
            prv=e
            rr=r[j] if isinstance(r,list) else r
            other=d.cross(e)
            sections.append([p+rr*(cos(i*2*pi/steps)*e+sin(i*2*pi/steps)*other) for i in range(steps)])
        self.beam(sections,mat)
    def profile(self,p,y,v,mat=0,chamfer=False):
        # Extruded XZ outline, with a hand-dressed break along the visible face.
        def layer(d):return [(x,d,z) for x,z in p]
        rings=[layer(y),layer(v)]
        if chamfer:
            mx=(max(x for x,z in p)+min(x for x,z in p))*.5
            mz=(p[0][1]+max(z for x,z in p))*.5
            lip=[(x+.014*(mx-x),y-.004,z+.021*(mz-z)) for x,z in p]
            rings.insert(0,lip)
        self.beam(rings,mat)
    def finish(self,col,label,origin=(0,0,0),angle=0,split=.69):
        o=self.obj(col,label,MATS)
        o.data.shade_smooth()
        o.data.set_sharp_from_angle(angle=split)
        o.location=origin
        o.rotation_euler.z=angle
        return o

def courses(z,h,count=None):
    n=max(1,round((h-z)/.325)) if not count else count
    return [z]+[z+(h-z)*(i+.111*sin(2*i+z))/n for i in range(1,n)]+[h]

def voussoirs(m,x,y,v,z,r,h,thick,decor=False,mat=0):
    """Concentric voussoirs with real cut faces and a recessed lime bedding."""
    def piece(t0,t1,spec,mat,count):
        rows=[]
        for j in range(count+1):
            a=t0+(t1-t0)*j/count
            rows.append([(x+(r+plus)*cos(a),dy,z+(h+plus)*sin(a)) for plus,dy in spec])
        m.beam(rows,mat)
    n=max(9,int(pi*(r+h)/2/.215)|1)
    piece(0,pi,[(.006,y+.01),(.006,v-.011),(thick,v-.011),(thick,y+.01)],LIME,n*3)
    for j in range(n):
        a=pi*j/n
        b=pi*(j+1)/n
        yy=y+R.uniform(-.002,.002)
        spec=[(0,v-.0073),(0,yy+.008),(.008,yy)]
        if decor:
            spec.extend([(thick*.18,yy),(.25*thick,yy-.013),(.36*thick,yy-.028),
                         (.52*thick,yy-.035),(.68*thick,yy-.029),(.77*thick,yy-.012),
                         (.82*thick,yy)])
        spec.extend([(thick-.008,yy),(thick,yy+.008),(thick,v),(.009,v)])
        gap=min(.007/r,.027*(b-a))
        piece(a+gap,b-gap,spec,mat,4 if n>12 else 6)

def masonry(m,x0,x1,y,d,z0,z1,hole=None):
    """Bonded ashlar, with curved end blocks following the outer archivolt."""
    if x1-x0<.015 or z1-z0<.014:return
    if hole:
        x,half,s,h=hole
        for sign,edge in [(1,x1),(-1,x0)]:
            pts=[(edge,z0),(x+sign*half,z0)]
            pts.extend((x+sign*half*cos(j*pi/72),s+h*sin(j*pi/72)) for j in range(37))
            pts.extend([(x,z1),(edge,z1)])
            cleaned=[]
            for t in pts:
                if not cleaned or (Vector(t)-Vector(cleaned[-1])).length>1e-5:
                    cleaned.append(t)
            m.profile(cleaned,y+.003,d-.003,LIME)
    else:
        m.box(x0,x1,y+.003,d-.003,z0,z1,LIME)
    def uncut(a,b,lo,hi):
        while b-a>.04:
            c=a+R.uniform(.395,.86)
            if c>b-.22:c=b
            gap=R.uniform(.005,.011)
            points=[(a+gap,lo),(c-gap,lo),(c-gap,hi),(a+gap,hi)]
            m.profile(points,y+R.uniform(-.003,.002),d,0,True)
            a=c
    zs=courses(z0,z1)
    for low,high in zip(zs,zs[1:]):
        g=R.uniform(.007,.011)
        lo,hi=low+g,high-g
        if not hole or lo>s+h:
            uncut(x0,x1,lo,hi)
            continue
        def boundary(z):
            if z<=s:return half
            return half*sqrt(max(0,1-((z-s)/h)**2))
        for sign,edge in [(1,x1),(-1,x0)]:
            cut=boundary(lo)
            limit=sign*(edge-x)
            if limit-cut<.03 and limit-boundary(hi)<.03:continue
            stop=min(limit,cut+R.uniform(.31,.65))
            if stop>limit-.20:stop=limit
            curve=[lo,hi]
            if lo<s+h and hi>s:
                extra=[s+h*sin(j*pi/92) for j in range(47)]
                curve=[lo]+[q for q in extra if lo+.0001<q<hi-.0001]+[hi]
            coords=[(x+sign*min(stop-.012,boundary(t)+.004),t) for t in curve]
            xx=x+sign*(stop-.006)
            m.profile(coords+[(xx,hi),(xx,lo)],y+R.uniform(-.003,.002),d,0,True)
            a,b=sorted([edge,x+sign*stop])
            uncut(a,b,lo,hi)

def portal(m,x0,x1,y,d,z0,z1,x,r,s,h,band=.29,dec=False):
    # The revealing barrel of each opening is also built of individual stones.
    masonry(m,x0,x1,y,d,z0,z1,(x,r+band-.004,s,h+band-.004))
    voussoirs(m,x,y-.018,d+.012,s,r,h,band,dec)
    for side in (-1,1):
        a,b=sorted([x+side*r,x+side*(r+band)])
        ashlar(m,a,b,y-.013,d+.008,z0,s)

def ashlar(m,a,b,y,d,z,h):
    if h-z<.015:return
    m.box(a+.006,b-.006,y+.003,d-.006,z,h,LIME)
    zs=courses(z,h)
    for lo,hi in zip(zs,zs[1:]):
        m.profile([(a,lo+.007),(b,lo+.007),(b,hi-.007),(a,hi-.007)],
                  y+R.uniform(-.004,.002),d,0,True)

def rim(m,x0,x1,y,v,z,a=.08):
    t=x0
    while x1-t>.001:
        s=t+R.uniform(.64,.98)
        if s>x1-.3:s=x1
        spec=[(v,-1),(y+.051,-1),(y+.041,-.76),(y+.018,-.47),
              (y,-.12),(y,.84),(y+.007,1),(v,1)]
        m.beam([[(u,q,z+h*a) for q,h in spec] for u in (t+.001,s-.001)])
        t=s

def square(m,x,y,z,w,mat=STONE):
    # Orthogonal abacus with hollowed lower fillet and chamfered top.
    m.lathe(x,y,[(z+a*w,s*w*sqrt(2)) for a,s in
                 [(-.32,.85),(-.296,.88),(-.245,.88),(-.202,.915),
                  (-.167,.958),(-.14,.96),(-.104,1),(-.017,1),(0,.972)]],mat,4,pi/4)

def column(m,x,y,z,top,r,small=False,neck=False,mat=0):
    # Octagonal socle, torus and scotia. Joined drums beneath the foliate basket.
    m.lathe(x,y,[(z,1.86*r),(z+.39*r,1.86*r),(z+.44*r,1.80*r)],mat,4,pi/4)
    base=[(.427,1.22),(.48,1.28),(.547,1.29),(.602,1.285),(.678,1.24),(.705,1.19),
          (.746,1.09),(.795,1.04),(.835,1.04),(.863,1.075),(.919,1.09),(.974,1.07),(1,1)]
    m.lathe(x,y,[(z+a*r,k*r) for a,k in base],mat)
    end=top-r*(.6 if neck else 1.71)
    start=z+r
    if small:
        m.lathe(x,y,[(start,r),(end,r)],mat)
    else:
        m.lathe(x,y,[(start,r-.003),(end,r-.003)],LIME)
        zs=courses(start,end)
        for j,(a,b) in enumerate(zip(zs,zs[1:])):
            m.lathe(x,y,[(a+.009,r-.0025),(a+.013,r),(b-.013,r),(b-.009,r-.0025)],mat)
    if neck:
        m.lathe(x,y,[(top+a*r,k*r) for a,k in [(-.60,1),(-.39,1.21),(-.13,1.32),(0,1.31)]],mat)
    else:
        cap=[(-1.71,1),(-1.68,1.08),(-1.63,1.11),(-1.56,1.105),(-1.51,1.02),
             (-1.34,1.015),(-1.16,1.055),(-.97,1.10),(-.72,1.24),(-.463,1.39)]
        m.lathe(x,y,[(top+a*r,k*r) for a,k in cap],PALE)
        square(m,x,y,top,1.55*r,PALE)

def unitrose(x,lo,r,z,h):
    return [(x-r,lo),(x+r,lo)]+[(x+r*cos(a*pi/42),z+h*sin(a*pi/42)) for a in range(43)]

def pane(m,points,y,pitch=.36):
    # Convex polygon with a single optical surface and a grid of iron bars clipped to its edges.
    start=len(m.v)
    m.v.extend([(u,y,z) for u,z in points])
    m.s.extend([0.]*len(points))
    m.face(tuple(range(start,start+len(points))),GLASS)
    for axis in (0,1):
        amin=min(p[axis] for p in points)
        amax=max(p[axis] for p in points)
        count=round((amax-amin)/(pitch if axis==0 else pitch*1.27))
        for i in range(1,count):
            a=amin+(amax-amin)*i/count
            k=1-axis
            hits=[]
            for p,q in zip(points,points[1:]+points[:1]):
                if abs(q[axis]-p[axis])>1.e-7 and min(p[axis],q[axis])<=a<=max(p[axis],q[axis]):
                    hits.append(p[k]+(a-p[axis])/(q[axis]-p[axis])*(q[k]-p[k]))
            if len(hits)<2:continue
            w=.007 if i%3 else .012
            if axis==0:
                m.box(a-w,a+w,y-.023,y+.012,min(hits)-.02,max(hits)+.02,IRON)
            else:
                m.box(min(hits)-.01,max(hits)+.01,y-.019,y+.015,a-w,a+w,IRON)

def window(m,x0,x1,y,d,z0,z1,x,r,lo,sp,decor=True):
    masonry(m,x0,x1,y,d,z0,lo)
    portal(m,x0,x1,y,d,lo,z1,x,r,sp,r,.287)
    pane(m,unitrose(x,lo,r+.005,sp,r+.005),d-.10)
    rim(m,x-r-.34,x+r+.34,y-.143,d-.034,lo-.065,.09)
    if decor:
        for side in (-1,1):
            column(m,x+side*(r+.165),y-.09,lo,sp,.100,True,mat=PALE)
        voussoirs(m,x,y-.10,y+.12,sp,r+.128,r+.128,.137,True)

def door(m,x,y,z,r,h=3.4):
    for i in range(14):
        l=x-r+i*r/7
        m.box(l+.002,l+r/7-.002,y,y+.12,z+.007,z+h-.015,OAKZ)
    m.box(x-r,x+r,y+.10,y+.15,z+.016,z+h-.02,OAKZ)
    for s in (-1,1):
        for t in (.19,.79):
            H=z+h*t
            m.profile([(x+s*a*r,H+dz) for a,dz in [(1.015,-.065),(.94,-.065),(.84,-.034),
                  (.39,-.03),(.39,-.06),(.288,0),(.39,.06),(.39,.03),(.84,.034),(.94,.065),(1.015,.065)]],y-.022,y+.01,IRON)
            for u in (.42,.61,.84,.97): m.ball((x+s*u*r,y-.019,H),.015,.018,.015,8,IRON)
        X=x+s*.167
        m.box(X-.055,X+.055,y-.01,y+.04,z+1.19,z+1.385,IRON)
        m.ball((X,y-.031,z+1.291),.030,.046,.031,10,IRON)
        m.tube([(X+.061*sin(a*pi/12),y-.066,z+1.218+.078*cos(a*pi/12)) for a in range(25)],.011,7,IRON)
    m.box(x-.036,x+.036,y-.039,y+.02,z+.016,z+h-.023,OAKZ)

class Capital(Work):
    def mount(self,style):
        # Wrap three carved scrolls around the visible face of a basket.
        for i in range(4):
            begin=len(self.v)
            if style==0:
                for s in (-1,1):
                    for j in range(2):
                        pts=[]
                        for k in range(23):
                            a=k/22
                            r=.04+(.26-j*.032)*a
                            u=s*(.43+r*cos(a*2*pi))
                            v=-.87+r*sin(a*2*pi)
                            pts.append((u,-.052,v))
                        self.tube(pts,.032,7)
                    leaf(self,(s*.62,.005,-1.37),(s*.91,-.04,-.58),.133,-s*.12,3)
                petal(self,0,-.85,.205,6,.46,1,-.03)
                leaf(self,(0,0,-1.46),(0,-.037,-.929),.178,0,3)
            else:
                for s in (-1,1):
                    leaf(self,(s*.14,-.01,-1.43),(s*.596,-.062,-.60),.254,s*.112,3)
                    leaf(self,(s*.56,0,-1.38),(s*.902,-.025,-.63),.106,s*.14,3)
                    self.ball((s*.68,-.12,-.662),.119,.136,.135,10)
                leaf(self,(0,-.01,-1.41),(0,-.04,-.51),.216,0,4)
            for j in range(begin,len(self.v)):
                u,v,t=self.v[j]
                r=1.05+.387*((t+1.48)**2)-v*1.36
                angle=i*pi/2+u*.854
                self.v[j]=(cos(angle)*r,sin(angle)*r,t)
                self.s[j]=.49
        self.shade=[PALE]*len(self.f)

CAP={}
def decorate(c,x,y,z,r,style):
    if style not in CAP:
        m=Capital()
        m.mount(style)
        o=m.finish(c,"Corbeille • volutes et feuilles",split=.93)
        CAP[style]=o.data
    else:
        o=b.data.objects.new("Corbeille • volutes et feuilles",CAP[style])
        c.objects.link(o)
    o.location=(x,y,z)
    o.scale=(r,r,r)

def barrel(m,a,b,y,v,z,h,mat=CREAM):
    m.beam([[(a+(b-a)*(.5-.5*cos(t*pi/56)),u,z+off+h*sin(t*pi/56))
              for u,off in [(y,0),(v,0),(v,.13),(y,.13)]] for t in range(57)],mat)

def groin(m,x,y,r,h,z,rise):
    # Plastered four-part vault spanning the lateral aisle between two transverse arches.
    n=26
    offset=len(m.v)
    for j in range(n+1):
        for k in range(n+1):
            u,v=cos(pi*j/n),cos(pi*k/n)
            m.v.append((x+u*r,y+v*h,z+rise*sqrt(max(0,1-min(u*u,v*v)))))
            m.s.append(.65)
    for j in range(n):
        for k in range(n):
            a=offset+j*(n+1)+k
            t=[a,a+1,a+n+2,a+n+1]
            if j==k:
                m.face((t[0],t[1],t[2]),CREAM)
                m.face((t[0],t[2],t[3]),CREAM)
            elif j+k==n-1:
                m.face((t[0],t[1],t[3]),CREAM)
                m.face((t[3],t[1],t[2]),CREAM)
            else:
                m.face(tuple(t),CREAM)

def triforium(m,x,y,v,w,z=7.95):
    # Two ganged apertures under a common roll, with the distinctive fan of wedge stones.
    top=z+3.32
    rad=.922
    spring=z+1.806
    portal(m,x-w*.5,x+w*.5,y,v,z,top,x,rad,spring,rad,.248,True)
    for side in (-1,1):
        o=x+side*.436
        opening=.219
        rise=.297
        # Carved blind tympanum sitting over a small pair of arch heads.
        left,right=sorted((x+side*.916,x))
        poly=[(left,spring)]
        poly.extend([(o+opening*cos(pi-j*pi/25),spring+rise*sin(j*pi/25)) for j in range(26)])
        poly.append((right,spring))
        poly.extend([(u,spring+sqrt(max(0,(rad+.014)**2-(u-x)**2))) for u in [right+(left-right)*j/27 for j in range(28)]])
        m.profile(poly,y+.136,y+.41,STONE)
        voussoirs(m,o,y+.122,y+.445,spring,opening-.006,rise-.009,.211)
        column(m,x+side*.809,y+.281,z,spring,.146,True)
        column(m,x+side*1.052,y-.009,z,spring,.133,False)
    column(m,x,y+.279,z,spring,.159,True,mat=PALE)
    voussoirs(m,x,y+.113,y+.48,spring,rad-.160,rad-.163,.165)

def bay(c,index,sign):
    X=WEST+(index+.5)*PITCH
    origin=(X,0,0)
    W=PITCH/2
    angle=0 if sign==1 else pi
    m=Work()
    # Lower double order opens to the aisle; roll over the pair of gallery arches.
    portal(m,-W,W,4.421,5.578,0,7.956,0,2.248,4.75,2.187,.316)
    voussoirs(m,0,4.64,5.365,4.75,1.999,1.933,.261)
    for z in (7.937,11.26):
        rim(m,-W,W,4.30,4.65,z,.091)
    for off in (-1,1):
        dx=off*1.197
        triforium(m,dx,4.418,5.47,2.394)
        decorate(c,X+dx*sign,sign*(4.418+.279),7.95+1.806,.159,1)
    for i in (-1,1):
        a,t=sorted((i*W,i*2.394))
        masonry(m,a,t,4.418,5.47,7.95,11.27)
    m.box(-W,W,5.36,9.34,7.474,7.585)
    m.box(-W,W,5.38,9.46,11.024,11.218,OAKX)
    masonry(m,-W,W,9.299,9.58,7.475,11.218)
    window(m,-W,W,4.459,5.474,11.27,16.482,0,.740,11.39,14.791)
    voussoirs(m,0,4.203,4.491,13.17,2.40,2.62,.212)
    rim(m,-W,W,4.153,4.62,16.412,.119)
    m.finish(c,"Tripartition • arcade, tribune et fenêtre haute",origin,angle)
    s=Work()
    if sign<0 and index==0:
        portal(s,-W,W,9.273,10.095,0,7.52,0,1.244,3.66,.588,.338)
        door(s,0,9.717,0,1.244,3.649)
        pane(s,unitrose(0,3.646,1.252,3.66,.59),9.715,.412)
    elif sign>0 and index==3:
        # Blind side facing the cloister complex. Door below a narrow window with a deep reveal.
        portal(s,-W,W,9.269,10.11,0,3.15,0,.782,1.913,.783,.349)
        door(s,0,9.73,0,.795,2.75)
        window(s,-W,W,9.276,10.21,3.15,7.47,0,.632,3.35,5.231)
    else:
        window(s,-W,W,9.27,10.132,0,7.54,0,.871,1.72,5.313)
    groin(s,0,7.391,W,1.972,4.745,2.431)
    s.finish(c,"Bas-côté • fenêtres et voûtes d’arêtes",origin,angle)

def nave(c):
    for side in (-1,1):
        for i in range(4):
            bay(c,i,side)
            x=WEST+i*PITCH
            m=Work()
            ashlar(m,-.237,.237,4.258,4.478,0,16.452)
            column(m,0,4.235,.016,16.406,.265,neck=True)
            m.box(-.751,.751,3.987,5.833,-.03,.104)
            for sign in (-1,1):
                column(m,sign*.584,5,.087,4.75,.249)
                decorate(c,x+sign*.584,5*side,4.75,.249,i%2)
                a,t=sorted([sign*.294,sign*.63])
                rim(m,a,t,4.307,5.704,4.692,.091)
            column(m,0,5.586,.079,4.75,.246)
            decorate(c,x,5.586*side,4.75,.246,1)
            ashlar(m,-.43,.43,8.976,9.32,.001,4.767)
            column(m,0,8.981,0,4.753,.212)
            decorate(c,x,8.981*side,4.753,.212,i%2)
            m.finish(c,"Pile composée • fût montant et trois colonnes",(x,0,0),0 if side==1 else pi)
            turn=Work()
            voussoirs(turn,0,-.258,.258,4.75,1.591,2.146,.321)
            turn.finish(c,"Doubleau • bas-côté",(x,7.291*side,0),pi/2)
    wall=Work()
    portal(wall,-9.47,9.47,0,1,0,7.97,0,1.387,4.982,1.383,.401)
    rim(wall,-1.67,1.67,-.132,1.036,4.531,.315)
    door(wall,0,.183,0,1.387,4.257)
    pane(wall,unitrose(0,4.790,1.4,4.981,1.4),.724)
    window(wall,-9.47,9.47,0,.944,7.97,19.6,0,1.27,10.19,12.998,False)
    rim(wall,-4.26,4.26,-.126,.81,16.438,.088)
    wall.finish(c,"Portail de la façade occidentale",(WEST,0,0),pi/2)

def roof(c):
    m=Work()
    start=WEST-.035
    finish=-13.12
    def surface(t,r):
        return (4.354+r)*cos(t),16.384+(2.75+r)*sin(t)
    for j in range(96):
        a=j*pi/96
        b=(j+1)*pi/96
        x=start
        while x<finish:
            y=min(finish,x+R.uniform(1.46,3.29))
            section=[(a,.004),(a+.001,0),(b-.001,0),(b,.004),(b,.06),(a,.06)]
            m.beam([[(u,*surface(t,r)) for t,r in section] for u in (x,y)],OAKX)
            x=y
    for i in range(39):
        x=WEST+(i+.12)*PITCH/10
        profile=[(-.044,.021),(-.044,-.012),(-.021,-.055),(.021,-.055),(.044,-.012),(.044,.021)]
        m.beam([[(x+a,*surface(j*pi/72,r)) for a,r in profile] for j in range(73)],OAKY)
        for j in range(32):
            t=(j+.5)*pi/32
            y,z=surface(t,-.056)
            m.tube([(x,y,z),(x,y-.020*cos(t),z-.020*sin(t))],.018,6,IRON)
    for j in range(1,4):
        x=WEST+j*PITCH
        m.box(x-.112,x+.112,-4.515,4.515,16.31,16.541,OAKY)
        m.lathe(x,0,[(16.527,.109),(16.677,.123),(16.74,.119),(16.776,.083),
                    (18.846,.083),(18.894,.11),(19.154,.114)],OAKZ,8,pi/8)
        for s in (-1,1):
            m.box(x+s*.116-.007,x+s*.116+.007,-.046,.046,16.304,16.603,IRON)
        m.box(x-.115,x+.115,-.046,.046,16.299,16.31,IRON)
    m.box(start,finish,-.08,.08,18.991,19.151,OAKX)
    m.finish(c,"Nef • lames cintrées, entraits et poinçons")

def bell_vault(col):
    # Wings of the Romanesque vault rise from the four shoulders towards the bell hole.
    m=Work()
    center=-6.625
    corners=[Vector((4.945,4.043)),Vector((-4.945,4.043)),Vector((-4.945,-4.043)),Vector((4.945,-4.043))]
    for i,p in enumerate(corners):
        q=corners[(i+1)%4]
        def curve(u,f):
            pt=p.lerp(q,u)
            h=13.57+(19.71-13.57)*sqrt(max(0,1-(2*u-1)**2))
            pos=pt.lerp(pt.normalized()*.93,f)
            z=h+(20.619-h)*sqrt(max(0,1-(1-f)**2))
            return (*pos,z)
        n=40
        base=len(m.v)
        for j in range(n+1):
            for k in range(n+1):
                m.v.append(curve((1-cos(j*pi/n))*.5,1-cos(k*pi/2/n)))
                m.s.append(.38)
                if j*k:
                    a=base+j*(n+1)+k
                    m.face([a-1,a,a-n-1,a-n-2],CREAM)
        # The diagonal moulding has a broad fillet and a central roll.
        t=Vector((-p.y,p.x)).normalized()
        pts=[curve(0,1-cos(k*pi/78)) for k in range(40)]
        for j in range(39):
            sections=[]
            for k in (j,j+1):
                u,v,z=pts[k]
                der=Vector(pts[min(k+1,39)])-Vector(pts[max(k-1,0)])
                lat=Vector((*t,0))
                normal=der.normalized().cross(lat)
                coords=Vector((u,v,z))
                profile=[(-.171,-1.5),(-.171,.05),(-.141,.097),(-.07,.097),(-.063,.133),
                         (-.035,.157),(0,.166),(.035,.157),(.064,.133),(.07,.097),
                         (.141,.097),(.171,.05),(.171,-1.5)]
                sections.append([coords+a*lat+normal*depth for a,depth in profile])
            m.beam(sections)
    m.lathe(0,0,[(20.341,1.012),(20.382,1.078),(20.391,1.116),(20.431,1.121),
                 (20.476,1.154),(20.823,1.142)],PALE,80)
    m.lathe(0,0,[(20.334,.810),(20.350,.810)],DARK,80)
    # Double roll at the covered oculus.
    for r in (.851,.953):
        m.tube([(r*cos(t*pi/32),r*sin(t*pi/32),20.339) for t in range(65)],.039,12)
    m.finish(col,'Croisée • quatre ogives et œil de cloches',(center,0,0))

def crossing(col):
    # Four massive piers whose necks carry the western and eastern transverse arches.
    for idx,x in enumerate([-12.4,-.85]):
        m=Work()
        spring=13.47
        y,d=-.86,.86
        portal(m,-5.944,5.944,y,d,0,19.32,0,3.992,spring,4.04,.573)
        voussoirs(m,0,-.43,.43,spring,3.649,3.73,.358)
        for side in (-1,1):
            lo,hi=sorted((side*5.951,side*9.43))
            sp=5.351 if idx else 4.73
            rise=2.251 if idx else 2.132
            portal(m,lo,hi,y,d,0,21.62,side*7.454,1.187,sp,rise,.294)
            for j in (6.171,8.777):
                column(m,j*side,y-.026,.00,sp,.177)
            z=0 if idx==0 else .498
            for lo,h,r,depth in [(z-.015,z+.255,1.277,1.053),(z+.253,z+.454,1.215,1.008)]:
                a,b=sorted([side*(4.889-r),side*(4.889+r)])
                m.box(a,b,-depth,depth,lo,h)
            for v in (-1,1):
                a=.587*v
                column(m,4.016*side,a,z+.40,spring,.185)
                decorate(col,x-a,4.016*side,spring,.185,idx)
                if v==(-1 if idx==1 else 1):
                    column(m,4.256*side,a*1.487,z+.4,spring,.235)
                    decorate(col,x-a*1.487,4.256*side,spring,.235,idx)
            column(m,4.003*side,0,z+.4,spring,.335)
            decorate(col,x,4.003*side,spring,.335,idx)
        # On the Gothic side, a narrow gallery opening under the high vault.
        if idx:
            masonry(m,-5.950,5.950,y,d,19.32,20.56)
            portal(m,-5.95,5.95,y,d,20.56,26.0,0,.518,22.10,.518,.32)
            for s in (-1,1):column(m,.70*s,-.866,20.572,22.10,.107,True)
            m.box(-.77,.77,.16,.36,20.27,22.85,OAKZ)
            rim(m,-.75,.75,-1.016,.18,20.572)
        else:
            masonry(m,-5.95,5.95,y,d,19.316,22.3)
        m.finish(col,["Arc triomphal • croisée et accès au transept","Arc oriental • accès au chœur gothique"][idx],(x,0,0),pi/2)
    for s in (-1,1):
        m=Work()
        # Buttress against the tower piers; dressed return between transverse arches.
        portal(m,-4.928,4.928,4.027,5.997,.52,21.52,0,4.354,13.474,4.361,.432)
        voussoirs(m,0,4.593,5.344,13.473,4.106,4.102,.283)
        for a in (-1,1):
            for y,r in [(4.291,.186),(5.,.279),(5.703,.184)]:
                column(m,4.367*a,y,.53,13.474,r)
                decorate(col,-6.625+a*4.367,y*s,13.474,r,int(a>0))
        barrel(m,-4.932,4.932,5.98,9.61,13.46,4.51)
        m.finish(col,"Croisée • supports des bras du transept",(-6.625,0,0),0 if s>0 else pi)
    bell_vault(col)

def circlepanel(m,x0,x1,lo,hi,x,z,r,y,v,fill=True,mat=0):
    if mat==STONE:
        portal(m,x0,x1,y,v,z,hi,x,r,z,r,.204)
        start=len(m.v)
        portal(m,x0,x1,y,v,z,2*z-lo,x,r,z,r,.204)
        for j in range(start,len(m.v)):
            a,t,h=m.v[j]
            m.v[j]=(a,t,2*z-h)
        if fill:
            pane(m,[(x+r*cos(a*pi/32),z+r*sin(a*pi/32)) for a in range(64)],v-.11)
        return
    # Pierced panel divided into radial sectors. Extra angles preserve the outer four corners.
    arcs=[2*pi*i/64 for i in range(64)]
    arcs+= [atan2(b-z,a-x)%(2*pi) for a in (x0,x1) for b in (lo,hi)]
    arcs=sorted(set(arcs))+[2*pi]
    rings=[]
    for h in arcs:
        co,si=cos(h),sin(h)
        to_x=999 if abs(co)<.0001 else ((x1 if co>0 else x0)-x)/co
        to_z=999 if abs(si)<.0001 else ((hi if si>0 else lo)-z)/si
        rad=min(to_x,to_z)
        profile=[(r,v),(r,y+.02),(r+.027,y),(r+.061,y-.021),(r+.081,y),
                 (rad,y),(rad,v)]
        rings.append([(x+a*co,dy,z+a*si) for a,dy in profile])
    m.beam(rings,mat)
    if fill:
        pane(m,[(x+r*cos(a*pi/32),z+r*sin(a*pi/32)) for a in range(64)],v-.11)

def lancets(m):
    y=TRANS
    mid=7.145
    for s in (-1,1):
        a,b=sorted((s*4.87,0))
        x=s*2.187
        portal(m,a,b,y-.05,y+.33,.48,mid,x,1.815,4.437,1.792,.323,True)
        masonry(m,a,b,y+.172,y+.55,.48,mid)
        for d in (-1,1):
            column(m,x+d*1.926,y-.103,.53,4.44,.117)
    portal(m,-4.837,4.837,y,y+.755,mid,18.03,0,3.687,12.633,3.69,.330)
    for s in (-1,1):
        for i in range(3):
            column(m,s*(3.782+.18*i),y-.064-i*.009,mid+.115,12.634,.085)
    for i in range(3):
        voussoirs(m,0,y-.125-i*.01,y+.32,12.632,3.704+.178*i,3.704+.178*i,.162,True)
    rim(m,-4.33,4.33,y-.214,y+.65,mid-.021,.174)
    dy=y+.21
    edge=13.39
    for j in range(4):
        x=(j-1.5)*1.687
        r,s,h=.706,12.235,1.048
        radius=(r*r+h*h)*.5/r
        p=[(x-r,7.258),(x+r,7.258)]
        for d,seq in ((1,range(27)),(-1,range(25,-1,-1))):
            tmax=acos(1-r/radius)
            pts=[]
            for a in range(27):
                t=tmax*a/26
                pts.append((x+d*(r-radius+radius*cos(t)),s+radius*sin(t)))
            p.extend(pts[a] for a in seq)
            outer=x+d*.8435
            if (j==0 and d<0) or (j==3 and d>0): outer=3.755*d
            arch=[(x+d*r,mid)]+pts+[(x,edge),(outer,edge),(outer,mid)]
            m.profile(arch,dy,y+.67,PALE)
            m.tube([(a,dy-.012,b) for a,b in [(x+d*r,mid)]+pts],.024,8,PALE)
        pane(m,p,dy+.278,.488)
    for s in (-1,1):
        a,b=sorted((s*1.166,s*3.749))
        circlepanel(m,a,b,edge,16.416,1.936*s,14.24,.659,dy,y+.67,mat=PALE)
    circlepanel(m,-1.166,1.166,edge,16.426,0,14.961,1.01,dy,y+.67,mat=PALE)

def arms(col):
    for sign in (-1,1):
        m=Work()
        angle=0 if sign==1 else pi
        portal(m,-5.02,5.02,9.215,9.87,.52,14.734,0,4.268,10.343,3.984,.386)
        for p in (-1,1):column(m,4.29*p,9.549,.514,10.342,.273)
        for k in (-1,0,1):
            circlepanel(m,k*1.716-.858,k*1.716+.858,14.734,18.94,k*1.716,
                         16.92 if not k else 15.84,.394,9.217,9.867,False)
        for a,t in [(-5.02,-2.574),(2.574,5.02)]:masonry(m,a,t,9.218,9.875,14.733,18.965)
        barrel(m,-4.736,4.736,9.77,19.323,12.188,4.62)
        if sign==1:lancets(m)
        else:
            for s in (-1,1):
                a,t=sorted((s*4.873,0))
                arm_window(m,a,t,19.26,2.13*s,12.116)
            circlepanel(m,-1.514,1.514,12.11,15.10,0,13.522,1.189,19.25,20.1)
            for a,t in ((-4.88,-1.514),(1.514,4.88)):
                masonry(m,a,t,19.26,20.1,12.11,15.10)
            masonry(m,-4.87,4.87,19.26,20.11,15.10,17.46)
        m.finish(col,("Bras nord • quatre lancettes et trois oculi" if sign==1 else
                      "Bras sud • baies en plein cintre et oculus"),(MID,0,0),angle)
        w=Work()
        if sign==-1:
            arm_window(w,-4.94,4.94,0,-2.61,13.738)
            # Narrow putlog holes are visible above the organ on the west side.
            for z in (7.242,11.343):
                w.box(-.033,.196,-.014,0,z,z+.435,DARK)
            w.finish(col,"Bras sud • baie occidentale",(-11.26,-CY,0),pi/2)
        else:
            arm_gallery(col,w)
        arm_east(col,sign)

def arm_window(m,a,t,y,x,top):
    z=10.02
    lo=7.368
    window(m,a,t,y,y+.84,.49,top,x,.798,lo,z)
    rim(m,x-2,x+2,y-.47,y+.188,lo-.119,.121)
    voussoirs(m,x,y-.24,y+.086,z,1.32,1.32,.248,True)
    voussoirs(m,x,y-.314,y+.154,z,1.697,1.697,.206)
    for side in (-1,1):
        for r,dy in ((1.44,-.154),(1.81,-.226)):
            column(m,x+side*r,y+dy,lo,z,.136,True)

def arm_gallery(col,w):
    for i in (-1,1):
        a,t=sorted([i*4.94,0])
        center=i*2.47
        if i==-1:
            portal(w,a,t,0,.877,.53,7.936,center,.821,3.281,.835,.286)
            door(w,center,.307,.53,.827,3.607)
        else:
            masonry(w,a,t,0,.876,.489,7.958)
        for j in (-1,1): triforium(w,center+j*1.235,0,.631,2.47)
    masonry(w,-4.94,4.94,0,.774,11.27,13.732)
    masonry(w,-4.95,4.95,1.779,2.07,7.324,11.38)
    for top in (7.87,11.24):
        w.box(-4.94,4.94,.32,2.1,top-.21,top)
        rim(w,-4.94,4.94,-.127,.312,top)
    for u in (-4.98,4.93):w.box(u,u+.055,.32,2.12,7.324,11.37)
    w.finish(col,"Arcatures du transept • ouest",(-11.26,CY,0),pi/2)

def arm_east(col,sign):
    east=Work()
    if sign<0:
        portal(east,-4.942,4.942,0,.763,.463,13.751,0,2.109,5.312,2.12,.386,True)
        for s in (-1,1):
            column(east,2.16*s,-.059,.524,5.313,.224)
            decorate(col,-1.901,-14.32+s*2.16,5.313,.224,1)
        chapel(east)
    else:
        masonry(east,-4.942,4.942,0,.61,.50,13.751)
        voussoirs(east,0,-.125,.131,5.44,1.967,1.967,.303,True)
        for s in (-1,1):column(east,2.12*s,-.081,.53,5.448,.165)
    east.finish(col,"Absidioles • parement oriental",(-1.84,sign*CY,0),-pi/2)

def chapel(m):
    portal(m,-.94,.94,2.488,2.86,2.235,5.389,0,.561,4.485,.563,.253)
    masonry(m,-.951,.951,2.49,2.912,.469,2.236)
    pane(m,unitrose(0,2.237,.564,4.485,.563),2.726,.267)
    for s in (-1,1): column(m,s*.714,2.46,2.244,4.487,.118,True)
    def stone(a,t,lo,hi,r,mat):
        m.beam([[(cos(u)*off,.611+sin(u)*off,z) for off,z in [(r,lo),(r,hi),(2.5,hi),(2.5,lo)]]
                for u in [a+(t-a)*j/16 for j in range(17)]],mat)
    zs=courses(.48,5.4)
    for a,t in [(0,1.177),(pi-1.177,pi)]:
        stone(a,t,.49,5.42,2.154,LIME)
        for lo,hi in zip(zs,zs[1:]):
            k=a
            while k<t:
                h=k+R.uniform(.145,.26)
                if h>t-.135:h=t
                stone(k+.0035,h-.0035,lo+.008,hi-.008,2.146+R.uniform(-.002,.003),0)
                k=h
    m.beam([[ (2.17*cos(j*pi/72)*cos(k*pi/70.001),.61+2.175*sin(j*pi/72)*cos(k*pi/70.001),
                5.295+2.168*sin(k*pi/70.001)) for k in range(36)]
            +[(.006*cos(j*pi/72),.61+.006*sin(j*pi/72),7.484),
               (2.235*cos(j*pi/72),.61+2.235*sin(j*pi/72),7.484),
               (2.235*cos(j*pi/72),.61+2.235*sin(j*pi/72),5.295)] for j in range(73)],CREAM)
    for side in (-1,1):
        x=side*.821
        m.box(x-.143,x+.143,1.411,2.007,.53,1.436,PALE)
        m.box(x-.172,x+.172,1.385,2.028,.522,.635,PALE)
        x=side*1.391
        m.lathe(x,1.377,[(.53,.083),(.56,.083),(.661,.013),(1.79,.013),(1.812,.083),(1.83,.083)],IRON,14)
        m.lathe(x,1.377,[(1.827,.037),(2.03,.037)],WAX)
        m.lathe(x,1.377,[(2.025,.003),(2.043,.003)],DARK)
    m.box(-1.21,1.21,1.285,2.075,1.419,1.561,PALE)
    # Small limestone figure at the back of the apse.
    statue(m,0,2.225,1.935)

def grille(c):
    m=Work()
    for a,t in [((-28.382,-9.228),(-28.382,-7.71)),
                ((-28.382,-7.71),(-25.237,-7.71)),((-25.237,-7.71),(-25.237,-9.261))]:
        line=Vector(t)-Vector(a)
        n=round(line.length/.1355)
        for j in range(n):
            x,y=Vector(a)+line*j/n
            if j==0:
                m.box(x-.048,x+.048,y-.048,y+.048,0,1.102,OAKZ)
                m.ball((x,y,1.108),.052,.052,.057,12,OAKZ)
            else:
                m.box(x-.024,x+.024,y-.024,y+.024,.134,.896,OAKZ)
        t0,t1=sorted([t[1],a[1]])
        for lo,hi in ((.045,.159),(.401,.446),(.867,.958)):
            m.box(a[0]-.036,t[0]+.036,t0-.036,t1+.036,lo,hi,OAKY)
    m.finish(c,'Garde-corps du bas-côté sud')

def statue(m,x,y,z):
    m.lathe(x,y,[(.52,.23),(.63,.213),(.718,.155),(z-.134,.155),(z-.07,.215),(z,.207)],PALE,8,pi/8)
    rings=[]
    for h,r,w,amp,t,xx in [(0,.138,.101,.016,.02,0),(.021,.151,.112,.018,0,0),
                            (.155,.137,.108,.012,.068,.013),(.298,.127,.095,.012,.143,.026),
                            (.439,.12,.092,.013,.27,.011),(.55,.108,.078,.010,.46,0),
                            (.686,.133,.076,.007,.74,0),(.727,.137,.075,.006,.82,0),
                            (.758,.092,.067,.005,.85,0),(.783,.047,.051,.007,.92,0)]:
        sec=[]
        for j in range(98):
            a=j*2*pi/98
            f=a+t*.53*cos(a)
            folds=amp*(.72*cos(13*f)+.34*cos(17*f+2*a)+.161*sin(a*3+t))
            sec.append((x+xx+(r+folds)*cos(a),y+(w+folds)*sin(a),z+h))
        rings.append(sec)
    m.beam(rings,CREAM)
    m.lathe(x,y,[(z+.71,.036),(z+.825,.032)],CREAM)
    m.ball((x,y+.016,z+.85),.080,.073,.101,24,CREAM)
    m.ball((x,y-.011,z+.843),.060,.065,.084,32,CREAM)
    m.ball((x,y-.076,z+.839),.0093,.014,.017,12,CREAM)
    m.ball((x,y-.071,z+.812),.013,.0036,.0025,10,PALE)
    m.lathe(x,y,[(z+.903,.071),(z+.918,.072),(z+.94,.082)],CREAM,20)
    for side in (-1,1):
        m.tube([(x+side*u,y-.071,z+.85+t) for u,t in [(.015,.002),(.02,0),(.026,-.001),(.031,.001)]],.0018,7,PALE)
        def tube(profile,radii):
            m.tube([(x+u*side,y+v,z+t) for u,v,t in profile],radii,14,CREAM)
        tube([(.034,.007,.918),(.062,.003,.875),(.063,.002,.84),(.061,.005,.762),
              (.108,.012,.715),(.123,.04,.648)],[.029,.028,.022,.029,.037,.012])
        tube([(.079,.007,.707),(.114,-.009,.668),(.131,-.029,.574),(.127,-.060,.550),
              (.081,-.093,.579),(.031,-.116,.635)],[.041,.056,.052,.049,.056,.037])
        tube([(.035,-.115,.632),(.019,-.113,.662),(.010,-.114,.711),(.008,-.127,.728)],[.019,.018,.012,.004])
    for j in range(8):
        a=pi*j/4
        m.lathe(x+.076*cos(a),y+.076*sin(a),[(z+.931,.012),(z+.958,.008),(z+.962,.01),(z+.968,.003)],CREAM,8)

def group(name,parent):
    col=b.data.collections.new(name)
    parent.children.link(col)
    return col

def build():
    MATS.clear()
    CAP.clear()
    R.seed(1058)
    materials()
    col=group('Nef et transept • abbatiale',b.context.scene.collection)
    aisle=group('Nef • nef centrale et collatéraux',col)
    nave(aisle)
    grille(aisle)
    roof(group('Berceau en bois • entraits et lambris',col))
    crossing(group('Tour centrale • croisée du transept',col))
    arms(group('Bras nord et sud • verrière, oculi et chapelle',col))
    return col
