"""The hand-drawn Sundaze logotype. Bake to triangles to avoid a Shapely dependency in Blender."""
import json,sys
from pathlib import Path
folder=Path(__file__).resolve().parent
sys.path.insert(0,str(folder.parent/'work'/'tools'))
import shapely as sh
from shapely.geometry import LineString, Polygon, Point
from shapely.ops import unary_union
import numpy as np
def shift(p):
    x,y=p
    return (x+.21*y,y+.043*x)
paths=[]
def stroke(w,start,*rest):
    a=np.array(start)
    pts=[a]
    for nums in rest:
        if len(nums)==2:
            a=np.array(nums)
            pts.append(a)
            continue
        b,c,d=np.array(nums).reshape(3,2)
        for u in np.linspace(0,1,23)[1:]:
            v=1-u
            pts.append(a*v**3+3*b*v*v*u+3*c*v*u*u+d*u**3)
        a=d
    paths.append(LineString([shift(p) for p in pts]).buffer(w*.5,quad_segs=9))
# S
stroke(.229,(1.063,1.279),(1.42,1.943,.007,1.819,.105,1.243),(.172,.857,1.286,.95,1.256,.454),(1.212,-.056,-.036,-.212,.018,.331),(.031,.47,.154,.553,.317,.526))
stroke(.115,(1.01,.046),(1.251,.172,1.388,.42,1.535,.646))
# u
stroke(.224,(1.591,.939),(1.569,.628,1.392,.04,1.722,.038),(1.983,.04,2.19,.606,2.163,.916),(2.13,.375),(2.096,.024,2.223,-.039,2.396,.162))
stroke(.089,(2.38,.155),(2.512,.312,2.516,.505,2.57,.784))
# n
stroke(.222,(2.602,.915),(2.553,.116),(2.635,.847,3.245,1.367,3.206,.575),(3.173,.292),(3.154,.026,3.264,-.055,3.46,.13))
# d
stroke(.216,(4.238,.746),(4.135,1.059,3.582,.983,3.555,.414),(3.517,-.15,4.074,-.081,4.196,.515))
stroke(.214,(4.329,1.556),(4.206,.286),(4.172,.022,4.344,-.052,4.511,.183))
# a
stroke(.211,(5.183,.786),(4.939,1.1,4.607,.818,4.586,.384),(4.548,-.17,5.069,-.051,5.214,.515))
stroke(.21,(5.259,.905),(5.201,.246),(5.193,.016,5.35,-.012,5.512,.167))
# z
stroke(.196,(5.581,.812),(5.74,1.021,6.065,.727,6.305,.918),(5.646,.066),(5.863,.246,6.233,-.12,6.495,.135))
# e
stroke(.208,(6.513,.385),(7.098,.428,7.304,.907,6.953,.93),(6.516,.96,6.328,.143,6.82,.058),(7.088,.006,7.329,.18,7.42,.332))
# tail
stroke(.126,(.768,-.34),(2.99,-.052,5.355,-.731,7.04,-.205))
outline=unary_union(paths).simplify(.003)
def mesh(q):
    q=q.simplify(.005)
    polys=list(sh.get_parts(q))
    pts=[];ids={};faces=[];edges=[]
    def idx(p):
        a=tuple(round(f,5) for f in p)
        if a not in ids:
            ids[a]=len(pts);pts.append(a)
        return ids[a]
    for pol in polys:
        for tri in sh.get_parts(sh.constrained_delaunay_triangles(pol)):
            a=sh.orient_polygons(tri)
            faces.append([idx(p) for p in list(a.exterior.coords)[:3]])
        for ring in [sh.orient_polygons(pol).exterior,*sh.orient_polygons(pol).interiors]:
            ptsr=[idx(p) for p in ring.coords]
            edges+=list(zip(ptsr,ptsr[1:]))
    return pts,faces,edges
parts=[mesh(outline.buffer(delta)) for delta in [0.,.045,.102,.127]]
(folder/'script.json').write_text(json.dumps(parts,separators=(',',':')))

