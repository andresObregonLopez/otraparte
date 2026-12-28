#! python 3
# r: numpy
# r: shapely
"""
Casa Museo Otraparte, Envigado, Colombia: the house of the writer Fernando González, as a 3D model written in Python.
Author: Andrés Obregón L., 2026, with the help of AI tools. MIT license.

One file, two uses:
1) Python only, without Rhino:  python Otraparte_casa_museo.py  ->  writes Otraparte_casa_museo.3dm
   Needs Python 3.10 or later, and: rhino3dm, shapely, numpy. Steps for Mac and Windows in the README.
2) Grasshopper, Rhino 8: paste everything in a Python 3 Script component. The house comes out in "a", one branch per layer.
   The first run needs internet: Rhino installs numpy and shapely by itself.
   Optional: an input named "bake" (Boolean Toggle) puts the house in the Rhino file, on its layers;
   an output named "names" lists the layers, in the order of the branches. Rhino file in metres.

The house is declared heritage. This model is an abstraction for study, not a measured record.
The corridor columns and low walls are plastered and white, as in the old photographs of the house.
The brick seen today on some of them was exposed in a later intervention.

Units: metres. House corner at 0,0,0. z = 0 is the inside floor; the garden is 0.17 m below.
Every piece is a closed solid, one Rhino layer per kind of element. Each roof slope is one slab: tiles are not modelled one by one.

Sources: 1:50 survey drawings of the house (Delinear) for plan and heights; 2012 drawings for the elevations;
topographic survey for the position and outline of the fountain; photographs for the rest.
Pieces with "approx" in their name have heights or shapes read from photographs, not measured.
"""
import math,numpy as np
try:
    import Rhino,Rhino.Geometry as r3     # inside Rhino / Grasshopper
    from System.Collections.Generic import List
    RH=True
except ImportError:
    import rhino3dm as r3                 # outside Rhino
    RH=False
from shapely.geometry import Polygon,LineString,box as sbox,Point
from shapely.ops import unary_union
G0=-.17                                   # garden level, below the inside floor
LAY=[('01_walls',(240,236,226)),('02_columns_brick',(190,105,70)),('03_beams_wood',(95,55,38)),('04_windows',(110,66,44)),('05_glass',(150,190,205)),
('06_doors',(88,52,36)),('07_wood_grilles',(120,70,46)),('08_iron_grilles',(45,45,48)),('09_floors',(196,176,152)),('10_stair',(140,92,62)),('11_roof',(186,104,74)),
('12_rafters_wood',(104,62,42)),('13_ridge_tiles',(168,90,62)),('14_gutters',(120,62,48)),('15_patio_well',(150,146,138)),('16_fountain',(70,74,80)),('17_fountain_tiles',(196,146,62))]
GEO={n[:2]:[] for n,_ in LAY}             # by layer: (name, solid)
SOL=[];FOOT=[]                            # solids and wall footprints
P3=r3.Point3d
def xf(o,u,v):                            # from the XY plane to the plane with origin o and axes u,v
    u=np.array(u,float);v=np.array(v,float);n=np.cross(u,v)
    M=np.eye(4);M[:3,0]=u;M[:3,1]=v;M[:3,2]=n;M[:3,3]=o
    if RH:
        T=r3.Transform.PlaneToPlane(r3.Plane.WorldXY,r3.Plane(P3(*map(float,o)),r3.Vector3d(*map(float,u)),r3.Vector3d(*map(float,v))));return T,M
    T=r3.Transform(1.0)
    for i in range(3):
        for j in range(4):setattr(T,f'M{i}{j}',float(M[i,j]))
    return T,M
def plc(q):                               # polyline through points
    q=[P3(*map(float,p)) for p in q]
    if RH:
        l=List[r3.Point3d]()
        for p in q:l.Add(p)
        q=l
    return r3.PolylineCurve(q)
def arcpts(h,n=24):
    _,a,b,s,sp,cr=h;w=(b-a)/2;k=cr-sp;R=(w*w+k*k)/(2*k);cx=(a+b)/2;cy=cr-R;t=math.asin(min(1,w/R)) if k<=w else math.pi-math.asin(w/R)
    return[(a,s),(b,s)]+[(cx+R*math.sin(t-2*t*i/n),cy+R*math.cos(t-2*t*i/n)) for i in range(n+1)]
def crv(q):
    if q[0]=='arch':
        _,a,b,s,sp,cr=q;c=r3.PolyCurve();A=lambda x,y:P3(x,y,0)
        for p,k in(((a,sp),(a,s)),((a,s),(b,s)),((b,s),(b,sp))):
            if math.dist(p,k)>1e-6:c.Append(r3.LineCurve(A(*p),A(*k)))
        c.Append(r3.ArcCurve(r3.Arc(A(b,sp),A((a+b)/2,cr),A(a,sp))));return c
    if q[0]=='circle':return r3.ArcCurve(r3.Circle(P3(q[1],q[2],0),q[3]))
    q=[tuple(p[:2]) for p in q];q=q+[q[0]] if math.dist(q[0],q[-1])>1e-9 else q
    return plc([(x,y,0) for x,y in q])
def pts(q):
    if q[0]=='arch':return arcpts(q)
    if q[0]=='circle':return[(q[1]+q[3]*math.cos(i*math.pi/16),q[2]+q[3]*math.sin(i*math.pi/16)) for i in range(32)]
    return[tuple(p[:2]) for p in q]
bad=[]
def solid(ly,name,out,holes,h,fr):
    T,M=xf(*fr);e=r3.Extrusion.Create(crv(out),r3.Plane.WorldXY,float(h),True)
    for q in holes:
        if not e.AddInnerProfile(crv(q)):bad.append((name,'hole'))
    z=e.GetBoundingBox(True).Min.Z
    if z<-1e-6:e.Translate(r3.Vector3d(0,0,float(h)))
    e.Transform(T)
    if RH:                                # in Grasshopper each solid is a Brep; if it is not valid, the extrusion is kept
        k=e.ToBrep(True)
        if k is not None and not k.IsValid:k.SetTolerancesBoxesAndFlags(False,True,True,True,True,True,True,True)
        e=k if k is not None and k.IsValid and k.IsSolid else e
    if not(e.IsValid and e.IsSolid):bad.append((name,e.IsValid,e.IsSolid))
    GEO[ly].append((name,e));SOL.append((ly,name,Polygon(pts(out),[pts(q) for q in holes]),h,M))
def fromshape(ly,name,g,h,fr):
    for p in getattr(g,'geoms',[g]):
        if p.geom_type=='Polygon' and p.area>1e-5:
            p=p.simplify(.0005);solid(ly,name,list(p.exterior.coords),[list(r.coords) for r in p.interiors],h,fr)
FL=lambda z:((0,0,z),(1,0,0),(0,1,0))
def slab(ly,name,g,z0,z1):fromshape(ly,name,g,z1-z0,FL(z0))
def bx(ly,name,x0,x1,y0,y1,z0,z1):slab(ly,name,sbox(x0,y0,x1,y1),z0,z1)
rect=lambda a,b,s,t:[(a,s),(b,s),(b,t),(a,t)]
# ---- roofs: planes z=a+bx+cy (underside of the boards) ----
R0=4.88;W=lambda x,y:R0-.325*(-5.1-x);S_=lambda x,y:R0-.40*(5.1-y);E_=lambda x,y:R0-.40*(x+5.1);N_=lambda x,y:R0-.40*(y-1.45)
zb=W(-6.39,0);bN=lambda x,y:zb-.38*(y-12.7);bS=lambda x,y:zb-.38*(12.7-y);bE=lambda x,y:zb-.38*(x+1.7)
zw=W(-8,0);wS=lambda x,y:zw-.325*(12.7-y);wN=lambda x,y:zw-.42*(y-12.7);wW=lambda x,y:zw-.42*(-16.2-x)
zt=6.05;tS=lambda x,y:zt-.28*(4.27-y);tN=lambda x,y:zt-.28*(y-5.18);tE=lambda x,y:zt-.28*(x+9.3);tW=lambda x,y:zt-.28*(-9.3-x)
zA,ze=3.38,2.39;dS=lambda x,y:zA-(zA-ze)/1.87*(8.87-y);dN=lambda x,y:zA-(zA-ze)/2.01*(y-8.87)
RM=lambda x,y:min(W(x,y),S_(x,y),E_(x,y))
RN=lambda x,y:max(min(W(x,y),bN(x,y),bS(x,y),bE(x,y)),min(wS(x,y),wN(x,y),wW(x,y)) if x<-7.9 else 0)
RT=lambda x,y:min(tS(x,y),tN(x,y),tE(x,y),tW(x,y))
flat=lambda z:(lambda x,y:z)
# ---- walls: from p0 to p1, thickness to the right of that direction ----
def wall(name,p0,p1,t,top,op=(),z0=G0,ly='01'):
    p0=np.array(p0,float);p1=np.array(p1,float);L=float(np.linalg.norm(p1-p0));d=(p1-p0)/L;r=np.array([d[1],-d[0]])
    us=sorted({0,L,*[L*i/600 for i in range(601)]});q=[]
    for u in us:
        a=p0+d*u;b=a+r*t;q.append((u,min(top(*a),top(*b))))
    q=list(LineString(q).simplify(.012).coords)
    out=[(0,z0),(L,z0)]+q[::-1];fr=((*p0,0),(*d,0),(0,0,1))
    solid(ly,name,out,[o if o[0]=='arch' else rect(*o) for o in op],t,fr)
    if z0<0:FOOT.append(Polygon([p0,p1,p1+r*t,p0+r*t]))
wx=lambda n,x0,x1,y0,y1,top,op=(),**k:wall(n,(x0,y1),(x1,y1),y1-y0,top,[(o[0],o[1]-x0,o[2]-x0,*o[3:]) if o[0]=='arch' else (o[0]-x0,o[1]-x0,*o[2:]) for o in op],**k)
wy=lambda n,y0,y1,x0,x1,top,op=(),**k:wall(n,(x0,y0),(x0,y1),x1-x0,top,[(o[0],o[1]-y0,o[2]-y0,*o[3:]) if o[0]=='arch' else (o[0]-y0,o[1]-y0,*o[2:]) for o in op],**k)
# patio
AS=(1.20,2.30,2.53)
pt=lambda x,y:2.83 if y<6.5 else max(2.43,2.83-.21*(y-6.5)) if y<9.4 else min(3.12,2.43+.46*(y-9.4))
wx('patio wall, front',-18,-11.1,0,.2,flat(2.83),[('arch',a,b,*AS) for a,b in((-17.8,-15.9),(-15.5,-13.5),(-13.1,-11.14))])
wy('west wall',.2,14.48,-18,-17.8,pt,[('arch',.24,2.2,*AS),('arch',2.6,4.6,*AS),(5.55,6.48,0,2.05),(8.48,8.73,1.85,2.10),(8.83,9.08,1.85,2.10),(11.88,12.68,.90,1.95)])
wy('arch wall, corridor to patio',.4,2.48,-11.1,-10.9,flat(2.50),[('arch',.45,2.25,0,1.70,2.35)])
# rear facade
wx('rear wall',-17.8,.1,14.28,14.48,RN,[(-14.4,-12.4,1.53,2.28),(-11.5,-10.8,0,1.92),(-11.5,-10.8,2.02,2.62),(-10,-9.3,1.47,2.23),(-8.6,-7.9,2.10,2.85),(-5.9,-4.7,1.10,2.25)])
wy('east wall, bedroom',11.08,14.28,-.1,.1,RN,[(12.08,13.28,1.10,2.25)])
sal=lambda x,y:RT(x,y) if x<-7.5 else RM(x,y)
# salon, tower
wx('south wall',-10.9,-2.5,2.48,2.68,lambda x,y:RT(x,y) if x<=-7.501 else RM(x,y),[(-9.8,-8.6,1.05,2.30),(-9.8,-8.8,2.80,4.65),('arch',-6.8,-6.3,1.25,1.60,1.85),(-5.6,-4.65,0,2.30),(-3.9,-2.7,1.05,2.30)])
wy('east wall, salon',2.68,10.88,-2.7,-2.5,RM,[(2.72,3.88,1.05,2.30),(4.58,6.18,0,2.30),(6.98,8.98,0,2.30),(9.48,10.58,0,2.30)])
wy('tower west wall',2.48,6.78,-11.1,-10.9,RT,[(4.83,5.78,0,2.30),(5.98,6.58,0,2.10),(4.33,5.03,4.45,5.15)])
wx('tower north wall',-11.1,-7.5,6.78,6.98,RT)
wy('salon west wall, tower part',2.68,6.78,-7.7,-7.5,RT,[(3.73,4.73,0,2.30),('arch',5.98,6.74,0,1.90,2.28),(3.28,3.98,4.66,5.26)])     # start of the stair, with an arch (photo of the salon)
wy('salon west wall, north part',6.98,9.78,-7.7,-7.5,RM)
wx('stair wall, south',-10.9,-7.7,5.78,5.98,flat(2.63),[(-10.86,-10.3,0,2.10)])
wx('closet and shower, north',-12,-11.1,6.78,6.98,RM);wy('closet and shower, west',4.38,6.78,-12,-11.8,RM,[(6.03,6.63,1.75,2.15)])
wx('closet, south',-11.8,-11.1,4.38,4.58,RM);wx('closet divider',-11.8,-11.1,5.78,5.98,RM)
wx('patio pier',-11.1,-10.7,2.28,2.48,flat(2.50))
# northwest bedroom
wy('bedroom west wall',6.98,9.68,-11.08,-10.88,RM,[(7.63,8.83,1.05,2.30)]);wx('bedroom north wall',-11.08,-7.7,9.68,9.78,RM,[(-9.68,-8.85,0,2.10)])
# wall between salon and bedrooms; its window is aligned with the rear one
wx('wall between salon and bedrooms',-7.7,.1,10.88,11.08,lambda x,y:RM(x,min(y,11.0)) if x<-2.5 else RN(x,y),[(-5.94,-4.76,1.05,1.70),(-3.85,-2.9,0,2.10)])
wx('corridor wall',-17.8,-7.7,10.88,10.98,RN,[(-16,-15,0,2.10),(-14.6,-12.1,0,2.30),(-11.8,-11,0,2.10),(-10,-9.3,0,2.10)])
for n,x,op in(('kitchen west',-15,()),('kitchen east',-11.9,()),('store east',-10.45,()),('bath east',-8.9,((12.28,12.98,0,2.10),)),('dressing east',-7.7,((12.28,12.98,0,2.10),)),):wy(n+' wall',11.08 if x==-7.7 else 10.98,14.28,x,x+.1,RN,op)
wx('store shelf wall',-11.1,-10.45,12.48,12.58,flat(2.30));wx('bath half wall',-10.35,-9.65,12.98,13.08,flat(2.0));wx('dressing closet wall',-8.8,-7.7,11.43,11.53,RN)
wy('closets divider',12.08,14.28,-3.4,-3.3,RN);wx('closets front',-4.1,-2.6,11.98,12.08,RN);wy('closet jamb 1',12.08,12.33,-4.1,-4,RN);wy('closet jamb 2',12.08,12.33,-2.7,-2.6,RN)
# patio services, slabs at +2.43 and +2.53
wy('service bath east wall',6.93,10.88,-16.6,-16.5,lambda x,y:2.33 if y<9.35 else RN(x,y),[(9.63,10.28,0,2.05)]);wx('service bath south wall',-17.8,-16.6,6.93,7.03,flat(2.33))
wx('store south wall',-16.5,-15.5,8.28,8.38,flat(2.43));wy('store east wall',8.28,9.78,-15.5,-15.4,flat(2.43));wx('store jamb',-16.5,-16.1,9.23,9.33,flat(2.43))
bx('09','service bath slab',-18,-16.55,6.88,9.35,2.33,2.43);bx('09','store slab',-16.55,-15.35,8.23,9.78,2.43,2.53)
# dining bay with cut corners: sill, piers and lintel
wx('dining south wall',-2.5,0,6.38,6.78,flat(2.50),[('arch',-2.25,-.42,.60,1.45,2.25)])
outer=[(-.05,6.78),(-.05,7.2),(.9,8.15),(.9,10.28),(.05,11.13)];inner=[(0.0,10.9),(.7,10.2),(.7,8.232),(-.25,7.282),(-.25,6.78)]
ring=Polygon(outer+inner).difference(unary_union([g.buffer(1e-4,join_style=2) for g in FOOT]))
ring=max(getattr(ring,'geoms',[ring]),key=lambda g:g.area)
def cut(a,b,u0,u1):
    a=np.array(a);b=np.array(b);d=(b-a)/np.linalg.norm(b-a);n=np.array([-d[1],d[0]]);p=a+d*u0;q=a+d*u1;return Polygon([p-n*.3,q-n*.3,q+n*.3,p+n*.3])
CU=[((-.05,7.2),(.9,8.15),.354,.849),((.9,8.15),(.9,10.28),.10,2.06),((.9,10.28),(.05,11.13),.318,.806)]
slab('01','dining bay, sill',ring,G0,.75);slab('01','dining bay, piers',ring.difference(unary_union([cut(*c) for c in CU])),.75,2.10);slab('01','dining bay, lintel',ring,2.10,2.50);FOOT.append(ring)
# ---- windows, doors and grilles ----
def fr_(p0,p1,off=0):                     # vertical plane on the line p0-p1, moved "off" to the right
    p0=np.array(p0,float);p1=np.array(p1,float);L=float(np.linalg.norm(p1-p0));d=(p1-p0)/L;r=np.array([d[1],-d[0]]);o=p0+r*off;return((*o,0),(*d,0),(0,0,1)),L
def grid(a,b,s,t,nx,rows,f,m):            # frame with openings: nx columns, rows in proportion
    H=[];w=(b-a-2*f-(nx-1)*m)/nx;h=t-s-2*f-(len(rows)-1)*m;z=s+f
    for r in rows:
        k=h*r/sum(rows)
        for i in range(nx):x=a+f+i*(w+m);H.append(rect(x,x+w,z,z+k))
        z+=k+m
    return rect(a,b,s,t),H
def win(name,p0,p1,s,t,nx=4,ny=3,off=.07,ly='04'):
    fr,L=fr_(p0,p1,off);o,H=grid(0,L,s,t,nx,[1]*ny,.06,.035);solid('04',name,o,H,.05,fr)
    fr,L=fr_(p0,p1,off+.02);solid('05',name+', glass',rect(.05,L-.05,s+.05,t-.05),[],.008,fr)
def door(name,p0,p1,t,leaves=1,off=.06,nx=2,ny=5):
    fr,L=fr_(p0,p1,off-.02);solid('06',name+', frame',[(0,0),(.06,0),(.06,t-.06),(L-.06,t-.06),(L-.06,0),(L,0),(L,t),(0,t)],[],.10,fr);w=(L-.12)/leaves
    for i in range(leaves):
        fr,_=fr_(p0,p1,off);a=.06+i*w+.004;b=.06+(i+1)*w-.004;o,H=grid(a,b,.01,t-.065,nx,[1]*ny,.09,.07);solid('06',name+', leaf',o,H,.045,fr)
        fr,_=fr_(p0,p1,off+.014);solid('06',name+', panel',rect(a+.08,b-.08,.09,t-.145),[],.016,fr)
def reja(name,p0,p1,s,t,dep=.2,sides=(1,1),hood=False,base=True):   # wooden grille and thickened sill; to the right of that direction
    fr,L=fr_(p0,p1,dep-.05);n=round(L/.13);o,H=grid(0,L,s,t,n,(.75,1.2,.9),.055,.03);solid('07',name+', front',o,H,.05,fr);d=np.array(fr[1][:2]);r=np.array([d[1],-d[0]])
    for k,(e,u) in enumerate(zip((np.array(p0,float),np.array(p1,float)),(0,1))):
        if sides[k]:
            a=e+(d*.05 if u==0 else 0);f2,l2=fr_(a,a+r*(dep-.05));o,H=grid(0,l2,s,t,1,(.75,1.2,.9),.05,.03);solid('07',name+', side',o,H,.05,f2)
    pg=Polygon([np.array(p0),np.array(p1),np.array(p1)+r*dep,np.array(p0)+r*dep]);slab('07',name+', top board',pg,t,t+.03)
    if base:slab('01',name+', thick sill',pg,G0,s)
    if hood:                              # small tile roof over the window, seen in a photograph
        fr,L=fr_(np.array(p0)-d*.08,np.array(p1)+d*.08);o=np.array([*np.array(p0)-d*.08,t+.28]);v=np.array([*r,-.45]);v/=np.linalg.norm(v)
        solid('11',name+', tile hood',rect(0,.36,0,L),[],.05,(o,v,(*d,0)) if np.cross(v,(*d,0))[2]>0 else (o+np.array([*d,0])*L,v,(*-d,0)))
win('window, corridor west',(-9.8,2.68),(-8.6,2.68),1.05,2.30,2,2);reja('grille, corridor west',(-9.95,2.48),(-8.45,2.48),1.05,2.33)
win('window, corridor corner south',(-3.9,2.68),(-2.7,2.68),1.05,2.30,2,2);win('window, corridor corner east',(-2.7,2.72),(-2.7,3.88),1.05,2.30,2,2)
Lp=Polygon([(-4.05,2.28),(-2.3,2.28),(-2.3,4.03),(-2.5,4.03),(-2.5,2.48),(-4.05,2.48)]);slab('01','corner grille, thick sill',Lp,G0,1.05);slab('07','corner grille, top board',Lp,2.33,2.36)
reja('corner grille south',(-4.05,2.48),(-2.35,2.48),1.05,2.33,sides=(1,0),base=False);reja('corner grille east',(-2.5,2.28),(-2.5,4.03),1.05,2.33,sides=(0,1),base=False)
win('window, bedroom to patio',(-10.88,8.83),(-10.88,7.63),1.05,2.30,2,2);reja('grille, bedroom to patio',(-11.08,8.93),(-11.08,7.53),1.05,2.33)
win('window, rear bedroom',(-4.7,14.28),(-5.9,14.28),1.10,2.25,2,2);reja('grille, rear bedroom',(-4.6,14.48),(-6.0,14.48),1.10,2.28,hood=True)
win('window, east bedroom',(-.1,12.08),(-.1,13.28),1.10,2.25,2,2);reja('grille, east bedroom',(.1,11.98),(.1,13.38),1.10,2.28,hood=True)
win('window, salon to bedroom',(-5.94,11.08),(-4.76,11.08),1.05,1.70,2,1)
win('window, kitchen',(-12.4,14.28),(-14.4,14.28),1.53,2.28,4,1);win('window, over rear door',(-10.8,14.28),(-11.5,14.28),2.02,2.62,2,1);win('window, bath',(-9.3,14.28),(-10,14.28),1.47,2.23,2,2);win('window, dressing',(-7.9,14.28),(-8.6,14.28),2.10,2.85,2,2)
win('window, west bedroom',(-17.8,12.68),(-17.8,11.88),.90,1.95,2,2);win('window, shower',(-11.8,6.63),(-11.8,6.03),1.75,2.15,1,1)
win('window, tower west',(-10.9,5.03),(-10.9,4.33),4.45,5.15,2,2);win('window, tower east',(-7.7,3.28),(-7.7,3.98),4.66,5.26,2,2)
for k,(a,b,u0,u1) in enumerate(CU):
    a=np.array(a);b=np.array(b);d=(b-a)/np.linalg.norm(b-a);l=np.array([-d[1],d[0]])*.2;win(f'window, dining bay {k+1}',a+l+d*u0,a+l+d*u1,.75,2.10,1 if k!=1 else 4,4)
def arched(ly,name,p0,p1,sp,off,t,b,step,rows):  # arched grille or window: frame, vertical bars and crossbars
    fr,L=fr_(p0,p1,off);A=Polygon(arcpts(('arch',0,L,*sp),40));g=[A.difference(A.buffer(-b*1.6))];n=max(2,round(L/step))
    g+=[sbox(L*i/n-b/2,0,L*i/n+b/2,4) for i in range(1,n)]+[sbox(0,z-b/2,L,z+b/2) for z in rows];fromshape(ly,name,unary_union(g).intersection(A),t,fr)
AR=(1.20,2.30,2.53)
for a,b in((-17.8,-15.9),(-15.5,-13.5),(-13.1,-11.14)):arched('08','iron grille, patio front',(a,.2),(b,.2),AR,.09,.02,.02,.165,(1.4,2.1))
for a,b in((.24,2.2),(2.6,4.6)):arched('08','iron grille, patio west',(-17.8,b),(-17.8,a),AR,.09,.02,.02,.165,(1.4,2.1))
arched('08','iron gate, corridor to patio',(-10.9,2.25),(-10.9,.45),(0,1.70,2.35),.09,.02,.02,.15,(.15,1.0,1.9))
arched('04','arched window, dining',(-2.25,6.78),(-.42,6.78),(.60,1.45,2.25),.17,.05,.045,.30,(.93,1.26,1.59,1.92))
fr,L=fr_((-2.25,6.78),(-.42,6.78),.19);solid('05','arched window, dining, glass',('arch',.03,L-.03,.63,1.45,2.22),[],.008,fr)
arched('08','niche grille, corridor',(-6.8,2.68),(-6.3,2.68),(1.25,1.60,1.85),.16,.015,.015,.10,(1.4,1.55))
def iron(name,a,b,s,t):
    a=np.array(a,float);b=np.array(b,float);d=(b-a)/np.linalg.norm(b-a);fr,L=fr_(a-d*.06,b+d*.06,.06);o,H=grid(0,L,s,t,max(3,round(L/.125)),(1,1,1),.02,.02);solid('08',name,o,H,.02,fr)
    fi,_=fr_(a-d*.06,b+d*.06,-.02)        # four anchors to the wall
    for x in(0,L-.02):
        for z in(s,t-.02):solid('08',name+', anchor',rect(x,x+.02,z,z+.02),[],.08,fi)
for k,(a,b,u0,u1) in enumerate(CU):
    a=np.array(a);b=np.array(b);d=(b-a)/np.linalg.norm(b-a);iron(f'iron grille, dining bay {k+1}',a+d*u0,a+d*u1,.68,2.17)
for n,b,a,s,t in(('kitchen',-14.4,-12.4,1.53,2.28),('over rear door',-11.5,-10.8,2.02,2.62),('bath',-10,-9.3,1.47,2.23),('dressing',-8.6,-7.9,2.10,2.85)):iron('iron grille, '+n,(a,14.48),(b,14.48),s,t)
iron('iron grille, west bedroom',(-18,12.68),(-18,11.88),.90,1.95);iron('iron grille, shower',(-12,6.63),(-12,6.03),1.75,2.15);iron('iron grille, tower west',(-11.1,5.03),(-11.1,4.33),4.45,5.15);iron('iron grille, tower east',(-7.5,3.28),(-7.5,3.98),4.66,5.26)
door('main door',(-5.6,2.68),(-4.65,2.68),2.30,1,nx=3,ny=7);door('double door, salon to corridor',(-2.7,4.58),(-2.7,6.18),2.30,2,nx=2,ny=4)
door('rear door',(-10.8,14.28),(-11.5,14.28),1.92)
fr,L=fr_((-17.8,6.48),(-17.8,5.55),.09);o,H=grid(0,L,0,2.05,7,(1,1.8),.03,.02);solid('08','iron gate, patio',o,H,.025,fr)
for n,a,b in(('west bedroom door',(-16,10.98),(-15,10.98)),('store door',(-11.8,10.98),(-11,10.98)),('bath door',(-10,10.98),(-9.3,10.98)),('north bedroom door',(-9.68,9.78),(-8.85,9.78))):door(n,a,b,2.10,off=.02)
door('bedroom door, south',(-7.7,3.73),(-7.7,4.73),2.30);door('bedroom door, east',(-3.85,11.08),(-2.9,11.08),2.10);door('service bath door',(-16.6,9.63),(-16.6,10.28),2.05,off=.02);door('bath door, tower',(-10.86,5.98),(-10.3,5.98),2.10,ny=4)
fr,L=fr_((-9.8,2.68),(-8.8,2.68),.06);o,H=grid(.06,L-.06,2.81,4.585,2,[1]*4,.09,.07);solid('06','balcony door, leaf',o,H,.045,fr);solid('06','balcony door, panel',rect(.14,L-.14,2.89,4.5),[],.016,fr_((-9.8,2.68),(-8.8,2.68),.074)[0]);solid('06','balcony door, frame',[(0,2.80),(.06,2.80),(.06,4.59),(L-.06,4.59),(L-.06,2.80),(L,2.80),(L,4.65),(0,4.65)],[],.10,fr_((-9.8,2.68),(-8.8,2.68),.04)[0])
# ---- corridor: columns, brackets, beams, low walls ----
C=[(-11.1,0,2.33),(-7.9,0,2.33),(-4.2,0,2.50),(-.4,0,2.50),(-.4,4.0,2.50)]
for x,y,z in C:bx('01','corridor column, plastered',x,x+.4,y,y+.4,G0,z);FOOT.append(sbox(x,y,x+.4,y+.4))
bx('03','bracket',-4.5,-3.5,.1,.3,2.50,2.60);bx('03','bracket',-1.0,-.3,.1,.3,2.50,2.60);bx('03','bracket',-.3,-.1,3.7,4.7,2.50,2.60);bx('03','bracket',-.3,-.1,.1,.9,2.50,2.60)
bx('03','corridor beam, south',-7.5,-.1,.1,.3,2.60,2.77);bx('03','corridor beam, east',-.3,-.1,.3,6.6,2.60,2.77)
for x0,x1,y0,y1 in((-10.7,-7.9,0,.4),(-7.5,-5.8,0,.4),(-3.8,-.4,0,.4),(-.4,0,.4,4.0)):
    bx('01','corridor low wall, plastered',x0,x1,y0,y1,G0,.51);bx('02','low wall, cap',x0,x1,y0-.02 if y0==0 else y0,y1+.02 if y0==0 else y1,.51,.55);FOOT.append(sbox(x0,y0,x1,y1))
# ---- balcony and mezzanine ----
bx('03','balcony beam',-11.1,-7.5,.1,.3,2.33,2.50)
for i in range(7):bx('03','balcony joist',-10.95+i*.545,-10.85+i*.545,-.1,2.48,2.50,2.63)
bx('09','balcony slab',-11.1,-7.5,0,2.48,2.63,2.80)
slab('09','mezzanine slab',sbox(-10.9,2.68,-7.7,5.98),2.63,2.80)
for x in(-11.1,-7.9):bx('01','balcony pier',x,x+.4,0,.2,2.80,3.63);bx('03','balcony post',x if x<-10 else -7.7,x+.2 if x<-10 else -7.5,0,.2,3.63,tS(0,0)-.13-.17)
bx('01','balcony parapet, front',-10.7,-7.9,0,.2,2.80,3.05);bx('01','balcony parapet, west',-11.1,-10.9,.2,2.48,2.80,3.60);bx('01','balcony parapet, east',-7.7,-7.5,.2,2.48,2.80,3.60)
bx('03','tower eave beam',-11.1,-7.5,.02,.18,tS(0,0)-.30,tS(0,0)-.13)
o,H=grid(0,2.8,3.05,3.60,24,(1,),.05,.05);solid('07','balcony balustrade',o,H,.05,fr_((-10.7,.125),(-7.9,.125))[0])
o,H=grid(0,2.4,2.80,3.70,18,(1,),.05,.04);solid('07','stair railing',o,H,.05,fr_((-10.1,5.92),(-7.7,5.92))[0])
# stair: 10 straight treads and 3 winders; 14 risers of 0.20 = 2.80
st=[(0,0)]
for i in range(10):st+=[(.26*i,.2*(i+1)),(.26*(i+1),.2*(i+1))]
st+=[(2.6,1.72),(.36,0)];solid('10','stair, straight flight',[(-x,z) for x,z in st],[],.80,((-7.5,6.78,0),(1,0,0),(0,0,1)))
A=(-10.1,5.98)
for i,q in enumerate(([A,(-10.1,6.78),(-10.5,6.78)],[A,(-10.5,6.78),(-10.9,6.78),(-10.9,6.33)],[A,(-10.9,6.33),(-10.9,5.98)])):slab('10',f'stair, winder {i+1}',Polygon(q),2.2+.2*i-.28,2.2+.2*i)
bx('01','bath wall under stair',-9.2,-9.1,5.98,6.78,0,1.05)
# ---- floors ----
walls=unary_union(FOOT).buffer(1e-4,join_style=2)
house=unary_union([sbox(-18,10.88,.1,14.48),sbox(-11.1,2.48,-2.5,11.08),sbox(-12,4.38,-11,6.98),sbox(-11.1,0,0,2.68),sbox(-2.7,2,0,6.78),Polygon(outer+[(-2.6,11.13),(-2.6,6.78)]),sbox(-18,6.93,-16.5,11),sbox(-16.6,8.28,-15.4,11),sbox(-15.5,9.6,-11,11)])
for p in house.difference(walls).geoms:
    if p.area>.05:slab('09','floor',p,G0,0)
patio=sbox(-17.8,.2,-11.1,9.6).difference(house).difference(walls)
# ---- roofs: boards and tiles as one slab per slope (no single tiles) ----
ROOF=[];TH=.11
def roof(name,q,z,raf=True):
    q=[tuple(p) for p in q];P=np.array([(*p,z(*p)) for p in q]);o=P[0];gx=z(o[0]+1,o[1])-z(*o[:2]);gy=z(o[0],o[1]+1)-z(*o[:2])
    n=np.array([-gx,-gy,1.]);n/=np.linalg.norm(n);dn=np.array([-gx,-gy,-(gx*gx+gy*gy)]);dn/=np.linalg.norm(dn);u=np.cross(dn,n)
    fr=(tuple(o),tuple(u),tuple(np.cross(n,u)));v=np.cross(n,u);loc=[((p-o)@u,(p-o)@v) for p in P];assert max(abs((p-o)@n) for p in P)<1e-6,name
    solid('11',name,loc,[],TH,fr);ROOF.append((name,Polygon(loc),o,u,v,n))
    if raf:                               # rafters 2"x5" every 0.55 m, in the direction of the slope
        pg=Polygon(loc).buffer(-.06,join_style=2);a,b0,b,b1=pg.bounds;k=math.ceil((a+.1)/.55)
        while k*.55<b-.05:
            c=pg.intersection(LineString([(k*.55,b0-1),(k*.55,b1+1)]))
            for s in getattr(c,'geoms',[c]):
                if s.length>.45:
                    (_,ya),(_,yb)=s.coords[0],s.coords[-1];ya,yb=sorted((ya,yb));oo=o+u*(k*.55-.025)
                    # profile in the plane (v,-n), thickness toward u
                    M=np.cross(v,-n);oo=oo if M@u>0 else oo+u*.05
                    solid('12','rafter '+name,rect(ya,yb,0,.127),[],.05,(tuple(oo),tuple(v),tuple(-n)))
            k+=1
roof('main roof, east',[(-5.1,5.1),(.3,-.3),(.3,6.85),(-2.2,4.35),(-2.2,11.08),(-5.1,11.08)],E_)
roof('main roof, south',[(-5.1,5.1),(-7.5,5.1-.325*2.4/.4),(-7.5,-.3),(.3,-.3)],S_)
roof('corridor roof, north side',[(-2.2,4.35),(.3,6.85),(-2.2,6.85)],lambda x,y:R0-.40*(y-6.55+5.1))
XN=-6.39-.38*2.08/.325;XW=-8-.42*2.08/.325
roof('main roof, west',[(-5.1,5.1),(-5.1,11.08),(-6.39-.38*1.62/.325,11.08),(-6.39,12.7),(XN,14.78),(XW,14.78),(-8,12.7),(-11.4,9.3),(-11.4,7.28),(-12.3,7.28),(-12.3,4.08),(-11.1,4.08),(-11.1,6.98),(-7.5,6.98),(-7.5,5.1-.325*2.4/.4)],W)
roof('bedrooms roof, rear',[(-6.39,12.7),(-1.7,12.7),(.38,14.78),(XN,14.78)],bN)
roof('bedrooms roof, front',[(-1.7,12.7),(-6.39,12.7),(-6.39-.38*1.62/.325,11.08),(-2.2,11.08),(-2.2,10.62),(.38,10.62)],bS)
roof('bedrooms roof, east',[(-1.7,12.7),(.38,10.62),(.38,14.78)],bE)
xe=-16.2-2.08;ye=12.7-.42*2.08/.325
roof('west wing roof, rear',[(-8,12.7),(XW,14.78),(xe,14.78),(-16.2,12.7)],wN)
roof('west wing roof, patio',[(-8,12.7),(-16.2,12.7),(xe,ye),(xe,9.3),(-11.4,9.3)],wS)
roof('west wing roof, west',[(-16.2,12.7),(xe,14.78),(xe,ye)],wW)
pl=lambda a,b,c:(lambda n:(lambda x,y:a[2]-(n[0]*(x-a[0])+n[1]*(y-a[1]))/n[2]))(np.cross(np.subtract(b,a),np.subtract(c,a)))
A3=(-.9,8.87,zA);FN=[(.3,7.0,ze),(1.2,7.95,ze),(1.2,10.45,ze),(.5,11.15,ze),(.1,10.88,ze)]
roof('dining roof, south',[(-2.2,8.87),(-2.2,7.0),(.3,7.0),(-.9,8.87)],dS)
for i in range(3):roof(f'dining roof, fan {i+1}',[A3[:2],FN[i][:2],FN[i+1][:2]],pl(A3,FN[i],FN[i+1]))
roof('dining roof, north',[(-2.2,8.87),(-.9,8.87),(.1,10.88),(-2.2,10.88)],dN);roof('dining roof, fan 4',[A3[:2],FN[3][:2],FN[4][:2]],pl(A3,FN[3],FN[4]),False)
yh=4.27-2.1
roof('tower roof, south and balcony',[(-9.3,4.27),(-11.4,yh),(-11.4,-.5),(-7.2,-.5),(-7.2,yh)],tS);roof('tower roof, north',[(-9.3,5.18),(-7.2,7.28),(-11.4,7.28)],tN)
roof('tower roof, east',[(-9.3,4.27),(-7.2,yh),(-7.2,7.28),(-9.3,5.18)],tE);roof('tower roof, west',[(-9.3,4.27),(-9.3,5.18),(-11.4,7.28),(-11.4,yh)],tW)
# ridges and hips: round tiles
def rod(ly,name,a,b,r):
    a=np.array(a,float);b=np.array(b,float);d=b-a;L=np.linalg.norm(d);d/=L;u=np.cross(d,(0,0,1.) if abs(d[2])<.9 else (1.,0,0));u/=np.linalg.norm(u);solid(ly,name,('circle',0,0,r),[],float(L),(tuple(a),tuple(u),tuple(np.cross(d,u))))
def rid(z,*q):
    for a,b in zip(q,q[1:]):rod('13','ridge tile',(*a,z(*a)+TH+.0),(*b,z(*b)+TH+.0),.085)
rid(E_,(-5.1,11.08),(-5.1,5.1),(.3,-.3));rid(S_,(-5.1,5.1),(-7.5,3.15));rid(E_,(-2.2,4.35),(.3,6.85));rid(bS,(-6.39,12.7),(-1.7,12.7));rid(bE,(.38,14.78),(-1.7,12.7),(.38,10.62));rid(W,(-6.39-.38*1.62/.325,11.08),(-6.39,12.7),(XN,14.78),);rid(W,(-8,12.7),(XW,14.78))
rid(wS,(-8,12.7),(-16.2,12.7));rid(wW,(xe,14.78),(-16.2,12.7),(xe,ye));rid(dS,(-2.2,8.87),A3[:2])
for p in FN[:4]:rod('13','ridge tile',(A3[0],A3[1],zA+TH),(p[0],p[1],ze+TH),.07)
rid(tS,(-11.4,yh),(-9.3,4.27),(-7.2,yh));rid(tN,(-11.4,7.28),(-9.3,5.18),(-7.2,7.28));rid(tE,(-9.3,4.27),(-9.3,5.18))
# gutters
def gut(a,b,z0,z1=None,off=.0):
    a=np.array(a,float);b=np.array(b,float);z1=z0 if z1 is None else z1;d=np.array([*(b-a),z1-z0]);L=np.linalg.norm(d);d/=L;s=np.array([d[1],-d[0],0]);s/=np.linalg.norm(s);up=np.cross(s,d);up=up if up[2]>0 else -up
    o=np.array([*a,z0]);v=up;u=s;n=np.cross(u,v);oo=o if n@d>0 else o+d*L
    solid('14','gutter',[(0,-.07),(.12,-.07),(.12,.07),(.10,.07),(.10,-.05),(.02,-.05),(.02,.07),(0,.07)],[],float(L),(tuple(oo),tuple(u),tuple(v)))
g=lambda z,*q:[gut(a,b,z(*a)+.02,z(*b)+.02) for a,b in zip(q,q[1:])]
g(S_,(-7.2,-.3),(.42,-.3));g(E_,(.3,-.3),(.3,6.75));g(lambda x,y:ze,(.3,7.0),(1.2,7.95),(1.2,10.45),(.5,11.15));g(bE,(.38,10.62),(.38,14.9));g(bN,(.38,14.78),(XN,14.78));g(wN,(XW,14.78),(xe,14.78));g(wW,(xe,14.9),(xe,ye))
gut((xe,9.3),(-11.45,9.3),wS(0,9.3)+.02)
gut((-12.42,4.08),(-12.42,7.28),W(-12.3,0)+.02);gut((-11.52,7.28),(-11.52,9.3),W(-11.4,0)+.02)
g(tS,(-11.4,-.5),(-7.2,-.5));gut((-7.2,yh),(-7.2,7.28),tE(-7.2,0)+.02);gut((-7.2,7.28),(-11.4,7.28),tN(0,7.28)+.02);gut((-11.52,yh),(-11.52,7.28),tW(-11.4,0)+.02)
bx('03','dining gutter beam',-2.2,.3,6.85,7.0,2.30,2.50)
bx('03','gallery beam, patio',-15.4,-11.08,9.50,9.64,2.60,2.75)
# tile coping of the patio wall
bx('11','patio wall coping, front',-18.08,-11.1,-.08,.28,2.83,2.90);bx('11','patio wall coping, west',-18.08,-17.72,.28,6.5,2.83,2.90)
# ---- patio: floor, planter and well ----
def arcp(c,r,a0,a1,n=12):return[(c[0]+r*math.cos(math.radians(a0+(a1-a0)*i/n)),c[1]+r*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)]
def planter(x0,x1,y0,y1,r):return Polygon(arcp((x0,y0),r,90,0)+arcp((x1,y0),r,180,90)+arcp((x1,y1),r,270,180)+arcp((x0,y1),r,360,270))
J0=planter(-16.08,-12.70,2.79,6.21,.35);J1=planter(-15.63,-13.15,3.24,5.76,.30);WC=(-14.41,4.55)
slab('09','patio floor',patio.difference(J0),G0,-.08);slab('15','stone planter',J0.difference(J1),G0,-.03);slab('15','planter earth',J1.difference(Point(WC).buffer(.66,32)),G0,-.10)
solid('15','well, stone ring',('circle',*WC,.66),[('circle',*WC,.50)],.98,FL(G0+.02))
def tube(name,q,r,ly='15'):
    for a,b in zip(q,q[1:]):rod(ly,name,a,b,r)
ARCH=[];zt0=.80                            # wrought iron arch: approx, from a photograph and section A-A
for i in range(17):
    t=math.pi*i/16;x=-.68*math.cos(t);z=zt0+1.45*math.sin(t)**.8;x=x*(1-.35*math.sin(t));ARCH.append((WC[0],WC[1]+x,z))
tube('well, iron arch (approx)',ARCH,.016,'08');rod('08','well, pulley hook (approx)',(WC[0],WC[1],2.25),(WC[0],WC[1],1.95),.012)
o,H=grid(0,1.98,.08,.98,13,(1,1),.03,.018);solid('08','iron gate, corridor',o,H,.03,fr_((-.22,4.40),(-.22,6.38))[0])
# ---- fountain: octagon and base from the topographic survey; heights and bowls approximate, from photographs ----
FC=(-5.556,-11.571);OC=[(-5.982,-10.668),(-6.496,-11.233),(-6.46,-11.996),(-5.894,-12.51),(-5.131,-12.474),(-4.617,-11.909),(-4.653,-11.145),(-5.218,-10.631)]
o8=Polygon(OC);i8=o8.buffer(-.17,join_style=2);sq=Polygon([(-6.741,-10.392),(-4.39,-10.376),(-4.37,-12.767),(-6.72,-12.784)])
slab('16','fountain, brick base',sq.difference(o8),G0,G0+.06);slab('17','fountain, tiled pool wall (height approx)',o8.difference(i8),G0,G0+.42);slab('16','fountain, pool floor',i8,G0,G0+.10);slab('05','fountain, water',i8,G0+.10,G0+.24)
REV=[]
def rev(ly,name,pr,c):
    b=r3.RevSurface.Create(plc([(c[0]+r,c[1],z) for r,z in pr]),r3.Line(P3(*c,0),P3(*c,1)),0.0,2*math.pi);b=r3.Brep.CreateFromRevSurface(b,False,False)
    GEO[ly].append((name,b));REV.append((ly,name,pr,c))
    if not(b.IsValid and b.IsSolid):bad.append((name,b.IsValid,b.IsSolid))
g=G0+.10
rev('16','fountain, column and bowls (approx)',[(0,g),(.19,g),(.19,g+.14),(.14,g+.20),(.12,g+.42),(.20,g+.52),(.45,g+.66),(.46,g+.70),(.42,g+.70),(.18,g+.62),(.08,g+.66),(.055,g+.80),(.075,g+.92),(.05,g+1.02),(.07,g+1.14),(.045,g+1.24),(.045,g+1.34),(.10,g+1.42),(.23,g+1.52),(.24,g+1.56),(.20,g+1.56),(.06,g+1.50),(.04,g+1.60),(.09,g+1.68),(.10,g+1.80),(0,g+1.80)],FC)

# ---- interior details, from photographs ----
fr,L=fr_((-7.5,5.98),(-7.5,6.74));ar=Polygon(arcpts(('arch',0,L,0,1.90,2.28),40));fromshape('06','stair arch, wood trim (approx)',ar.buffer(.06).difference(ar).intersection(sbox(-1,0,2,3)),.03,fr)
for y in(3.8,5.3,8.93):bx('03','salon tie beam (approx)',-7.5,-2.7,y-.06,y+.06,3.66,3.81)     # the north one is in the drawings; the other two, in the photographs

# ---- output ----
def save(path='Otraparte_casa_museo.3dm'):    # outside Rhino: writes the .3dm
    F=r3.File3dm();F.Settings.ModelUnitSystem=r3.UnitSystem.Meters;F.Settings.ModelAbsoluteTolerance=.001
    root=r3.Layer();root.Name='Casa_Museo_3D';root.Color=(0,0,0,255);F.Layers.Add(root)
    for n,c in LAY:
        l=r3.Layer();l.Name=n;l.Color=(*c,255);l.ParentLayerId=F.Layers[0].Id
        m=r3.Material();m.Name=n;m.DiffuseColor=(*c,255);m.Transparency=.6 if 'glass' in n else 0;F.Materials.Add(m);l.RenderMaterialIndex=len(F.Materials)-1
        F.Layers.Add(l)
        for name,g in GEO[n[:2]]:
            a=r3.ObjectAttributes();a.LayerIndex=len(F.Layers)-1;a.Name=name
            (F.Objects.AddExtrusion if isinstance(g,r3.Extrusion) else F.Objects.AddBrep)(g,a)
    F.Write(path,8)
def tree():                               # Grasshopper: one branch per layer
    from Grasshopper import DataTree
    from Grasshopper.Kernel.Data import GH_Path
    from System import Object
    t=DataTree[Object]()
    for i,(n,_) in enumerate(LAY):
        for _,g in GEO[n[:2]]:t.Add(g,GH_Path(i))
    return t
def to_rhino():                           # puts the house in the Rhino file; it never deletes or duplicates
    from System.Drawing import Color
    D=Rhino.RhinoDoc.ActiveDoc;R='Casa_Museo_3D'
    if D.ModelUnitSystem!=Rhino.UnitSystem.Meters:return 'NOT baked: the Rhino file is not in metres.'
    for n,_ in LAY:
        i=D.Layers.FindByFullPath(R+'::'+n,-1)
        if i>=0 and len(list(D.Objects.FindByLayer(D.Layers[i]) or [])):return f'NOT baked: the layer {R}::{n} already has objects. Use a new file, or rename the layer group {R}.'
    r=D.Layers.FindByFullPath(R,-1)
    if r<0:l=Rhino.DocObjects.Layer();l.Name=R;r=D.Layers.Add(l)
    k=0
    for n,c in LAY:
        i=D.Layers.FindByFullPath(R+'::'+n,-1)
        if i<0:
            q=Color.FromArgb(*c);m=Rhino.DocObjects.Material();m.Name=n;m.DiffuseColor=q;m.Transparency=.6 if 'glass' in n else 0.0
            l=Rhino.DocObjects.Layer();l.Name=n;l.Color=q;l.ParentLayerId=D.Layers[r].Id;l.RenderMaterialIndex=D.Materials.Add(m);i=D.Layers.Add(l)
        for name,g in GEO[n[:2]]:
            t=Rhino.DocObjects.ObjectAttributes();t.LayerIndex=i;t.Name=name;D.Objects.Add(g,t);k+=1
    D.Views.Redraw();return f'{k} solids baked.'
total=sum(map(len,GEO.values()))
if RH:
    a=tree();names=[n for n,_ in LAY]
    print('Casa Museo Otraparte:',total,'solids,',len(bad),'with errors',bad or '')
    if globals().get('bake'):print(to_rhino())
elif __name__=='__main__':
    save();print(total,'solids,',len(bad),'with errors. File written: Otraparte_casa_museo.3dm')
