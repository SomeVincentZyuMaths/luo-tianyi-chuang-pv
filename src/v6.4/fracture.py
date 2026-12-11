"""Tessellate the right light once. The same polygon IDs and bodies persist from first crack to interlude."""
import math
import numpy as np

IMPACT = np.array([.61,.185])
LEFT,RIGHT,BOTTOM=.039,1.521,-1.087

def arch(x):
    return 1.207-.164*(x/1.65)**2

def boundary(theta):
    ray=np.array([math.cos(theta),math.sin(theta)])
    ox,oy=IMPACT
    dx,dy=ray
    far=(RIGHT-ox)/dx if dx>1e-8 else (LEFT-ox)/dx if dx<-1e-8 else 1e5
    if dy<0: far=min(far,(BOTTOM-oy)/dy)
    if oy+far*dy>arch(ox+far*dx):
        lo,hi=0.,far
        for _ in range(32):
            mid=(lo+hi)*.5
            x,y=IMPACT+mid*ray
            if y>arch(x): hi=mid
            else: lo=mid
        far=(lo+hi)*.5
    return IMPACT+far*ray

def surface(p):
    x,y=p
    u=(x-LEFT)/(RIGHT-LEFT)
    v=(y-BOTTOM)/(arch(x)-BOTTOM)
    return .002+.0038*math.sin(math.pi*u)*math.sin(math.pi*v)+.0015*math.sin(7*x+2*y)*math.sin(3.3*y-x)

def mesh(height_at=surface):
    rng=np.random.default_rng(641210)
    corners=[(LEFT,BOTTOM),(RIGHT,BOTTOM),(RIGHT,arch(RIGHT)),(LEFT,arch(LEFT))]
    angles=sorted(math.atan2(y-IMPACT[1],x-IMPACT[0])%(2*math.pi) for x,y in corners)
    # Unequal sectors terminate exactly at the four jamb corners.
    spokes=[]
    for a,b in zip(angles,angles[1:]+[angles[0]+2*math.pi]):
        count=max(2,round((b-a)/.305))
        spokes += [a+(b-a)*(i+(rng.uniform(-.29,.29) if i else 0.))/count for i in range(count)]
    end=np.array([boundary(t) for t in spokes])
    rings=[]
    for nominal,scatter in [(.12,.044),(.34,.09),(.71,.13)]:
        ring=[]
        for t,edge in zip(spokes,end):
            a=t+rng.uniform(-.085,.085)
            radius=np.linalg.norm(edge-IMPACT)*(nominal+rng.uniform(-scatter,scatter))
            ring.append(IMPACT+radius*np.array([math.cos(a),math.sin(a)]))
        rings.append(np.array(ring))
    polygons=[]
    for j in range(len(end)):
        k=(j+1)%len(end)
        polygons.append(([IMPACT,rings[0][j],rings[0][k]],True))
        for ring,(inner,outer) in enumerate(zip(rings,rings[1:]+[end])):
            a,b,c,d=inner[j],outer[j],outer[k],inner[k]
            if ring==2:
                # On the arched top retain the curved putty line, including across long sectors.
                edge=[]
                if abs(b[1]-arch(b[0]))<1e-5 and abs(c[1]-arch(c[0]))<1e-5:
                    edge=[np.array([x,arch(x)]) for x in np.linspace(b[0],c[0],6)[1:-1]]
                if rng.random()<.44:
                    polygons.extend([([a,b,d],True),([b,*edge,c,d],False)])
                else:
                    polygons.append(([a,b,*edge,c,d],False))
            elif rng.random()<.42:
                polygons.extend([([a,b,c],True),([a,c,d],True)])
            else:
                polygons.append(([a,b,c,d],True))

    kept=[]; flying=[]
    for polygon,mobile in polygons:
        points=np.array(polygon)
        center=points.mean(axis=0)
        radial=center-IMPACT
        radius=np.linalg.norm(radial)
        direction=radial/max(radius,.001)
        variation=rng.random()
        speed=rng.uniform(1.65,3.05)+.74*max(0.,1.-radius)
        velocity=np.array([*(direction*rng.uniform(.32,1.11)+rng.uniform(-.15,.15,2)),speed])
        spin=rng.uniform(-2.5,2.5,3)
        pivot=np.array([*center,height_at(center)])
        data=flying if mobile else kept
        axisData=[*pivot,*velocity,*spin,variation,float(mobile)]
        def put(p,z,normal,dist,side):
            data.append([*p,height_at(p)+z,*normal,*p,dist,side,*axisData])
        # Face fans stay coplanar at the instant of impact, with actual 5 mm cut edges.
        scale=.0026
        for a,b in zip(points,np.roll(points,-1,axis=0)):
            edge=b-a
            length=np.linalg.norm(edge)
            if length<1e-8: continue
            h=abs(edge[0]*(center[1]-a[1])-edge[1]*(center[0]-a[0]))/length
            n=[edge[1]/length,-edge[0]/length,0.]
            for sign in (-1,1):
                normal=(0.,0.,float(sign))
                for p,d in ((center,h),(a,0.),(b,0.)):
                    put(p,sign*scale,normal,d,0.)
            for p,z in ((a,-scale),(b,-scale),(b,scale),(a,-scale),(b,scale),(a,scale)):
                put(p,z,n,0.,1.)
    return np.asarray(kept+flying,'f4'),len(kept),len(flying),len(polygons),sum(s for _,s in polygons)
