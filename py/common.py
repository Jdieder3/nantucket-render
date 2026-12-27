import bpy,os,sys,math,numpy as np,glob,json
from mathutils import Vector,Matrix,Euler
OUT=os.environ.get('OUT','/tmp/out');HBM=os.environ.get('HBM','')
def bundle():return glob.glob(HBM+'/**/human_base_meshes_bundle.blend',recursive=True)[0]
def clean():
    for c in (bpy.data.objects,bpy.data.meshes,bpy.data.materials,bpy.data.lights,bpy.data.cameras,bpy.data.collections):
        for x in list(c):
            try:c.remove(x)
            except Exception:pass
def bring(names):
    with bpy.data.libraries.load(bundle(),link=False) as (a,b):b.objects=[n for n in a.objects if n in names]
    r={}
    for o in b.objects:
        bpy.context.scene.collection.objects.link(o);r[o.name]=o
    return r
def arr(m):
    v=np.empty(len(m.vertices)*3,np.float32);m.vertices.foreach_get('co',v);n=np.empty(len(m.polygons),np.int32);m.polygons.foreach_get('loop_total',n);l=np.empty(len(m.loops),np.int32);m.loops.foreach_get('vertex_index',l)
    uv=np.zeros((len(m.loops),2),np.float32)
    if m.uv_layers.active:u=np.empty(len(m.loops)*2,np.float32);m.uv_layers.active.data.foreach_get('uv',u);uv=u.reshape(-1,2)
    return v.reshape(-1,3),n,l,uv
def cycles(w,h,spp,pct=100,denoise=True):
    s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=spp;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.01;s.cycles.use_denoising=denoise;s.render.resolution_x=w;s.render.resolution_y=h;s.render.resolution_percentage=pct;s.render.use_persistent_data=True;s.view_settings.view_transform='AgX';return s
def cam(loc,at,lens=50,sensor=36):
    c=bpy.data.cameras.new('cam');c.lens=lens;c.sensor_width=sensor;c.clip_start=.01;o=bpy.data.objects.new('cam',c);bpy.context.scene.collection.objects.link(o);o.location=loc;d=Vector(at)-Vector(loc);o.rotation_euler=d.to_track_quat('-Z','Y').to_euler();bpy.context.scene.camera=o;return o
def area(loc,at,size,power,col=(1,1,1)):
    l=bpy.data.lights.new('a','AREA');l.size=size;l.energy=power;l.color=col;o=bpy.data.objects.new('a',l);bpy.context.scene.collection.objects.link(o);o.location=loc;d=Vector(at)-Vector(loc);o.rotation_euler=d.to_track_quat('-Z','Y').to_euler();return o
def world(col,s=1.):
    w=bpy.data.worlds.new('w');bpy.context.scene.world=w;w.use_nodes=True;b=w.node_tree.nodes['Background'];b.inputs[0].default_value=(*col,1);b.inputs[1].default_value=s;return w
def shot(name):
    s=bpy.context.scene;s.render.filepath=os.path.join(OUT,name);s.render.image_settings.file_format='JPEG' if name.endswith('jpg') else 'PNG';s.render.image_settings.quality=92;bpy.ops.render.render(write_still=True)
