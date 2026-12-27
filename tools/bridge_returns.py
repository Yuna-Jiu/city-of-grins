"""Remove obsolete bridge rail stubs before emitting the four stone returns.
Do not cut the walkable splayed shoulders or alter the main bridge mesh.
"""
import numpy as np
from block_geometry import Export


def trim_returns(zones):
    path=zones/'zone_terrain_river.glb'
    doc=Export(path)
    doc.bin=bytearray(doc.bin)
    changed=0
    for name in ('栏杆 · 第 1 岸','栏杆 · 第 4 岸','坝后 · 取水格栅与汀步栏头'):
        node=doc.nodes[name]
        assert 'translation' not in node and 'rotation' not in node
        for part in doc.old['meshes'][node['mesh']]['primitives']:
            verts=doc.read(part['attributes']['POSITION'])
            key=part['indices']
            ix=doc.read(key).reshape(-1,3)
            n=-verts[ix,2]
            # The nearest full balusters are at n=599.413 and 606.343.
            remove=(n.max(1)>599.59)&(n.min(1)<606.15)
            if not remove.any():
                continue
            assert n[remove].min()>599.38 and n[remove].max()<606.36
            assert np.max(np.abs(verts[ix[remove],0]))<7.35
            kept=ix[~remove]
            ix[:len(kept)]=kept
            attr=doc.old['accessors'][key]
            attr['count']=kept.size
            if 'min' in attr:
                attr.update(min=[int(kept.min())],max=[int(kept.max())])
            changed+=int(remove.sum())
    if changed:
        assert changed==272, changed
        doc.buf=doc.bin
        doc.out=doc.old
        doc.save(path)
