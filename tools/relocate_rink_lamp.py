"""Clear the rink photo axis after exporting the original combined prop mesh."""
from pathlib import Path
import json
import numpy as np
from block_geometry import Export


def move():
    root = Path(__file__).resolve().parents[1] / "godot/assets"
    props = root / "zones/zone_foliage_props.glb"
    colliders = root / "data/foliage_colliders.json"
    rows = json.loads(colliders.read_text(encoding='utf-8'))
    start, end, fixed = 267.773, 271.83, 280.93
    x = -17.622
    dx = .078
    def matches(n):
        return [r for r in rows if abs(r["pos"][2]+n)<.01 and abs(r["pos"][0]-x)<.16]
    if matches(end):
        return
    lamp, = matches(start)
    doc = Export(props)
    doc.bin = bytearray(doc.bin)
    mesh = doc.old["meshes"][doc.nodes["河岸 · 灯和坐处 2"]["mesh"]]
    moved = 0
    for p in mesh["primitives"]:
        label = doc.old["materials"][p["material"]]["name"]
        if label.startswith("VTree"):
            continue
        key = p['attributes']['POSITION']
        v = doc.read(key)
        n = -v[:,2]
        # Pull only the free end of the flag cord, keeping the planter
        # between the poles and the next span at their original positions.
        pole = (abs(n-start)<.26) & (abs(v[:,0]-x)<1.15)
        cord = (v[:,1]>5.3) & (n>start) & (n<fixed) & (abs(v[:,0]-x)<.56)
        shift = np.where(cord, np.clip((fixed-n)/(fixed-start),0.,1.), 0.)
        shift[pole & ((label!='RBody') & (label!='VMetal') | (v[:,1]<7.) | (abs(n-start)<.095))]=1.
        moved += np.count_nonzero(shift)
        v[:,0]+=dx*shift
        v[:,2]-=(end-start)*shift
        data=doc.old["accessors"][key]
        if 'min' in data:
            data.update(min=v.min(0).tolist(),max=v.max(0).tolist())
    assert moved>650
    lamp.update(pos=[round(x+dx,3),lamp["pos"][1],-end],kind="river_lamp",radius=.28)
    doc.out=doc.old
    doc.buf=doc.bin
    doc.save(props)
    colliders.write_text(json.dumps(rows,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print(moved,lamp)


if __name__=='__main__':
    move()
