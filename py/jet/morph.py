"""the base head pushed, pulled and aged until it is Jethroe. all numbers in metres, on the base mesh, symmetric unless it says otherwise"""
import numpy as np
EYE=np.array([.0329,-.1218,1.5737]);ER=.01198;EK=1.13                    # his eyes, and how much larger than anybody's they are
def g(v,c,r):return np.exp(-(((v-np.array(c))/np.array(r))**2).sum(1))
def both(v,c,r):
    c=np.array(c,float);return g(v,c,r),g(v,c*np.array([-1,1,1]),r)
def push(v,c,r,d):
    a,b=both(v,c,r);d=np.array(d,float);return v+a[:,None]*d+b[:,None]*d*np.array([-1,1,1])
def push1(v,c,r,d):return v+g(v,c,r)[:,None]*np.array(d,float)
def grow(v,c,r,s):
    """scale a region about its own middle"""
    c=np.array(c,float);s=np.array(s,float)
    if abs(c[0])<1e-6:return v+(v-c)*(s-1)*g(v,c,r)[:,None]
    a,b=both(v,c,r);c2=c*np.array([-1,1,1]);return v+(v-c)*(s-1)*a[:,None]+(v-c2)*(s-1)*b[:,None]
def ss(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def jethroe1(v):
    """look 1: the realistic one (the caveman)"""
    v=v.astype(np.float64).copy()
    # nose: a proper one. long, a bump on it, round at the end, wide at the sides
    v=grow(v,(0,-.150,1.540),(.026,.030,.024),(1.26,1.0,1.10))
    v=push1(v,(0,-.166,1.538),(.013,.016,.012),(0,-.0070,-.0015));v=push1(v,(0,-.150,1.566),(.010,.014,.012),(0,-.0042,0));v=push(v,(.0155,-.146,1.529),(.008,.012,.008),(.0022,-.001,.0002))
    # brow: heavy, low, a bit of a shelf. temples in
    v=grow(v,EYE,(.021,.022,.0155),(EK,EK,EK));v=push(v,(.027,-.140,1.5965),(.020,.018,.0085),(.0005,-.0032,-.0002));v=push1(v,(0,-.142,1.593),(.012,.016,.010),(0,-.0020,-.0004));v=push(v,(.066,-.095,1.612),(.016,.030,.024),(-.0030,0,0))
    # cheekbones, hollows, jaw, chin
    v=push(v,(.056,-.108,1.548),(.018,.026,.014),(.0042,-.0040,.0005));v=push(v,(.040,-.128,1.536),(.017,.018,.013),(.0012,-.0030,.0004));v=push(v,(.060,-.058,1.478),(.022,.036,.026),(.0048,-.001,-.001));v=push1(v,(0,-.142,1.463),(.026,.020,.014),(0,-.0075,-.0040));v=push(v,(.020,-.138,1.462),(.014,.018,.013),(.004,-.003,-.001))
    # ears: out and big
    v=grow(v,(.083,-.040,1.570),(.015,.050,.056),(1.40,1.12,1.14));v=push(v,(.086,-.026,1.572),(.011,.030,.040),(.0045,-.002,0))
    # bags, and the fold beside the nose
    v=push(v,(.031,-.134,1.5545),(.013,.012,.0042),(0,-.0014,-.0004));v=push(v,(.032,-.134,1.5475),(.015,.012,.0030),(0,.0010,0));v=push(v,(.0335,-.138,1.520),(.0055,.014,.016),(.0008,.0022,0));v=push(v,(.043,-.130,1.525),(.010,.014,.016),(.0012,-.0026,.0004))
    # thin lips
    v=push1(v,(0,-.153,1.4950),(.022,.012,.0055),(0,.0024,.0010));v=push1(v,(0,-.154,1.5085),(.020,.012,.0050),(0,.0014,-.0004))
    # the lower lip half as thick: everything under the line of the mouth moves up
    w=np.exp(-(v[:,0]/.030)**4)*ss(1.466,1.486,v[:,2])*(v[:,2]<1.5023)*ss(-.118,-.130,v[:,1]);v[:,2]+=(1.5023-v[:,2])*.34*w
    # neck like a fence post
    k=ss(1.37,1.42,v[:,2])*(1-ss(1.47,1.53,v[:,2]));c=np.stack([0*k,-.018+0*k],1);v[:,:2]+=(v[:,:2]-c)*(k*.13)[:,None]
    return v
def jethroe(v):
    """look 2: a cartoon of him. big soft shapes, nothing heavy over the eyes"""
    v=v.astype(np.float64).copy()
    # nose: wide and round, no bump on it
    v=grow(v,(0,-.150,1.540),(.026,.030,.024),(1.44,1.10,1.14))
    v=push1(v,(0,-.166,1.538),(.015,.016,.014),(0,-.0075,.0010));v=push(v,(.0155,-.146,1.529),(.008,.012,.008),(.0028,-.001,.0002))
    # eyes
    v=grow(v,EYE,(.021,.022,.0155),(EK,EK,EK))
    # brow: the ridge taken down a little, the forehead round
    v=push(v,(.030,-.138,1.600),(.022,.018,.010),(0,.0018,.0008));v=push1(v,(0,-.128,1.640),(.050,.030,.028),(0,-.0020,.0010))
    # cheeks full, jaw wide and square, a chin
    v=push(v,(.050,-.112,1.538),(.020,.026,.018),(.0036,-.0046,.0006));v=push(v,(.060,-.058,1.478),(.022,.036,.026),(.0052,-.001,-.001));v=push1(v,(0,-.142,1.463),(.026,.020,.014),(0,-.0055,-.0028))
    # ears: out and big
    v=grow(v,(.083,-.040,1.570),(.015,.050,.056),(1.40,1.12,1.14));v=push(v,(.086,-.026,1.572),(.011,.030,.040),(.0045,-.002,0))
    # lips a little back so the teeth meet them, the lower one half as thick (the line of the mouth stays where the face expects it)
    v=push1(v,(0,-.153,1.4950),(.022,.012,.0055),(0,.0014,.0006));v=push1(v,(0,-.154,1.5085),(.020,.012,.0050),(0,.0008,-.0002))
    w=np.exp(-(v[:,0]/.030)**4)*ss(1.466,1.486,v[:,2])*(v[:,2]<1.5023)*ss(-.118,-.130,v[:,1]);v[:,2]+=(1.5023-v[:,2])*.34*w
    return v
HP=np.array([0.,-.018,1.462])                                       # where the skull sits on him
HS=1.30;ES=1.34;ED=np.array([.0050,0.,-.0012]);ER0,ER1=.0200,.0640;EPD=.0105;EYS=HS*ES   # look 2: head this much larger than life, each eye that much larger again (about a point just in front of it, so the face stays flat) and moved out a little
LIDUP,LIDDN=1.0,1.0                                                 # and open wide: degrees the upper lid sits higher, the lower one lower
def bighead(v,s=None):
    """everything above the collar larger than life. each eye grows as one piece (ball, lids, corners), the skin round it gives way"""
    v=np.asarray(v,np.float64);o=v.copy();C=[EYE*np.array([sx,1,1]) for sx in(1,-1)];D=[np.linalg.norm(v-c,axis=1) for c in C]
    for j,sx in enumerate((1,-1)):
        w=(1-ss(ER0,ER1,D[j]))*ss(ER0+.003,ER0+.020,D[1-j]);o+=w[:,None]*((ES-1)*(v-C[j]-np.array([0,-EPD,0]))+ED*np.array([sx,1,1]))
    k=ss(1.40,1.475,v[:,2]);return o+(o-HP)*(((HS if s is None else s)-1)*k)[:,None]
