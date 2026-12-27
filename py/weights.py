import sys,os;sys.path.insert(0,'py');from common import *
clean();o=bring(['GEO-body_male_realistic'])['GEO-body_male_realistic']
for m in o.modifiers:m.levels=1;m.render_levels=1
bpy.context.view_layer.update();me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));b=bpy.data.objects.new('body',me);bpy.context.scene.collection.objects.link(b);bpy.data.objects.remove(o)
B=[('pelvis',None,(0,0,.90),(0,-.01,1.0)),('spine1','pelvis',(0,-.01,1.0),(0,-.005,1.12)),('spine2','spine1',(0,-.005,1.12),(0,.005,1.26)),('chest','spine2',(0,.005,1.26),(0,.015,1.395)),('neck1','chest',(0,.015,1.395),(0,-.005,1.455)),('neck2','neck1',(0,-.005,1.455),(0,-.02,1.51)),('head','neck2',(0,-.02,1.51),(0,-.03,1.68))]
for s,n in((1,'L'),(-1,'R')):
    S=lambda p:(p[0]*s,p[1],p[2])
    B+=[('clav.'+n,'chest',S((.025,-.03,1.37)),S((.15,.005,1.385))),('uarm.'+n,'clav.'+n,S((.175,.005,1.355)),S((.285,.006,1.095))),('farm.'+n,'uarm.'+n,S((.285,.006,1.095)),S((.363,-.048,.912))),('hand.'+n,'farm.'+n,S((.363,-.048,.912)),S((.40,-.105,.80))),('thigh.'+n,'pelvis',S((.09,0,.88)),S((.115,0,.48))),('shin.'+n,'thigh.'+n,S((.115,0,.48)),S((.125,.02,.08))),('foot.'+n,'shin.'+n,S((.125,.02,.08)),S((.14,-.12,.03)))]
a=bpy.data.armatures.new('a');ao=bpy.data.objects.new('a',a);bpy.context.scene.collection.objects.link(ao);bpy.context.view_layer.objects.active=ao;ao.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
for n,p,h,t in B:
    e=a.edit_bones.new(n);e.head=h;e.tail=t
    if p:e.parent=a.edit_bones[p]
bpy.ops.object.mode_set(mode='OBJECT');b.select_set(True);ao.select_set(True);bpy.context.view_layer.objects.active=ao;print(bpy.ops.object.parent_set(type='ARMATURE_AUTO'))
N=[g.name for g in b.vertex_groups];W=np.zeros((len(me.vertices),len(N)),np.float32)
for v in me.vertices:
    for g in v.groups:W[v.index,g.group]=g.weight
W/=W.sum(1,keepdims=True)+1e-9;print(N,W.shape,'no weight:',(W.sum(1)<.5).sum());np.savez_compressed(OUT+'/weights.npz',W=W.astype(np.float16),names=np.array(N),head=np.array([q[2] for q in B],np.float32),tail=np.array([q[3] for q in B],np.float32),bn=np.array([q[0] for q in B]),par=np.array([q[1] or '' for q in B]))
