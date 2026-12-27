"""Generate street nursery meshes from the placed trunk and planter locations.
Run after clear_river_lanes and build_festival_streets, before Godot import.
No lamp, sign, trunk collision, sidewalk or dam geometry is replaced.
"""
from pathlib import Path
from collections import Counter
from math import pi, sin, cos, tau
from random import Random
import numpy as np
from block_geometry import Export

ASSETS = Path(__file__).resolve().parents[1] / 'godot/assets'
UP = np.array([0., 1., 0.])
X = np.array([1., 0., 0.])


def unit(v):
    return v / np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1.e-8)


def around(a):
    return np.array([cos(a),0.,sin(a)])


def rgb(h):
    return np.array(list(bytes.fromhex(h)),float)


class Surface:
    def __init__(self):
        self.v, self.n, self.c, self.t = [], [], [], []
        self.size = 0

    def append(self, v, n, c, t):
        self.v.append(v.reshape(-1,3))
        self.n.append(np.broadcast_to(n,v.shape).reshape(-1,3))
        self.c.append(np.broadcast_to(c,v.shape).reshape(-1,3))
        self.t.append(np.asarray(t).reshape(-1,3)+self.size)
        self.size += v.size//3

    def emit(self, out, label):
        v,n,c,t = [np.concatenate(a,axis=0) for a in (self.v,self.n,self.c,self.t)]
        assert np.isfinite(v).all() and t.max()<len(v) and np.linalg.norm(n,axis=1).min()>.9
        return out.primitive(v,n,t.flatten(),out.mats[label],np.clip(c,1,255).astype('u1'))

    def wood(self, nodes, radii, col, sides=7, phase=0):
        # Taper along broken branch axes. Smooth across each section, keeping
        # subtle vertical flutes in the bark and a darker side at the branch fork.
        nodes=np.array(nodes)
        d=unit(np.gradient(nodes,axis=0))
        ref=np.eye(3)[np.argmin(np.abs(d).max(axis=0))]
        u=unit(np.cross(d,ref))
        w=np.cross(d,u)
        a=np.arange(sides)*tau/sides+phase
        normal=np.cos(a)[:,None]*u[:,None]+np.sin(a)[:,None]*w[:,None]
        pos=nodes[:,None]+normal*(np.array(radii)[:,None,None]*(1+.046*np.sin(5*a)[:,None]))
        shade=(.936+.061*np.cos(3*a)[:,None]+.032*np.sin(7*a)[:,None])*col
        j=np.arange(sides)
        k=(j+1)%sides
        faces=np.stack([j,k,k+sides,j,k+sides,j+sides],axis=1)
        self.append(pos,normal,shade,faces+np.arange(len(nodes)-1)[:,None,None]*sides)
        self.append(pos[-1],d[-1],col*.9,[[0,t,t+1] for t in range(1,sides-1)])

    def fans(self, origins, ends, widths, colors, outward, roll, bent=True):
        # A keeled blade. Use a radial normal field so a spray reads as a
        # volume under raking sun rather than disconnected bright triangles.
        a,b=np.array(origins),np.array(ends)
        axis=unit(b-a)
        across=unit(np.cross(axis,UP+.06*X))
        twist=np.array(roll)[:,None]
        across=across*np.cos(twist)+np.cross(across,axis)*np.sin(twist)
        tilt=unit(np.cross(across,axis))
        w=np.asarray(widths)[:,None]
        mid=.52*a+.48*b
        c=np.asarray(colors)
        nn=unit(np.array(outward)*.81+tilt*.46+.18*UP)
        if bent:
            v=np.stack([a,mid-across*w,mid+tilt*w*.42,mid+across*w,b],axis=1)
            lit=np.array([.68,.97,1.065,.89,1.13])[:,None]
            normals=unit(nn[:,None]+np.array([0,-.28,0,.28,.12])[:,None]*across[:,None])
            t=[[0,1,2],[0,2,3],[1,4,2],[2,4,3]]
        else:
            left=across*w*.97
            m=a*.70+b*.30
            t2=a*.36+b*.64
            v=np.stack([a,m-left*.88,t2-left,b,t2+left,m+left*.88],axis=1)
            lit=np.array([.67,.84,.98,1.17,1.05,.96])[:,None]
            normals=nn[:,None]
            t=[[0,1,5],[1,2,5],[2,4,5],[2,3,4]]
        self.append(v,normals,c[:,None]*lit,np.array(t)+np.arange(len(v))[:,None,None]*v.shape[1])

    def spray(self, rng, points, directions, sizes, dyes, count, length, bent=True):
        # Leaf bases grow from the wood outwards. The asymmetric bunch has
        # small, separate terminal leaves with a higher value at the tips.
        size=np.repeat(sizes,count)[:,None]
        center=np.repeat(points,count,axis=0)
        reach=np.repeat(directions,count,axis=0)
        n=len(center)
        delta=unit(rng.normal(size=(n,3)))*rng.uniform(.05,1,(n,1))
        delta[:,1]*=.78
        a=center+delta*size
        d=unit(.62*reach+delta+.45*rng.normal(size=(n,3))+.08*UP)
        b=a+d*length*rng.uniform(.63,1.37,(n,1))
        c=np.repeat(dyes,count,axis=0)*rng.uniform(.82,1.13,(n,1))*(.95+.14*delta[:,1:2])
        self.fans(a,b,length*rng.uniform(.182,.337,n),c,unit(reach+delta*1.55),
                  rng.uniform(-1.07,1.07,n),bent)

    def tuft(self, rng, center, radius, color, up=.28, steps=8):
        # Low frequency inner sprays carry the silhouette when fine leaves
        # become subpixel. Vary ring heights, radii and azimuth per lobe.
        a=np.arange(steps)*tau/steps+rng.uniform(0,3)
        angles=np.vstack([a,a+.34,a+.14])
        y=np.array([-.64,0,.62])[:,None]+rng.uniform(-.16,.16,(3,steps))
        ring=(1.-y*y)**.5
        shell=np.stack([np.cos(angles)*ring,y,np.sin(angles)*ring],axis=-1).reshape(-1,3)
        shell=np.vstack((shell, -UP,UP))
        p=center+shell*radius*rng.uniform(.76,1.22,(len(shell),1))
        n=unit(shell+up*UP)
        c=(.91+.22*shell[:,1:2]+rng.uniform(-.1,.06,(len(shell),1)))*color
        q=[]
        for j in range(steps):
            k=(j+1)%steps
            q.extend([[steps*3,j,k],[steps*3+1,k+steps*2,j+steps*2]])
            for off in [0,steps]:
                t,r=j+off,k+off
                q.extend([[t,t+steps,r],[r,t+steps,r+steps]])
        self.append(p,n,c,q)


def tree(seed, background=False):
    rng=np.random.default_rng(351+seed)
    leaf,wood,tip=Surface(),Surface(),Surface()
    skin=rgb(['71533e','76604e','775a45','745545'][seed%4])
    olive=rgb(['568a51','46835d','5d914e','518966'][seed%4])
    sunlit=rgb(['99b94e','89b968','a8bf55','86b566'][seed%4])
    v=around(rng.uniform(0,tau))
    base=UP*0
    hub=UP*2.17
    wood.wood([base,UP*.37,UP*.65,UP*1.5,hub,UP*3.05+v*.14,UP*4.5+v*.34,UP*5.2+v*.15],
              [.30,.239,.205,.179,.153,.125,.082,.024],skin,10)
    for i in range(6):
        r=around(1.047*i)
        wood.wood([UP*.33+r*.59,UP*.45+r*.285,UP*.95+r*.09],[.08,.107,.088],skin*.88,6)
    pts,dirs,sizes,dyes=[],[],[],[]
    phase=rng.uniform(0,tau)
    for j in range(11):
        # Lower limbs reach to the street, upper ones narrow towards the leader.
        a=phase+j*2.399+rng.uniform(-.29,.29)
        h=j/10.
        u=around(a)
        tangent=around(a+pi/2)
        start=UP*(1.94+2.45*h)+v*(.29*h)
        elbow=start+u*rng.uniform(.45,.74)+UP*rng.uniform(.57,.99)
        reach=(1.0-h**2*.65)*rng.uniform(1.38,2.01)
        dest=UP*(3.62+1.93*h+rng.uniform(-.16,.16))+u*reach
        elbow2=dest*.55+elbow*.45+tangent*.18
        wood.wood([start,elbow,elbow2,dest],[.106-.042*h,.078-.032*h,.047,.013],skin,6)
        for k in range(3):
            end=(dest if k==0 else (dest*.84+elbow2*.16+tangent*(.63 if k==1 else -.63)
                         +UP*rng.uniform(-.47,.39)+u*rng.uniform(-.37,.14)))
            if k!=0 and not background:
                wood.wood([elbow2,end*.57+elbow2*.43+UP*.17,end],[.042,.025,.009],skin,5)
            spread=rng.uniform(.59,.89)
            tint=olive*(1.-h*.4)+sunlit*(h*.4)
            tint*=rng.uniform(.89,1.08)
            radii=np.array([1.04,.87,1.04])*spread
            leaf.tuft(rng,end,radii*(.93 if background else .68),tint*.88,steps=5 if background else 7)
            if background:
                continue
            for l in range(17):
                # Evenly distribute shoots underneath too, when seen from street level.
                y=2.*(l+.5)/17.-1.
                w=around(l*2.4+a)*(1.-y*y)**.5+UP*y
                p=end+radii*w*rng.uniform(.64,1.03)
                if l%4==0:
                    wood.wood([end,p],[.017,.005],skin,4)
                if l%2==0: leaf.tuft(rng,p,[.237,.184,.243],tint*rng.uniform(.86,1.04),steps=4)
                pts.append(p)
                dirs.append(w)
                sizes.append(spread*.305)
                dyes.append((tint*.75+sunlit*.25)*(1.+.09*w[1]))
    if not background:
        tip.spray(rng,pts,dirs,sizes,dyes,10,.224,False)
    return wood,leaf,tip


def palm(seed):
    rng=np.random.default_rng(seed+100)
    leaf,wood,tip=Surface(),Surface(),Surface()
    # Standard 8 m trunk leans 0.78 m along local X. Instance transform fits
    # the feet, top and azimuth of the six original tapered trunk segments.
    def trunk(t):
        return np.array([.78*t*t,t*8.,0.])
    stem=rgb('96704b')
    steps=np.arange(0,1.001,.05)
    wood.wood([trunk(t) for t in steps],[.209-.08*t+.08*(1.-t)**16 for t in steps],stem,10)
    head=trunk(1.)
    for j in range(15):
        u=around(j*2.4)
        p=head-UP*(.70-.04*j)
        wood.wood([p,p+u*.186+UP*.16,p+u*.32+UP*.245],[.128,.118,.066],stem*rng.uniform(.63,.97),5)
    for j in range(20):
        a=j*2.4+seed+rng.uniform(-.15,.15)
        d=around(a)
        side=around(a+pi/2)
        h=j/19.
        arc=1.44+1.23*h
        length=rng.uniform(2.62,3.43)*(1.-.74*h**4)
        drop=3.5-2.76*h
        start=head+UP*(h*.55-.18)
        twist=rng.uniform(-.471,.471)
        def path(t):
            return start+d*length*(1.2*t-.2*t*t)+UP*t*(arc-drop*t)+side*twist*t*t
        times=np.linspace(0,1,9)
        wood.wood([path(t) for t in times],[.050*(1-t)+.009 for t in times],
                  rgb('969748')*(.7+.4*h),5)
        color=rgb(['397651','48854f','36795d','5b8d47'][j%4])*(.8+.37*h)
        for s in (-1,1):
            for k in range(22):
                t=(k+.18*rng.random())/25+.071
                width=sin(t*pi)**.72*(.63-.18*h)*rng.uniform(.9,1.12)
                p=path(t)
                q=path(t+.046)
                mid=path(t+.064)+s*width*.53*side+UP*.03
                end=path(t+.149)+s*width*side-UP*(.75-h*.31)*width
                normal=unit(UP*(.59+.4*h)+d*(t-.38)+s*.44*side)
                c=color*rng.uniform(.84,1.16)
                leaf.append(np.array([p,q,mid,mid+q-p,end]),
                            np.array([UP,UP,normal,normal,unit(normal+s*.84*side)]),
                            c*np.array([.63,.66,1.,.92,1.13])[:,None],
                            [[0,1,2],[2,1,3],[2,3,4]])
    return wood,leaf,tip

def border(seed,roses=False):
    rng=np.random.default_rng(78+seed)
    leaf,wood,tip=Surface(),Surface(),Surface()
    pts,dirs,sizes,dyes=[],[],[],[]
    for s in (-1,1):
        center=X*(1.643*s)
        if roses:
            for i in range(8):
                a=2.4*i
                end=center+around(a)*.452+UP*rng.uniform(1.10,1.57)
                wood.wood([center+UP*.46,center+around(a)*.24+UP*.93,end],[.051,.036,.011],rgb("634832"),5)
                leaf.tuft(rng,end,[.264,.231,.269],rgb('41724b'),steps=6)
                for k in range(22):
                    d=unit(around(k*2.41)+rng.uniform(-1.06,1.28)*UP)
                    pts.append(end+.28*d)
                    dirs.append(d)
                    sizes.append(.175)
                    dyes.append(rgb('669450'))
        for j in range(18):
            a=2.4*j
            r=.40+.58*((j+.2)/18)**.5
            d=around(a)
            p=UP*rng.uniform(.60,.74)+center+d*r
            if abs(p[0])<1.1 and abs(p[2])>.68:
                continue
            tint=rgb(['44693b','639139','4e863e','396942'][j%4])
            leaf.tuft(rng,p,[.289,.174,.27],tint*.92,steps=6)
            for k in range(11):
                w=unit(around(k*2.4)+UP*rng.uniform(-.37,1.48))
                pts.append(p+.207*w)
                dirs.append(w)
                sizes.append(.132)
                dyes.append(tint*rng.uniform(1.0,1.29))
            if j%4==0:
                continue
            color=rgb(['fff9e1','ff7747','ffd128','fa4739','ff955d'][int(rng.integers(5))])
            for k in range(3):
                head=p+around(k*2.4+a)*rng.uniform(.056,.164)+UP*rng.uniform(.29,.46)
                up=unit(UP*rng.uniform(.52,1.5)+around(k*2.4+a))
                wood.wood([p,head],[.009,.005],tint,4)
                u=unit(np.cross(up,X))
                v=np.cross(up,u)
                rad=rng.uniform(.073,.109)
                for i in range(7):
                    angle=i*tau/7
                    reach=u*cos(angle)+v*sin(angle)
                    dye=color*rng.uniform(.90,1.04)
                    # Rolled outer edge, petals lie in the same floret plane.
                    tangent=np.cross(up,reach)
                    q=rad*reach
                    r=rad*tangent
                    base=head+q*.11
                    tip.append(np.array([base,head+q*.65+r*.31+up*.029,head+q*.94+r*.192+up*.036,
                                         head+q*.94-r*.192+up*.036,head+q*.65-r*.31+up*.029]),
                               up,dye*np.array([.62,.93,1.07,1.,.92])[:,None],[[0,1,2],[0,2,3],[0,3,4]])
                tip.tuft(rng,head+.018*up,[.031,.024,.031],rgb('ffb51c'),steps=4)
    tip.spray(rng,pts,dirs,sizes,dyes,6,.146,False)
    return wood,leaf,tip

def parts(e,p):
    # Weld split normals for geometry analysis.
    v=e.read(p["attributes"]["POSITION"])
    ix=e.read(p["indices"]).reshape(-1,3)
    pts,ids=np.unique(np.round(v,4),axis=0,return_inverse=True)
    ids=ids.ravel()
    tri=ids[ix]
    mapping=np.arange(len(pts))
    for j in range(35):
        m=mapping[tri].min(axis=1)
        prev=mapping.copy()
        for k in range(3):np.minimum.at(mapping,tri[:,k],m)
        mapping=mapping[mapping]
        if np.array_equal(prev,mapping):break
    grp=mapping[ids];s=np.argsort(grp)
    return np.split(s,np.where(np.diff(grp[s]))[0]+1)

def plant_sites():
    # Detect the original centre from welded geometry, not loose collider tags:
    # the tagged tree list also contains benches and a few street lamps.
    for filename in ['foliage_props','terrain_river']:
        e=Export(ASSETS/('zones/zone_'+filename+'.glb'))
        for name,n in e.nodes.items():
            ps=e.old['meshes'][n['mesh']]['primitives']
            stems={e.old['materials'][p['material']]['name']:p for p in ps}
            if 'VTreeTwig' not in stems:
                continue
            def pieces(mat):
                p=stems[mat]
                v=e.read(p["attributes"]["POSITION"])
                for i in parts(e,p):
                    yield v[i]
            assert 'translation' not in n and 'rotation' not in n
            for v in pieces('VTreeTwig'):
                h=np.ptp(v[:,1])
                if len(v)==36 and h>2:
                    x,_,z=v.mean(0)
                    foot=np.array([x,v[:,1].min(),z])
                    yield 'Grove' if name.startswith('山脚') else 'Oak',foot,h/4.12,None
            links=[]
            for v in pieces('VTreeJoint'):
                if len(v)==36:
                    cut=v[:,1].mean()
                    links.append((v[v[:,1]<cut].mean(0),v[v[:,1]>cut].mean(0)))
            for a,b in links:
                if any(np.linalg.norm(t-a)<.06 for _,t in links):
                    continue
                for j in range(5):
                    b=next(t for s,t in links if np.linalg.norm(s-b)<.06)
                d=b-a
                yield 'Palm',a,d[1]/8.,-np.arctan2(d[2],d[0])
    e=Export(ASSETS/'modules/festival_streets.glb')
    for name,n in e.nodes.items():
        kind=name.split(' ')[0]
        if kind not in ('Laurel','Citrus','Roses') or 'colonly' in name:
            continue
        p=np.array(n['translation'],float)
        a=2*np.arctan2(n['rotation'][1],n['rotation'][3])
        yield 'Roses' if kind=='Roses' else 'Bed',p,1.,a
        if kind!='Roses':
            for s in (-1,1):
                yield 'Pair',p+around(-a)*1.643*s+UP*.10,.969+.063*s,None

def patio_sites():
    # Detached tree pits in the apartments and the pool use an earlier rig.
    # Read the local tilt from each trunk and respect the pool's rotated parent.
    for district in ('foliage_props','sunwave_pool'):
        src=Export(ASSETS/('zones/zone_'+district+'.glb'))
        nodes=src.old['nodes']
        def visit(i,origin,turn,size):
            node=nodes[i]
            p=np.array(node.get('translation',[0,0,0]))*size
            pos=origin+p[0]*around(-turn)+UP*p[1]+p[2]*around(pi/2-turn)
            label=node['name']
            oak=label.startswith(('树池 · 阔叶','阔叶遮荫树 · 螺栓基脚'))
            palm_tree=label.startswith(('棕榈 · 圆台','Coastal palm '))
            if not (oak or palm_tree or 'children' in node):
                return
            x,y,z,w=node.get('rotation',[0,0,0,1])
            scale=np.array(node.get('scale',[1,1,1]))
            assert abs(x)+abs(z)<1e-5 and np.ptp(scale)<1e-5 and 'matrix' not in node
            size*=scale[1]
            turn+=2*np.arctan2(y,w)
            if oak:
                yield 'Oak',pos+UP*.16*size,turn,size,1.0
            elif palm_tree:
                prims=src.old['meshes'][node['mesh']]['primitives']
                stem=next(p for p in prims if src.old['materials'][p['material']]['name']=='Wood')
                verts=src.read(stem['attributes']['POSITION'])
                top=verts[verts[:,1]>verts[:,1].max()-.4].mean(0)
                yield 'Palm',pos,turn-np.arctan2(top[2],top[0]),size,(top[1]-.59)/8.
            for child in node.get('children',[]):
                yield from visit(child,pos,turn,size)
        for root in src.old['scenes'][0]['nodes']:
            yield from visit(root,np.zeros(3),0.,1.)


def forest_edge(out):
    # Keep the original skyline feet, but group the foliage into overlapping,
    # offset crowns. One surface per hillside sector, never a node per crown.
    terrain=Export(ASSETS/'zones/zone_terrain_river.glb')
    rng=np.random.default_rng(4238)
    patches={}
    count=0
    for name,node in terrain.nodes.items():
        if '成片的树冠' not in name:
            continue
        assert not {'translation','rotation','scale','matrix'}.intersection(node)
        for p in terrain.old['meshes'][node['mesh']]['primitives']:
            material=terrain.old['materials'][p['material']]['name']
            assert material.startswith('VHills')
            verts=terrain.read(p['attributes']['POSITION'])
            for ids in parts(terrain,p):
                v=verts[ids]
                center=(v.max(0)+v.min(0))*.5
                r=np.ptp(v,axis=0)*.5
                assert r.min()>.01
                patch=(name,int(center[0]//185),int(center[2]//145))
                batch=patches.setdefault(patch,Surface())
                tone=rng.uniform(.0,1.)
                leaves=rgb('387669')*(1-tone)+rgb('779756')*tone
                # Trunks recede behind the terrain; anchor each crown low.
                batch.tuft(rng,center-UP*r[1]*.17,r*[.84,.87,.84],leaves*.87,steps=6)
                phase=rng.uniform(0,tau)
                for i in range(5):
                    direction=around(phase+i*tau/5+rng.uniform(-.25,.25))
                    h=rng.uniform(-.24,.58)
                    branch=center+r*(direction*(.67-.24*max(h,0))+UP*h)
                    extent=r*rng.uniform(.34,.54)*np.array([1.,1.15,1.])
                    batch.tuft(rng,branch,extent,leaves*(.99+.13*h),steps=4)
                batch.tuft(rng,center+r*(UP*.655+around(phase)*.19),
                           r*[.535,.448,.517],leaves*1.055,steps=5)
                count+=1
    assert count>0
    for i,patch in enumerate(patches.values()):
        name='Ridge %03d'%i
        mesh=out.add('meshes',dict(name=name,primitives=[patch.emit(out,'canopy')]))
        out.out['scenes'][0]['nodes'].append(out.add('nodes',dict(name=name,mesh=mesh)))
    print('Ridge:',count,'stands in',len(patches),'sectors')


def build():
    out=Export(ASSETS/'zones/zone_houses_base.glb')
    out.out['materials']=[]
    out.mats={}
    for code,label in [('wood','Bark'),('canopy','Foliage')]:
        out.mats[code]=out.add('materials',dict(name='MAT_Nursery_'+label,doubleSided=True,
              pbrMetallicRoughness=dict(metallicFactor=0,roughnessFactor=.82)))
    mesh_cache={}
    def mesh(kind,seed):
        key=(kind,seed)
        if key not in mesh_cache:
            if kind in ('Bed','Roses'):
                pieces=border(seed,kind=='Roses')
            elif kind=='Palm':
                pieces=palm(seed)
            else:
                pieces=tree(seed,kind=='Grove')
            main=[pieces[0].emit(out,'wood'),pieces[1].emit(out,'canopy')]
            if kind in ('Oak','Palm'):
                # The topsoil disk was packed in VTreeTwig alongside the old trunk.
                disk=Surface()
                radius=1.077 if kind=='Oak' else .804
                ring=np.array([around(-tau*i/24)*radius+UP*.369 for i in range(24)])
                disk.append(ring,UP,rgb('795a3c'),[[0,i,i+1] for i in range(1,23)])
                soil=out.add('meshes',dict(name='Mulch',primitives=[disk.emit(out,'wood')]))
            else:
                soil=None
            body=out.add('meshes',dict(name=kind+str(seed),primitives=main))
            tip=None
            if pieces[2].size:
                tip=out.add('meshes',dict(name=kind+' tips '+str(seed),primitives=[pieces[2].emit(out,'canopy')]))
            mesh_cache[key]=(body,tip,soil)
        return mesh_cache[key]

    random=Random(1987)
    counts=Counter()
    for i,(k,pos,h,a) in enumerate(plant_sites()):
        counts[k]+=1
        seed=random.randrange(3 if k in ('Oak','Pair','Grove','Palm') else 2)
        body,tip,soil=mesh('Oak' if k=='Pair' else k,seed)
        if a is None:
            a=random.uniform(0,tau)
        height=1. if k in ('Bed','Roses') else float(h)
        radius=1.
        if k in ('Pair','Oak','Grove'):
            radius=(.81 if k=='Pair' else .92)*random.uniform(.94,1.04)
        for prefix,idx in [(k,body),('Spray'+k,tip),('Soil',soil)]:
            if idx is None:
                continue
            node=dict(mesh=idx,name=prefix+' %03d'%i,translation=pos.tolist())
            if prefix!='Soil':
                node.update(rotation=[0.,sin(a/2),0.,cos(a/2)],scale=[radius,height,radius])
            out.out['scenes'][0]['nodes'].append(out.add('nodes',node))
    print(counts)
    assert counts['Pair']==2*counts['Bed'] and counts['Palm'] and counts['Oak']
    pits=Counter()
    for i,(k,pos,a,size,lift) in enumerate(patio_sites()):
        pits[k]+=1
        body,tip,soil=mesh(k,i%3)
        for prefix,idx in [(k,body),('Spray'+k,tip),('Soil',soil if k=='Oak' else None)]:
            if idx is None:
                continue
            s=size*(.88 if prefix=='Soil' else 1.)
            node=dict(mesh=idx,name=prefix+' Court %03d'%i,translation=pos.tolist(),
                      rotation=[0.,sin(a/2),0.,cos(a/2)],scale=[s,size*lift,s])
            out.out['scenes'][0]['nodes'].append(out.add('nodes',node))
    print('Detached planters:',pits)
    assert pits['Oak'] and pits['Palm']
    forest_edge(out)
    out.save(ASSETS/'modules/street_nursery.glb')


if __name__=='__main__':
    build()
