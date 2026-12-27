"""Reposition baked groups in the original, unsplit river exports, with their physics.
Usage: python tools/clear_river_lanes.py [original godot/assets folder]
Originals are required only to redo the operation; a second run on fixed data is a no-op.
"""
from pathlib import Path
import sys
import json
import numpy as np
from block_geometry import Export

target=Path(__file__).resolve().parents[1]/'godot/assets'
src=Path(sys.argv[1]) if len(sys.argv)>1 else target


def shift(doc, name, moves, group):
    mesh=doc.old['meshes'][doc.nodes[name]['mesh']]
    counts=[0]*len(moves)
    for part in mesh['primitives']:
        paint=doc.old['materials'][part['material']]['name']
        key=part['attributes']['POSITION']
        verts=doc.read(key)
        tri=doc.read(part['indices']).reshape(-1,3)
        initial=verts.copy()
        for i,(x,z,u,v) in enumerate(moves):
            dist=np.hypot(initial[:,0]-x,initial[:,2]+z)
            if group=='tree':
                # The cable, lamp posts and flags share this mesh. Only crowns
                # use the VTree materials; planters and trunk cuffs sit low.
                mask=(dist<4.46) if paint.startswith('VTree') else ((dist<1.45)&(initial[:,1]<4.42))
            elif group=='bench':
                mask=(dist<1.52)&(initial[:,1]<3.29)
            else:
                mask=dist<1.96
            sides=mask[tri].sum(axis=1)
            assert not np.any((sides>0)&(sides<3)), (name,paint,x,z)
            counts[i]+=int(np.count_nonzero(mask))
            verts[mask,0]+=u-x
            verts[mask,2]+=z-v
        attr=doc.old['accessors'][key]
        if 'min' in attr:
            attr.update(min=verts.min(axis=0).tolist(),max=verts.max(axis=0).tolist())
    assert all(n in {'tree':(900,1019),'bench':(336,),'table':(714,)}[group] for n in counts),counts
    print(name,group,len(moves),counts)


def clear_library(folder):
    # This palm and its pot are one group split across several materials.
    # Regenerate street_nursery.glb from the moved trunk after this step.
    colliders=folder/'data/foliage_colliders.json'
    rows=json.loads(colliders.read_text(encoding='utf-8'))
    x,n,u,v=76.073,499.17,77.11,488.73
    def here(a,b):
        return [r for r in rows if r["kind"]=="street_tree"
                and abs(r["pos"][0]-a)<.01 and abs(r["pos"][2]+b)<.01]
    # The palm on the edge of the original fountain mosaic has a visible
    # raised kerb in the terrain mesh, but no body in the original prop list.
    changed=False
    if not here(71.25,502.0):
        rows.append(dict(kind="street_tree",pos=[71.25,2.035,-502.0],radius=1.,height=2.8))
        changed=True
    if not here(u,v):
        tree,=here(x,n)
        path=folder/'zones/zone_foliage_props.glb'
        doc=Export(path)
        doc.bin=bytearray(doc.bin)
        shift(doc,'零散的行道树 · 457',[(x,n,u,v)],'tree')
        doc.buf=doc.bin
        doc.out=doc.old
        doc.save(path)
        tree['pos']=[u,tree['pos'][1],-v]
        changed=True
    if changed:
        colliders.write_text(json.dumps(rows,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')


def build():
    data=Path('data/foliage_colliders.json')
    rows=json.loads((src/data).read_text(encoding='utf-8'))
    if any(r['kind']=='umbrella_table' and abs(r['pos'][0]+44.03)<.01 for r in rows):
        print('Cafe already relocated.')
        clear_library(target)
        return
    tasks=[]
    for filename in ['zone_terrain_river.glb','zone_foliage_props.glb']:
        rel=Path('zones')/filename
        doc=Export(src/rel)
        doc.bin=bytearray(doc.bin)
        def relocate(j,x,n):
            old=rows[j]['pos']
            result=(old[0],-old[2],round(x,3),round(n,3))
            old[0]=result[2]
            old[2]=-result[3]
            return result
        if 'terrain' in filename:
            moves=[]
            for j,r in enumerate(rows):
                x,_,z=r['pos']
                if r['kind']=='umbrella_table' and -40<x<-34 and abs(z+224)<.1:
                    moves.append(relocate(j,-44.03 if x<-37 else -44.38,220.24 if x<-37 else 229.8))
                    r['radius']=1.38
            assert len(moves)==2
            shift(doc,'外摆 · 伞下的三把椅子',moves,'table')
            walls=[]
            for k in (1,4):
                mesh=doc.old['meshes'][doc.nodes['岸墙与分色 · '+str(k)]['mesh']]
                wall=next(m for m in mesh['primitives'] if doc.old['materials'][m['material']]['name']=='VSeaWall')
                pts=doc.read(wall['attributes']['POSITION'])
                walls.append({round(-z):float(x) for x,y,z in pts if abs(y-1.62)<.026})
        else:
            for k,wall,side in [(1,walls[0],-1),(4,walls[1],1)]:
                name='河岸 · 灯和坐处 '+str(k)
                mesh=doc.old['meshes'][doc.nodes[name]['mesh']]
                rim=next(m for m in mesh['primitives'] if doc.old['materials'][m['material']]['name']=='VTile')
                pts=doc.read(rim['attributes']['POSITION'])
                rim=pts[(pts[:,1]>2.29)&(pts[:,1]<2.48)]
                planks=next(m for m in mesh['primitives'] if doc.old['materials'][m['material']]['name']=='VPlank')
                wood=doc.read(planks['attributes']['POSITION'])
                trees,benches=[],[]
                for j,r in enumerate(rows):
                    x,_,z=r['pos']
                    if not 180 < -z < 484 or r['kind'] not in ['river_tree','river_bench']:continue
                    shore=np.interp(-z,sorted(wall),[wall[n] for n in sorted(wall)])
                    if not 3.9<side*(x-shore)<5.6:continue
                    if np.any(np.hypot(wood[:,0]-x,wood[:,2]-z)<1.5):
                        r['kind']='river_bench'
                        benches.append(relocate(j,shore+side*4.08,-z))
                        r.pop('radius')
                        r.pop('height')
                        r['size']=[.65,1.1,2.32]
                        continue
                    dist=np.hypot(rim[:,0]-x,rim[:,2]-z)
                    ring=dist[dist<1.5]
                    if len(ring)==0:
                        r.update(kind='river_lamp',radius=.28)
                        continue
                    assert len(ring)==56
                    r['radius']=round(float(max(ring)),2)
                    trees.append(relocate(j,shore+side*3.89,-z))
                shift(doc,name,trees,'tree')
                shift(doc,name,benches,'bench')
        doc.buf=doc.bin
        doc.out=doc.old
        tasks.append((doc,target/rel))
    for obj,file in tasks:
        obj.save(file)
    (target/data).write_text(json.dumps(rows,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    clear_library(target)


if __name__=='__main__':
    build()
