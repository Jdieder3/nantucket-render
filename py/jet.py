"""Jethroe in Blender. blender -b --python jet.py -- key=value ..."""
import bpy,os,sys,math,time,ctypes,pickle,subprocess,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.dirname(HERE);sys.path[:0]=[HERE,HERE+'/jet'];OUT=os.environ.get('OUT','/tmp/out');DAT=ROOT+'/data'
if not os.path.exists('/tmp/libhair.so'):subprocess.check_call(['gcc','-O3','-march=native','-ffast-math','-shared','-fPIC','-fopenmp','-o','/tmp/libhair.so',HERE+'/jet/hairc.c','-lm'])
os.environ['JETHAIR']='/tmp/libhair.so';os.environ['JETD']=DAT;os.environ['JETD2']=DAT
from mathutils import Vector,Matrix
from cast import *
A=dict(a.split('=',1) for a in sys.argv[sys.argv.index('--')+1:] if '=' in a) if '--' in sys.argv else {}
def arg(k,d):return type(d)(A[k]) if k in A else d
t00=time.time()
def say(*a):print('[%.0f s]'%(time.time()-t00),*a,flush=True)
def lin(h):return tuple((c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4) for c in(int(h[i:i+2],16)/255 for i in(0,2,4)))
# ---------------------------------------------------------------- materials
class Mat:
    def __init__(s,name):s.m=bpy.data.materials.new(name);s.m.use_nodes=True;s.t=s.m.node_tree;s.t.nodes.clear();s.out=s.t.nodes.new('ShaderNodeOutputMaterial')
    def n(s,ty,inp=None,**pr):
        o=s.t.nodes.new('ShaderNode'+ty)
        for k,v in pr.items():setattr(o,k,v)
        for k,v in (inp or {}).items():s.put(o.inputs[k],v)
        return o
    def put(s,i,v):
        if isinstance(v,bpy.types.NodeSocket):s.t.links.new(v,i)
        elif isinstance(v,(tuple,list)) and len(v)==3 and getattr(i,'type','')=='RGBA':i.default_value=(*v,1)
        else:i.default_value=v
    def attr(s,name,what='Fac'):return s.n('Attribute',attribute_name=name).outputs[what]
    def math(s,op,a,b=0.,c=None,clamp=False):
        o=s.n('Math',operation=op,use_clamp=clamp);s.put(o.inputs[0],a);s.put(o.inputs[1],b)
        if c is not None:s.put(o.inputs[2],c)
        return o.outputs[0]
    def mix(s,f,a,b,mode='MIX'):
        o=s.n('Mix',data_type='RGBA',blend_type=mode);s.put(o.inputs[0],f);s.put(o.inputs[6],a);s.put(o.inputs[7],b);return o.outputs[2]
    def ramp(s,f,st):
        o=s.n('ValToRGB');s.put(o.inputs[0],f);e=o.color_ramp.elements
        while len(e)<len(st):e.new(.5)
        for x,(p,c) in zip(e,st):x.position=p;x.color=(*c,1) if len(c)==3 else c
        return o.outputs[0]
    def noise(s,sc,det=3.,ro=.5,vec=None,out='Fac'):
        o=s.n('TexNoise',{'Scale':sc,'Detail':det,'Roughness':ro})
        s.put(o.inputs['Vector'],vec if vec is not None else s.rest());return o.outputs[out]
    def rest(s):
        if not hasattr(s,'_r'):s._r=s.attr('rest','Vector')
        return s._r
    def bump(s,h,dist,st=1.,nor=None):
        i={'Height':h,'Distance':dist,'Strength':st}
        if nor is not None:i['Normal']=nor
        return s.n('Bump',i).outputs[0]
    def img(s,path,cs='sRGB',uv=None,ext='REPEAT'):
        im=bpy.data.images.load(path,check_existing=True) if isinstance(path,str) else path;im.colorspace_settings.name=cs;o=s.n('TexImage',image=im,interpolation='Linear',extension=ext)
        if uv is not None:s.put(o.inputs[0],uv)
        return o
    def surf(s,x):s.t.links.new(x,s.out.inputs['Surface']);return s.m
    def bsdf(s,**k):
        o=s.n('BsdfPrincipled',subsurface_method=k.pop('sss','RANDOM_WALK_SKIN'))
        for a,v in k.items():s.put(o.inputs[a.replace('_',' ')],v)
        return o.outputs[0]
SSR=(1.0,.33,.16)
def skinmat(tile,deep=0.):
    m=Mat('skin%d'%tile);sc=arg('sss',.0052)
    if tile<2:
        c=m.img(DAT+'/col%d.jpg'%tile).outputs[0];hg=m.img(DAT+'/hg%d.png'%tile,'Non-Color').outputs[0];sp=m.n('SeparateColor');m.put(sp.inputs[0],hg);h=m.math('MULTIPLY',m.math('SUBTRACT',sp.outputs[0],.5),1.6);gr=m.math('MULTIPLY',sp.outputs[2],1.25);nor=m.bump(h,.001,arg('bump',1.0))
    else:
        c=m.attr('col','Color');gr=m.attr('grease');fr=m.n('TexVoronoi',{'Scale':150.,'Randomness':1.});m.put(fr.inputs[0],m.rest());pick=m.math('GREATER_THAN',m.n('SeparateColor',{0:fr.outputs['Color']}).outputs[0],.55);d=m.math('MULTIPLY',m.math('LESS_THAN',fr.outputs['Distance'],m.math('MULTIPLY',m.n('SeparateColor',{0:fr.outputs['Color']}).outputs[1],.26)),pick);c=m.mix(m.math('MULTIPLY',d,m.math('MULTIPLY',m.noise(9.),.75)),c,(.30,.115,.05))
        v=m.n('TexVoronoi',{'Scale':620.,'Randomness':1.},feature='DISTANCE_TO_EDGE');m.put(v.inputs[0],m.rest());nor=m.bump(m.math('ADD',m.math('MULTIPLY',v.outputs['Distance'],.35),m.math('MULTIPLY',m.noise(240.,4.),.5)),.00022,.8)
    g=m.n('Gamma',{'Color':c,'Gamma':arg('skg',1.0)}).outputs[0]
    ro=m.math('SUBTRACT',arg('rough',.52)+(.07 if tile==2 else 0.),m.math('MULTIPLY',gr,.17))
    return m.surf(m.bsdf(Base_Color=g,Subsurface_Weight=1.,Subsurface_Radius=SSR,Subsurface_Scale=m.math('MULTIPLY',m.attr('thin'),sc),Subsurface_IOR=1.4,Subsurface_Anisotropy=.8,Roughness=ro,IOR=1.4,Specular_IOR_Level=.5,Coat_Weight=m.math('MULTIPLY',gr,arg('coat',.16) if tile<2 else .05),Coat_Roughness=.24,Normal=nor,Sheen_Weight=.05,Sheen_Roughness=.4))
def mouthmat():
    m=Mat('mouth');return m.surf(m.bsdf(Base_Color=(.33,.085,.075),Subsurface_Weight=1.,Subsurface_Radius=(1.,.25,.2),Subsurface_Scale=.004,Roughness=.28,Coat_Weight=.6,Coat_Roughness=.08,Normal=m.bump(m.noise(300.,3.),.0004,.6)))
def hairmat(name,c0,c1,c2,rough=.22,rad=.45,rnd_=.0,coat=.0):
    """c0 darkest root colour, c1 middle, c2 sun-bleached end"""
    m=Mat(name);tone=m.math('ADD',m.math('MULTIPLY',m.attr('tone'),.17),m.math('ADD',m.math('MULTIPLY',m.attr('lock'),.16),.5));ic=m.n('HairInfo').outputs['Intercept'];f=m.math('ADD',tone,m.math('MULTIPLY',m.math('SUBTRACT',ic,.45),.42),clamp=True)
    col=m.ramp(f,[(0.,c0),(.5,c1),(1.,c2)]);h=m.n('BsdfHairPrincipled',{'Color':col,'Roughness':rough,'Radial Roughness':rad,'IOR':1.55,'Offset':math.radians(2.5),'Random Roughness':.25,'Coat':coat},model='CHIANG',parametrization='COLOR');return m.surf(h.outputs[0])
def eyemats():
    m=Mat('ball');c=m.attr('col','Color');v=m.n('TexVoronoi',{'Scale':1.}, feature='DISTANCE_TO_EDGE');return m.surf(m.bsdf(Base_Color=c,Subsurface_Weight=.25,Subsurface_Radius=(1.,.4,.25),Subsurface_Scale=.0015,Roughness=.35,Specular_IOR_Level=.3)),cornea()
def cornea():
    m=Mat('cornea');fr=m.n('Fresnel',{'IOR':1.42}).outputs[0];g=m.n('BsdfGlossy',{'Roughness':.015,'Color':(1.,1.,1.)});tr=m.n('BsdfTransparent',{'Color':(1.,1.,1.)});lp=m.n('LightPath').outputs['Is Shadow Ray'];f=m.math('MULTIPLY',fr,m.math('SUBTRACT',1.,lp));x=m.n('MixShader');m.put(x.inputs[0],f);m.put(x.inputs[1],tr.outputs[0]);m.put(x.inputs[2],g.outputs[0]);return m.surf(x.outputs[0])
def toothmat():
    m=Mat('teeth');return m.surf(m.bsdf(Base_Color=m.n('Gamma',{'Color':m.attr('col','Color'),'Gamma':.72}).outputs[0],Subsurface_Weight=.45,Subsurface_Radius=(1.,.7,.45),Subsurface_Scale=.0010,Roughness=.18,Coat_Weight=.7,Coat_Roughness=.05,Normal=m.bump(m.noise(260.,2.),.0003,.35)))
def shirtmat():
    """athletic mesh: tiny holes in a knit, red in front, navy round the sides, white piping, the print"""
    m=Mat('shirt');R=m.rest();s=m.n('SeparateXYZ');m.put(s.inputs[0],R);x,y,z=(s.outputs[k] for k in range(3));ax=m.math('ABSOLUTE',x);red=lin('b0121a');navy=lin('141f45');cream=lin('f3ecd8')
    # side line: a curve from the arm hole to the hem
    side=m.math('ADD',m.math('MULTIPLY',m.math('SUBTRACT',z,1.24),.10),.128);d=m.math('SUBTRACT',ax,side);below=m.math('LESS_THAN',z,1.262);isn=m.math('MAXIMUM',m.math('MULTIPLY',m.math('GREATER_THAN',d,0.),below),m.math('GREATER_THAN',y,.030));c=m.mix(isn,red,navy)
    pipe=m.math('MULTIPLY',m.math('MULTIPLY',m.math('LESS_THAN',m.math('ABSOLUTE',d),.0042),below),m.math('LESS_THAN',y,.03));c=m.mix(pipe,c,cream)
    # the print on the chest
    uv=m.n('CombineXYZ');m.put(uv.inputs[0],m.math('ADD',m.math('DIVIDE',x,.235),.5));m.put(uv.inputs[1],m.math('DIVIDE',m.math('SUBTRACT',z,1.085),.165));im=m.img(DAT+'/print.png',uv=uv.outputs[0],ext='CLIP');front=m.math('LESS_THAN',y,.0);wear=m.math('MULTIPLY',m.math('SUBTRACT',1.,m.math('MULTIPLY',m.math('GREATER_THAN',m.noise(90.,6.,.7),.60),.55)),front);pf=m.math('MULTIPLY',im.outputs[1],wear);c=m.mix(pf,c,im.outputs[0])
    # knit: holes on a hexagon grid laid on the still shirt, thread between
    v=m.n('TexVoronoi',{'Scale':1.,'Randomness':.0},voronoi_dimensions='2D');k=m.n('CombineXYZ');m.put(k.inputs[0],m.math('MULTIPLY',m.attr('gu'),400.));m.put(k.inputs[1],m.math('MULTIPLY',m.attr('gv'),400.));m.put(v.inputs[0],k.outputs[0]);hole=m.math('LESS_THAN',v.outputs['Distance'],.24);hole=m.math('MULTIPLY',hole,m.math('SUBTRACT',1.,pf));c=m.mix(m.math('MULTIPLY',hole,.38),c,(.030,.010,.014))
    w=m.n('TexWave',{'Scale':1.6,'Distortion':.6,'Detail':1.},bands_direction='DIAGONAL');m.put(w.inputs[0],k.outputs[0]);h=m.math('ADD',m.math('MULTIPLY',m.math('MINIMUM',v.outputs['Distance'],.45),1.6),m.math('MULTIPLY',w.outputs[1],.22));nor=m.bump(m.math('ADD',h,m.math('MULTIPLY',pipe,.5)),.0007,.55)
    e=m.attr('edge');rib=m.math('LESS_THAN',e,.0105);c=m.mix(rib,c,lin('8c0c14'));ln=m.math('LESS_THAN',m.math('ABSOLUTE',m.math('SUBTRACT',e,.0135)),.00075);dash=m.math('GREATER_THAN',m.math('FRACT',m.math('MULTIPLY',m.math('ADD',m.math('ADD',x,y),m.math('MULTIPLY',z,1.3)),150.)),.36);c=m.mix(m.math('MULTIPLY',m.math('MULTIPLY',ln,dash),m.math('LESS_THAN',z,1.60)),c,cream)
    dirt=m.math('MULTIPLY',m.math('GREATER_THAN',m.noise(7.,8.,.62),.57),.16);c=m.mix(dirt,c,(.10,.062,.035))
    return m.surf(m.bsdf(sss='RANDOM_WALK',Base_Color=c,Roughness=.78,Sheen_Weight=.35,Sheen_Roughness=.45,Sheen_Tint=(1.,.75,.7),Specular_IOR_Level=.30,Normal=nor))
def filmmat(kind):
    """things that come from the film: painted per corner, made of 'kind'"""
    m=Mat('k%d'%kind);c=m.attr('col','Color');P=m.n('TexCoord').outputs['Object'];no=lambda s,d=4.,r=.5:m.noise(s,d,r,P)
    if kind==23:return m.surf(m.bsdf(Base_Color=(.86,.87,.89),Metallic=1.,Roughness=m.math('ADD',.045,m.math('MULTIPLY',no(18.,6.),.09))))
    if kind in(4,8,20):return m.surf(m.bsdf(Base_Color=m.mix(.30,c,(.80,.80,.82)),Metallic=1.,Roughness=m.math('ADD',.17 if kind!=8 else .13,m.math('MULTIPLY',no(35.,6.,.6),.18)),Normal=m.bump(no(900.,2.),.00005,.4)))
    if kind==12:return m.surf(m.bsdf(Base_Color=m.mix(m.math('MULTIPLY',no(9.,8.,.65),.55),c,(.085,.060,.040)),Roughness=.72,Normal=m.bump(no(420.,4.),.0004,.6)))
    if kind==13:return m.surf(m.bsdf(Base_Color=m.mix(m.math('MULTIPLY',no(40.,6.,.7),.22),c,(.05,.03,.02)),Roughness=m.math('ADD',.36,m.math('MULTIPLY',no(60.,4.),.25)),Sheen_Weight=.1,Normal=m.bump(no(650.,5.,.6),.0006,.8)))
    if kind in(5,25):
        w=m.n('TexWave',{'Scale':190.,'Distortion':.6},bands_direction='DIAGONAL');m.put(w.inputs[0],P);return m.surf(m.bsdf(Base_Color=c,Roughness=.85,Sheen_Weight=.25,Normal=m.bump(w.outputs[1],.0006,.7)))
    if kind==17:
        g=m.n('BsdfGlossy',{'Roughness':.03});t=m.n('BsdfTransparent',{'Color':(.9,.92,.95)});x=m.n('MixShader');m.put(x.inputs[0],m.math('ADD',.05,m.n('Fresnel',{'IOR':1.45}).outputs[0]));m.put(x.inputs[1],t.outputs[0]);m.put(x.inputs[2],g.outputs[0]);return m.surf(x.outputs[0])
    return m.surf(m.bsdf(Base_Color=c,Roughness=m.math('ADD',.24,m.math('MULTIPLY',no(30.,6.,.65),.16)),Coat_Weight=.5,Coat_Roughness=.06,Normal=m.bump(no(300.,3.),.00012,.35)))
def glovemat():
    m=Mat('glove');c=m.attr('col','Color');p=m.attr('part');P=m.n('TexCoord').outputs['Object'];pad=m.math('COMPARE',p,2.,.3);strap=m.math('GREATER_THAN',p,2.6);palm=m.math('COMPARE',p,1.,.3);v=m.n('TexVoronoi',{'Scale':720.,'Randomness':.35});m.put(v.inputs[0],P);wv=m.n('TexWave',{'Scale':260.,'Distortion':.3},bands_direction='DIAGONAL');m.put(wv.inputs[0],P);knit=m.math('MULTIPLY',v.outputs['Distance'],m.math('SUBTRACT',1.,pad));h=m.math('ADD',m.math('MULTIPLY',knit,.8),m.math('ADD',m.math('MULTIPLY',m.noise(480.,4.,.6,P),.35),m.math('MULTIPLY',m.math('MULTIPLY',wv.outputs[1],strap),.8)));dirt=m.math('MULTIPLY',m.math('GREATER_THAN',m.noise(26.,8.,.68,P),.55),.32);c=m.mix(dirt,c,(.10,.060,.034));c=m.mix(m.math('MULTIPLY',m.math('LESS_THAN',v.outputs['Distance'],.22),m.math('MULTIPLY',m.math('SUBTRACT',1.,pad),.35)),c,(.02,.004,.004))
    return m.surf(m.bsdf(sss='BURLEY',Base_Color=c,Roughness=m.math('SUBTRACT',.80,m.math('MULTIPLY',pad,.42)),Sheen_Weight=m.math('MULTIPLY',m.math('SUBTRACT',1.,pad),.30),Sheen_Roughness=.4,Coat_Weight=m.math('MULTIPLY',pad,.25),Coat_Roughness=.2,Normal=m.bump(h,.0007,.9)))
def goldmat():
    m=Mat('cord');P=m.rest();return m.surf(m.bsdf(sss='BURLEY',Base_Color=(.80,.47,.10),Metallic=.75,Roughness=.36,Sheen_Weight=.3,Normal=m.bump(m.noise(900.,3.,.5,P),.0004,.7)))
# ---------------------------------------------------------------- things
def link(o):bpy.context.scene.collection.objects.link(o);return o
def mesh(name,v,f,mats=(),pts=None,uv=None,mi=None,nor=None,tri=None):
    f=np.asarray(f)
    if f.shape[1]==4:
        bad=(f[:,0]==f[:,1])|(f[:,1]==f[:,2])|(f[:,2]==f[:,3])|(f[:,3]==f[:,0])|(f[:,0]==f[:,2])|(f[:,1]==f[:,3])
        if bad.any():
            T=[list(dict.fromkeys(a)) for a in f[bad].tolist()];T=[a for a in T if len(a)==3];tri=np.array(T+([] if tri is None else list(np.asarray(tri).tolist())),np.int32).reshape(-1,3);f=f[~bad]
            if uv is not None:uv=np.asarray(uv).reshape(len(bad),4,2)[~bad].reshape(-1,2);assert not len(T),name
            if mi is not None:mi=mi[~bad]
    else:
        ok=(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2])
        if not ok.all():
            if uv is not None:uv=np.asarray(uv).reshape(len(ok),3,2)[ok].reshape(-1,2)
            if mi is not None:mi=mi[ok]
            f=f[ok]
    m=bpy.data.meshes.new(name);k=f.shape[1];nf=len(f);li=f.astype(np.int32).ravel();ls=np.arange(nf,dtype=np.int32)*k
    if tri is not None and len(tri):li=np.concatenate([li,tri.astype(np.int32).ravel()]);ls=np.concatenate([ls,nf*k+3*np.arange(len(tri),dtype=np.int32)])
    m.vertices.add(len(v));m.vertices.foreach_set('co',np.ascontiguousarray(v,np.float32).ravel());m.loops.add(len(li));m.loops.foreach_set('vertex_index',li);m.polygons.add(len(ls));m.polygons.foreach_set('loop_start',ls)
    if mi is not None:m.polygons.foreach_set('material_index',mi.astype(np.int32))
    for x in mats:m.materials.append(x)
    m.update(calc_edges=True);m.shade_smooth()
    for n,a in (pts or {}).items():
        a=np.ascontiguousarray(a,np.float32)
        if a.ndim==1:m.attributes.new(n,'FLOAT','POINT').data.foreach_set('value',a)
        elif n=='col':q=m.attributes.new(n,'FLOAT_COLOR','POINT');q.data.foreach_set('color',np.hstack([a,np.ones((len(a),1),np.float32)]).ravel())
        else:m.attributes.new(n,'FLOAT_VECTOR','POINT').data.foreach_set('vector',a.ravel())
    if uv is not None:m.uv_layers.new(name='uv').uv.foreach_set('vector',np.ascontiguousarray(uv,np.float32).ravel())
    if m.validate(verbose=False,clean_customdata=False):say(name,'needed repair')
    if nor is not None:m.normals_split_custom_set_from_vertices(nor.tolist())
    return link(bpy.data.objects.new(name,m))
def move(o,v,vel=None):
    m=o.data;m.vertices.foreach_set('co',np.ascontiguousarray(v,np.float32).ravel())
    if vel is not None:
        a=m.attributes.get('velocity') or m.attributes.new('velocity','FLOAT_VECTOR','POINT');a.data.foreach_set('vector',np.ascontiguousarray(vel,np.float32).ravel())
    m.update()
def strands(name,p,rad,mat,tone=None,lock=None,root=1.,tip=.35):
    n,k=p.shape[:2];c=bpy.data.hair_curves.new(name);c.add_curves([k]*n);c.materials.append(mat);o=link(bpy.data.objects.new(name,c));hset(o,p);s=np.linspace(0,1,k)[None];r=np.broadcast_to(np.asarray(rad,np.float32).reshape(-1,1),(n,1))*(root+(tip-root)*np.clip((s-.55)/.45,0,1)**1.3)*np.where(s<.04,.8,1);c.attributes.new('radius','FLOAT','POINT').data.foreach_set('value',np.ascontiguousarray(r,np.float32).ravel())
    for q,a in(('tone',tone),('lock',lock)):c.attributes.new(q,'FLOAT','CURVE').data.foreach_set('value',np.ascontiguousarray(a if a is not None else np.zeros(n),np.float32))
    return o
def hset(o,p,vel=None):
    c=o.data;c.position_data.foreach_set('vector',np.ascontiguousarray(p,np.float32).ravel())
    if vel is not None:
        a=c.attributes.get('velocity') or c.attributes.new('velocity','FLOAT_VECTOR','POINT');a.data.foreach_set('vector',np.ascontiguousarray(vel,np.float32).ravel())
    c.update_tag()
def filmgeo(name):
    d=np.load(DAT+'/%s.npz'%name);t,k,dec=d['t'],d['k'],d['d'];ks=sorted(set(k.tolist()));mats=[filmmat(a) for a in ks];mi=np.searchsorted(ks,k)
    uv=None
    if d['uv'].size:
        uv=d['uv'].astype(np.float32).reshape(-1,2)
        for i in sorted(set(dec[dec>=0].tolist())):
            if not os.path.exists(DAT+'/dec%d.png'%i):continue
            m=Mat('dec%d'%i);u=m.n('UVMap',uv_map='uv').outputs[0];im=m.img(DAT+'/dec%d.png'%i,uv=u,ext='CLIP');mats.append(m.surf(m.bsdf(Base_Color=m.mix(im.outputs[1],m.attr('col','Color'),im.outputs[0]),Roughness=.3,Coat_Weight=.4,Coat_Roughness=.07)));mi=np.where(dec==i,len(mats)-1,mi)
    # every triangle turned the way its corners look
    n=d['n'].astype(np.float32)/127;a=d['v'][t];g=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]);bad=(g*n[t].sum(1)).sum(1)<0
    t=t.copy();t[bad]=t[bad][:,[0,2,1]]
    if uv is not None:uv=uv.reshape(-1,3,2).copy();uv[bad]=uv[bad][:,[0,2,1]];uv=uv.reshape(-1,2)
    o=mesh(name,d['v'],t,mats,dict(col=d['c'].astype(np.float32)/127),uv=uv,mi=mi,nor=n)
    for k_,v_ in(('shadow_terminator_geometry_offset',.35),('shadow_terminator_normal_offset',.0),('shadow_terminator_shading_offset',.30)):
        try:setattr(o,k_,v_)
        except Exception as e:say('no',k_)
    return o
def gloves():
    d=np.load(DAT+'/gloves2.npz');return mesh('gloves',d['v'],d['t'],[glovemat()],dict(col=d['c'],part=d['part']))
def cord(a,b,n=54,k=7,R=.0030,sag=.012):
    """a twisted gold cord from a to b, three strands"""
    t=np.linspace(0,1,n);c=a+(b-a)*t[:,None]+np.stack([0*t,-.0045*np.sin(np.pi*t),-sag*np.sin(np.pi*t)],1);T=np.gradient(c,axis=0);T/=np.linalg.norm(T,axis=1,keepdims=True);U=np.cross(T,(0,1.,0));U/=np.linalg.norm(U,axis=1,keepdims=True);W=np.cross(T,U);V=[];Q=[];L=np.linalg.norm(b-a)
    for s in range(3):
        ph=t*L/.0105*6.2832+s*2.0944;m=c+(U*np.cos(ph)[:,None]+W*np.sin(ph)[:,None])*R*.62;q=np.linspace(0,6.2832,k,endpoint=False);V.append((m[:,None]+R*.70*(U[:,None]*np.cos(q)[None,:,None]+W[:,None]*np.sin(q)[None,:,None])).reshape(-1,3));o=s*n*k;Q.append(np.array([[o+i*k+j,o+(i+1)*k+j,o+(i+1)*k+(j+1)%k,o+i*k+(j+1)%k] for i in range(n-1) for j in range(k)]))
    return np.vstack(V).astype(np.float32),np.vstack(Q)
class Man:
    def __init__(s):
        s.c=c=Cast();z=c.z;say('actor read');s.col=(z['col3'].astype(np.float32)/255)**2.2
        th=np.ones(len(z['b3']),np.float32)
        for k in 'LR':l=c.F3.lid[k];th[l['i']]=np.minimum(th[l['i']],.04+.96*ss(RE+.0045,RE+.0120,l['r']))
        s.mats=[skinmat(0),skinmat(1),skinmat(2),mouthmat()];s.body=mesh('body',z['b3'],z['q3'],s.mats,dict(rest=z['b3'],col=s.col,thin=th,grease=z['gr3'].astype(np.float32)/255*1.25),uv=z['uv3'].reshape(-1,2),mi=z['mi3'])
        bm,cm=eyemats();s.eye=[];
        for sd in 'LR':s.eye.append((mesh('ball'+sd,z['ei'],z['eq'],[bm],dict(col=z['ec'])),mesh('cornea'+sd,z['eo'],z['eoq'],[cm])))
        w,(cq,cc,tq)=c.wet(c.rg.solve({}),dict(ex={}));wm=Mat('wet');wm=wm.surf(wm.bsdf(Base_Color=wm.attr('col','Color'),Subsurface_Weight=.6,Subsurface_Radius=(1.,.35,.25),Subsurface_Scale=.0018,Roughness=.38,Coat_Weight=.35,Coat_Roughness=.12));s.wet=[(mesh('conj%d'%i,e[0],cq,[wm],dict(col=cc)),mesh('tear%d'%i,e[1],tq,[cm])) for i,e in enumerate(w)]
        s.teeth=mesh('teeth',z['tv'],z['tq'],[toothmat()],dict(col=z['tc'],rest=z['tv']))
        sh=np.load(DAT+'/shirt.npz');s.shirt=mesh('shirt',sh['b'],sh['Q'],[shirtmat()],dict(rest=sh['b'],edge=np.minimum(sh['nk'],sh['ar']),gv=sh['gv'],gu=sh['gu']),tri=sh['T']);b=sh['b'];s.pin=[int(np.argmin(np.abs(b[:,0]-x)*1.+np.abs(sh['nk']-.006)*2.+(b[:,1]>-.05)*9.+np.abs(sh['ar']<.02)*9.)) for x in(.042,-.042)];cv,cq=cord(b[s.pin[0]],b[s.pin[1]]);s.cord=mesh('cord',cv,cq,[goldmat()],dict(rest=cv));so=s.shirt.modifiers.new('t','SOLIDIFY');so.thickness=.0011;so.offset=0.;su=s.shirt.modifiers.new('s','SUBSURF');su.levels=su.render_levels=2
        s.hm=None;s.mh=[hairmat('mullet',lin('8f5e16'),lin('dba535'),lin('f8e08a'),.22,.42),hairmat('beard',lin('8a4410'),lin('cf7a1c'),lin('efa94a'),.25,.5),hairmat('tache',lin('8a4410'),lin('cf7a1c'),lin('efa94a'),.25,.5),hairmat('brow',lin('5e300c'),lin('a65e1a'),lin('d6953f'),.26,.5),hairmat('lash',lin('1d0f06'),lin('2d1a0c'),lin('4a2f18'),.2,.4),hairmat('fuzz',lin('c9a574'),lin('e0c79a'),lin('f3e4c4'),.3,.5),hairmat('arm',lin('8a5f2a'),lin('c49a58'),lin('e8cf98'),.25,.45),hairmat('chest',lin('4d2f10'),lin('8f6226'),lin('c39650'),.25,.45)]
    def pose(s,a,G,shirt,d=None,shut=1/120.):
        """a: pose, G: guides (M,W,T), shirt: cloth points. d: the same three a little later, for motion blur"""
        c=s.c
        def places(a,G,sh):
            T,M=c.bones(a);v1=c.skin1(a,M);o=dict(body=c.skin3(a,M),teeth=c.teeth(T,a),shirt=np.asarray(sh,np.float32),hm=c.grow('hm',G[0],T,v1),hw=c.grow('hw',G[1],T,v1),ht=c.grow('ht',G[2],T,v1))
            for n in s.short:o[n]=c.short(n,v1)
            for i,(R,t) in enumerate(c.eyes(T,a['gaze'])):o['i%d'%i]=(c.z['ei']@R.T+t).astype(np.float32);o['o%d'%i]=(c.z['eo']@R.T+t).astype(np.float32)
            o['cord']=cord(o['shirt'][s.pin[0]]+[0,-.004,0],o['shirt'][s.pin[1]]+[0,-.004,0])[0]
            for i,e in enumerate(c.wet(T,a)[0]):o['c%d'%i],o['w%d'%i]=e
            return o,T
        s.short=[n for n in('br','la','fz','ar','ch','lc')]
        if d is None:o,T=places(a,G,shirt);V=dict.fromkeys(o)
        else:o,T=places(a,G,shirt);p,_=places(*d[0]);q,_=places(*d[1]);V={k:(q[k]-p[k])/(2*shut) for k in o}
        s.T=T;move(s.body,o['body'],V['body']);move(s.teeth,o['teeth'],V['teeth']);move(s.shirt,o['shirt'],V['shirt']);move(s.cord,o['cord'],V['cord'])
        for i in(0,1):move(s.eye[i][0],o['i%d'%i],V['i%d'%i]);move(s.eye[i][1],o['o%d'%i],V['o%d'%i])
        for i in(0,1):move(s.wet[i][0],o['c%d'%i],V['c%d'%i]);move(s.wet[i][1],o['w%d'%i],V['w%d'%i])
        if s.hm is None:
            H=c.h;r=lambda h,b:b*(1+.16*h['tone'].clip(-2,2));s.hm={'hm':strands('mullet',o['hm'],r(H['hm'],arg('rm',4.6e-5)),s.mh[0],H['hm']['tone'],H['hm']['lt']),'hw':strands('beard',o['hw'],r(H['hw'],arg('rw',5.4e-5)),s.mh[1],H['hw']['tone'],H['hw']['lt']),'ht':strands('tache',o['ht'],r(H['ht'],5.6e-5),s.mh[2],H['ht']['tone'],H['ht']['lt'])}
            for n,mt in(('br',3),('la',4),('fz',5),('ar',6),('ch',7),('lc',1)):q=c.sh[n];s.hm[n]=strands(n,o[n],q['rad']*arg('r'+n,1.),s.mh[mt],q['tone'],tip=.15)
        else:
            for n in s.hm:hset(s.hm[n],o[n],V[n])
        if d is not None:
            for n in s.hm:hset(s.hm[n],o[n],V[n])
        return T
def area(name,loc,at,size,power,col,sy=None,spread=180.):
    l=bpy.data.lights.new(name,'AREA');l.shape='RECTANGLE' if sy else 'DISK';l.size=size
    if sy:l.size_y=sy
    l.energy=power;l.color=col;l.spread=math.radians(spread);o=link(bpy.data.objects.new(name,l));o.location=loc;o.rotation_euler=(Vector(at)-Vector(loc)).to_track_quat('-Z','Y').to_euler();return o
def sun(name,frm,power,col,ang=1.5):
    l=bpy.data.lights.new(name,'SUN');l.energy=power;l.color=col;l.angle=math.radians(ang);o=link(bpy.data.objects.new(name,l));o.rotation_euler=(-Vector(frm)).to_track_quat('-Z','Y').to_euler();return o
def camera(pos,at,fovy,fst,focus,roll=0.):
    c=bpy.data.cameras.new('cam');c.sensor_fit='VERTICAL';c.sensor_height=36.;c.sensor_width=36.*9/16;c.clip_start=.02;c.clip_end=2000;o=link(bpy.data.objects.new('cam',c));bpy.context.scene.camera=o;aim(o,pos,at,fovy,fst,focus,roll);return o
def aim(o,pos,at,fovy,fst,focus,roll=0.):
    c=o.data;c.angle_y=math.radians(fovy);o.location=pos;o.rotation_euler=((Vector(at)-Vector(pos)).to_track_quat('-Z','Y')@Matrix.Rotation(math.radians(roll),3,'Z').to_quaternion()).to_euler();c.dof.use_dof=fst>0;c.dof.aperture_fstop=max(fst,.1);c.dof.focus_distance=focus;c.dof.aperture_blades=0
def framing(o,face,yaw,pitch,dist,fovy,sx,sy,fst,focus=0.,roll=0.):
    """stand dist away from his face, yaw to his left, and put it at sx,sy of the picture"""
    y,p=math.radians(yaw),math.radians(pitch);d=np.array([math.sin(y)*math.cos(p),-math.cos(y)*math.cos(p),math.sin(p)]);pos=face+d*dist;f=-d;r=np.cross(f,(0,0,1.));r/=np.linalg.norm(r);u=np.cross(r,f);H=2*dist*math.tan(math.radians(fovy)/2);at=face-r*(sx-.5)*H*9/16-u*(.5-sy)*H;aim(o,pos,at,fovy,fst,dist-focus,roll);return pos,at,r,u,f
def night():
    w=bpy.data.worlds.new('night');bpy.context.scene.world=w;w.use_nodes=True;t=w.node_tree;t.nodes.clear();N=lambda k,**p:(lambda o:([setattr(o,a,b) for a,b in p.items()],o)[1])(t.nodes.new('ShaderNode'+k));o=N('OutputWorld');b=N('Background');c=N('TexCoord');x=N('SeparateXYZ');r=N('ValToRGB');t.links.new(c.outputs['Generated'],x.inputs[0]);m=N('Math',operation='MULTIPLY_ADD');m.inputs[1].default_value=.5;m.inputs[2].default_value=.5;t.links.new(x.outputs[2],m.inputs[0]);t.links.new(m.outputs[0],r.inputs[0]);e=r.color_ramp.elements
    for _ in range(3):e.new(.5)
    for q,(p,cl) in zip(e,((0.,(.010,.009,.012)),(.47,(.016,.015,.024)),(.505,(.085,.080,.165)),(.62,(.040,.050,.135)),(1.,(.010,.018,.060)))):q.position=p;q.color=(*cl,1)
    t.links.new(r.outputs[0],b.inputs[0]);b.inputs[1].default_value=arg('sky',1.0);t.links.new(b.outputs[0],o.inputs[0]);return w
def sunset():
    """the sky at the end of the day: fire along the horizon, pink over it, deep blue overhead, warm dark ground"""
    w=bpy.data.worlds.new('sunset');bpy.context.scene.world=w;w.use_nodes=True;t=w.node_tree;t.nodes.clear();N=lambda k,**p:(lambda o:([setattr(o,a,b) for a,b in p.items()],o)[1])(t.nodes.new('ShaderNode'+k));o=N('OutputWorld');b=N('Background');c=N('TexCoord');x=N('SeparateXYZ');r=N('ValToRGB');t.links.new(c.outputs['Generated'],x.inputs[0]);m=N('Math',operation='MULTIPLY_ADD');m.inputs[1].default_value=.5;m.inputs[2].default_value=.5;t.links.new(x.outputs[2],m.inputs[0]);t.links.new(m.outputs[0],r.inputs[0]);e=r.color_ramp.elements
    for _ in range(4):e.new(.5)
    for q,(p,cl) in zip(e,((0.,(.030,.018,.012)),(.47,(.075,.040,.022)),(.503,(1.05,.50,.20)),(.545,(.62,.34,.30)),(.64,(.22,.22,.40)),(1.,(.045,.075,.20)))):q.position=p;q.color=(*cl,1)
    t.links.new(r.outputs[0],b.inputs[0]);b.inputs[1].default_value=arg('sky',1.0);t.links.new(b.outputs[0],o.inputs[0]);return w
def setup(w,h,spp):
    s=bpy.context.scene;s.render.engine='CYCLES';c=s.cycles;c.device='CPU';c.samples=spp;c.use_adaptive_sampling=True;c.adaptive_threshold=arg('thr',.012);c.adaptive_min_samples=min(24,spp);c.use_denoising=arg('dn',1)>0;c.denoiser='OPENIMAGEDENOISE';c.denoising_input_passes='RGB_ALBEDO_NORMAL';c.denoising_prefilter='ACCURATE';c.max_bounces=arg('mb',12);c.diffuse_bounces=3;c.glossy_bounces=arg('gb',8);c.transmission_bounces=arg('tb',10);c.transparent_max_bounces=16;c.sample_clamp_indirect=6.;c.sample_clamp_direct=0.;c.caustics_reflective=False;c.caustics_refractive=False;c.blur_glossy=.5
    s.cycles_curves.shape='RIBBONS' if arg('rib',1) else 'THICK';s.cycles_curves.subdivisions=2;s.render.film_transparent=True;s.render.resolution_x=w;s.render.resolution_y=h;s.render.resolution_percentage=100;s.render.use_persistent_data=False;s.render.fps=30;s.view_settings.view_transform='AgX';s.render.dither_intensity=1.;c.pixel_filter_type='BLACKMAN_HARRIS';c.filter_width=1.35;return s
def snap(name):
    s=bpy.context.scene;i=s.render.image_settings;i.file_format='OPEN_EXR';i.color_mode='RGBA';i.color_depth='16';i.exr_codec=arg('codec','DWAA');s.render.filepath=os.path.join(OUT,name+'.exr');t=time.time();bpy.ops.render.render(write_still=True);say(name,'rendered in %.0f s'%(time.time()-t),'%.2f MB'%(os.path.getsize(os.path.join(OUT,name+'.exr'))/1e6))
