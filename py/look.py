import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from jet import *;from common import clean
clean();S=setup(arg('w',540),arg('h',960),arg('spp',64));night();d=np.load(DAT+'/%s.npz'%arg('pose','s0'),allow_pickle=True);a=pickle.loads(bytes(d['pose']));M=Man();T=M.pose(a,(d['M'],d['W'],d['T']),d['shirt']);say('posed')
for n in('bike','gloves','legs'):filmgeo(n)
say('bike in');hd=(T['head']@np.append(HP+np.array([0,-.09,.11]),1))[:3];G=np.load(DAT+'/frame.npz')['cam'];e,f,r,u=G[:3],G[3:6],G[6:9],G[9:12];moon=f+.1665*r+.384*u;moon/=np.linalg.norm(moon)
cw=arg('cam','film')
if cw=='film':camera(e,e+f,55.,arg('fst',1.8),float((hd-e)@f)-.03)
else:
    y=math.radians(arg('yaw',28.));ds=arg('dist',.86);p=hd+np.array([math.sin(y)*ds,-math.cos(y)*ds,arg('up',.03)]);at=hd+np.array([0,0,arg('aimz',-.03)]);camera(p,at,arg('fov',34.),arg('fst',3.2),float(np.linalg.norm(p-hd))-.055)
# light: a warm lamp high on his right, the cold moon behind him, the sky, a small light for the eyes
L=arg('light','A');k=arg('key',1.);hx=lambda x,y,z:tuple(hd+x*r+y*(-f)+z*u)
if L=='A':area('key',hx(-1.15,.95,.75),hd,.55,42*k,(1.,.74,.47));area('fill',hx(1.3,1.0,.1),hd,1.4,7,(.42,.56,1.));area('kick',hx(.95,-1.15,.55),hd,.40,34,(1.,.66,.36));area('eye',hx(.12,1.25,.28),hd,.14,1.2,(1.,.92,.82));sun('moon',moon,3.4,(.60,.74,1.),1.2)
if L=='B':area('key',hx(-.75,1.25,.85),hd,.95,48*k,(1.,.80,.58));area('fill',hx(1.5,.6,-.1),hd,1.6,10,(.40,.55,1.));area('kick',hx(-1.1,-1.0,.7),hd,.5,36,(.55,.70,1.));area('eye',hx(.12,1.25,.28),hd,.14,1.2,(1.,.92,.82));sun('moon',moon,5.0,(.60,.74,1.),1.2)
say('lit');snap(arg('name','look'))
