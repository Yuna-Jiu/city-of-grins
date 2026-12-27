"""Plan of the upper circuit, in east/north metres. Regenerate with build_city_blocks.
The field encodes distance, not colour: the street shader still lays every stone
at world scale. All approaches meet on one receiver even on a change of grade.
"""
import struct
import zlib
import numpy as np
from block_geometry import Export

# Pixel centres, 10 cm spacing. Keep aligned with upper_walk.gdshaderinc.
X0,N0,WIDTH,HEIGHT=-115.,475.,2300,1720
PIX=.10


def field():
    return np.full((HEIGHT,WIDTH),8.,np.float32)


def line(grid,points):
    """Union tapered capsules, with local windows for narrow street pieces."""
    for (x,n,r),(u,v,s) in zip(points,points[1:]):
        margin=max(r,s)+2.2
        i=max(0,int((min(x,u)-margin-X0)/PIX))
        j=max(0,int((min(n,v)-margin-N0)/PIX))
        a=grid[j:max(0,int((max(n,v)+margin-N0)/PIX)+2),i:max(0,int((max(x,u)+margin-X0)/PIX)+2)]
        dx=X0+(i+np.arange(a.shape[1],dtype=np.float32)+.5)*PIX-x
        dn=N0+(j+np.arange(a.shape[0],dtype=np.float32)[:,None]+.5)*PIX-n
        t=np.clip((dx*(u-x)+dn*(v-n))/max(1.e-7,(u-x)**2+(v-n)**2),0.,1.)
        dist=np.hypot(dx-t*(u-x),dn-t*(v-n))-r-(s-r)*t
        np.minimum(a,dist,out=a)


def union(a,b,r):
    return np.minimum(a,b)-.25/r*np.maximum(0.,r-np.abs(a-b))**2


def block(grid,x,n,w,d,r,angle=0):
    a,b=np.cos(angle),np.sin(angle)
    i=max(0,int((x-w-d-3-X0)/PIX))
    j=max(0,int((n-w-d-3-N0)/PIX))
    g=grid[j:int((n+w+d+3-N0)/PIX)+1,i:int((x+w+d+3-X0)/PIX)+1]
    dx=X0+(i+np.arange(g.shape[1],dtype=np.float32)+.5)*PIX-x
    dn=N0+(j+np.arange(g.shape[0],dtype=np.float32)[:,None]+.5)*PIX-n
    p=np.abs(dx*a+dn*b)-w*.5+r
    q=np.abs(dn*a-dx*b)-d*.5+r
    sd=np.hypot(np.maximum(p,0.),np.maximum(q,0.))+np.minimum(0.,np.maximum(p,q))-r
    np.minimum(g,sd,out=g)


def upper_field(zones):
    from central_banks import WEST,EAST,sweep
    e=Export(zones/'zone_terrain_river.glb')
    road,forecourt,water=field(),field(),field()
    for s,path in ((-1,WEST),(1,EAST)):
        pts,_=sweep(path)
        route=[]
        for x,n in pts:
            radius=2.98
            if n>594:
                radius-=.73*np.clip((24-abs(x))/10,0.,1.)
            if n<493:
                radius+=.62*np.clip((28-abs(x))/8,0.,1.)
            if 523<n<584:
                # Clear the stair corner and leave a margin at the dam buttresses.
                radius-=.82*np.clip(min((n-550)/13,(584-n)/8),0.,1.)
            route.append((x,n,radius))
        line(road,route)
        # Recesses for the two water gates. The promenade continues into the bridge.
        line(water,[(s*x,n,r) for x,n,r in
             ((25.12,488.42,1.82),(26.79,498.5,1.76),(29.6,505.48,1.77),
              (31.9,508.53,1.78),(35.58,510.94,1.83),(40.58,512.39,2.51))])
        # Sample the real coping so the path follows both banks above the dam.
        wall=e.nodes['岸墙与分色 · '+('1' if s<0 else '4')]
        parts=e.old['meshes'][wall['mesh']]['primitives']
        p=next(p for p in parts if e.old['materials'][p['material']]['name']=='VSeaWall')
        v=e.read(p['attributes']['POSITION'])
        border=[]
        for n in range(594,645,2):
            x=float(v[np.abs(v[:,2]+n)<.005,0].mean())
            border.append((x+s*1.7,n,1.99 if n<599 else 2.14))
        line(water,border)
    # Street doors have real approaches. Pull the listel through the two
    # level landings of the casino instead of painting a diagonal across them.
    line(forecourt,[(-61.,500.7,3.4),(-71.4,500.7,3.53)])
    block(forecourt,-71.,501.,7.85,14.26,2.15)
    line(forecourt,[(-77.4,513.5,2.9),(-94.87,512.26,2.41),(-95.45,508.52,2.33)])
    block(forecourt,-86.76,535.76,6.78,19.09,3.19)
    block(forecourt,-89.54,555.16,9.39,12.68,2.32)
    block(forecourt,-87.37,571.98,16.64,6.41,3.145,np.pi/4)
    line(forecourt,[(-89.95,567.24,2.39),(-86.83,566.2,2.56)])
    # Square the final approach to the book hall door, not its corner.
    line(forecourt,[(65.84,500.93,2.74),(72.28,496.79,2.35),(76.83,495.47,2.71),
                    (80.64,495.03,3.12),(85.64,499.98,2.89)])
    block(forecourt,82.73,497.07,12.69,6.42,2.62,-np.pi/4)
    block(forecourt,93.51,538.63,16.23,13.2,5.43,np.pi/4)
    line(forecourt,[(82.89,568.57,2.75),(89.88,571.12,2.96)])
    block(forecourt,48.,590.28,19.64,9.11,3.05)
    line(forecourt,[(-21.77,599.6,2.76),(-21.77,602.86,2.37)])
    line(forecourt,[(18.06,601.18,2.87),(19.76,609.12,2.49)])
    # Bilinear filtering of signed distances gives clean edges and precise
    # line widths at eye height. Avoid high frequency line textures or decals.
    main=union(road,forecourt,2.52)
    total=union(main,water,1.84)
    # Round the inside corners as well as the outside of each recess.
    for _ in range(3):
        for axis in (0,1):
            a=np.pad(total.swapaxes(0,axis),((7,6),(0,0)),mode='edge')
            acc=np.cumsum(a,axis=0,dtype=np.float64)
            total=((acc[13:]-acc[:-13])/13.).astype(np.float32).swapaxes(0,axis)
    def encode(a):
        return np.rint(np.clip(128.+a*44.,0,255)).astype('u1')
    rgb=np.dstack((encode(total),encode(water),encode(forecourt)))
    def chunk(tag,payload):
        return (struct.pack(">I",len(payload))+tag+payload+
                struct.pack(">I",zlib.crc32(tag+payload)&0xffffffff))
    data=b''.join(b'\0'+row.tobytes() for row in rgb)
    blob=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack(">IIBBBBB",WIDTH,HEIGHT,8,2,0,0,0))
    blob+=chunk(b'IDAT',zlib.compress(data,8))+chunk(b'IEND',b'')
    (zones.parent/'data/upper_walk.png').write_bytes(blob)
