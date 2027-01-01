# gas.py : fire, smoke and dust from Blender's own gas solver (Mantaflow). Blender's Python: gas.py <kind> <out dir> [res]
# each kind is a real simulation; gasatlas.py then looks through the stored volumes and writes the sheets the game plays
import bpy,sys,os,math,random;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import mantafix
kind,out=sys.argv[1],sys.argv[2];res=int(sys.argv[3]) if len(sys.argv)>3 else 96
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;random.seed(7)
K=dict(
 blast=dict(box=(4,4,4.4),z=.2,end=56,beta=1.3,alpha=.1,burn=.55,vort=.35,flame=.9,diss=0),
 burst=dict(box=(4,4,4),z=0,end=40,beta=.5,alpha=0,burn=1.1,vort=.5,flame=.7,diss=30),
 dust=dict(box=(6,6,2.6),z=-.95,end=56,beta=.3,alpha=.06,burn=.5,vort=.35,flame=0,diss=90),
 plume=dict(box=(2.6,2.6,5.2),z=.4,end=120,beta=1.1,alpha=-.05,burn=.9,vort=.3,flame=.6,diss=0),
)[kind]
S.frame_start=1;S.frame_end=K['end'];S.render.fps=30
bpy.ops.mesh.primitive_cube_add(size=1,location=(0,0,K['z']+(K['box'][2]/2 if kind in('dust','plume') else 0)));D=bpy.context.object;D.scale=K['box'];bpy.ops.object.transform_apply(scale=True,location=False)
m=D.modifiers.new('f','FLUID');m.fluid_type='DOMAIN';d=m.domain_settings;d.domain_type='GAS';d.resolution_max=res;d.cache_directory=out;d.cache_type='ALL';d.cache_data_format='UNI'
d.cache_frame_start=1;d.cache_frame_end=K['end'];d.alpha=K['alpha'];d.beta=K['beta'];d.vorticity=K['vort'];d.burning_rate=K['burn'];d.flame_smoke=K['flame'];d.flame_vorticity=.6;d.flame_max_temp=2.2;d.flame_ignition=1.2;d.use_adaptive_domain=False;d.time_scale=1.0;d.use_adaptive_timesteps=True;d.cfl_condition=4
for f in('use_collision_border_front','use_collision_border_back','use_collision_border_left','use_collision_border_right','use_collision_border_top','use_collision_border_bottom'):setattr(d,f,kind=='dust' and f.endswith('bottom'))
if kind!='plume':d.use_noise=True;d.noise_scale=2;d.noise_strength=1.1;d.noise_pos_scale=2.4
if K['diss']:d.use_dissolve_smoke=True;d.dissolve_speed=K['diss'];d.use_dissolve_smoke_log=True
def flow(ob,ty,dens,temp,fuel,vel,off,on=1,rnd=0.,dirv=(0,0,0)):
    m=ob.modifiers.new('f','FLUID');m.fluid_type='FLOW';f=m.flow_settings;f.flow_type=ty;f.flow_behavior='INFLOW';f.density=dens;f.temperature=temp;f.fuel_amount=fuel;f.use_initial_velocity=True;f.velocity_normal=vel;f.velocity_random=rnd;f.velocity_coord=dirv;f.surface_distance=.6;f.volume_density=1
    f.use_inflow=True;f.keyframe_insert('use_inflow',frame=on)
    if off:f.use_inflow=False;f.keyframe_insert('use_inflow',frame=off)
def blob(r,p,sub=3,amp=.35):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub,radius=r,location=p);o=bpy.context.object
    from mathutils import noise,Vector
    q=random.random()*50
    for v in o.data.vertices:v.co*=1+amp*noise.noise(v.co/r*1.7+Vector((q,0,0)))
    return o
if kind=='blast':
    flow(blob(.42,(0,0,-.5)),'BOTH',1,2.2,1.4,6,5,rnd=3.5)
    for i in range(16): # jets thrown all round, more of them upward
        a=i*2.4;e=math.asin(max(-.55,min(.97,-.45+1.4*(i+.5)/16)));v=(math.cos(a)*math.cos(e),math.sin(a)*math.cos(e),math.sin(e));flow(blob(random.uniform(.11,.2),[x*.45+(0,0,-.5)[j] for j,x in enumerate(v)],2),'BOTH',1,2.,1.3,1.5,4+i%4,rnd=1.5,dirv=tuple(x*random.uniform(6,10) for x in v))
if kind=='burst':
    flow(blob(.2,(0,0,0)),'BOTH',.8,2.,1.1,7,4,rnd=4.)
    for i in range(12):
        a=i*2.4;e=math.asin(1-2*(i+.5)/12);v=(math.cos(a)*math.cos(e),math.sin(a)*math.cos(e),math.sin(e));flow(blob(.09,[x*.3 for x in v],2),'BOTH',.7,1.9,1.,1,3+i%2,dirv=tuple(x*random.uniform(7,13) for x in v))
if kind=='dust':
    for i in range(34): # earth thrown out low and all ways, some of it up the middle
        a=i*2.4;r=.62*math.sqrt((i+.5)/34);k=random.uniform(.5,1);flow(blob(random.uniform(.14,.26),(math.cos(a)*r,math.sin(a)*r,K['z']+.18),2),'SMOKE',1,random.uniform(.4,1.6),0,.6,4+i%6,rnd=.9,dirv=(math.cos(a)*k*(2+9*r),math.sin(a)*k*(2+9*r),random.uniform(1.,2.6)+(1-r)*3.2*k))
if kind=='plume':
    flow(blob(.36,(0,0,K['z']+.35)),'BOTH',1,2.,1.1,.4,0,rnd=1.)
    for i in range(4):flow(blob(.16,(math.cos(i*1.7)*.34,math.sin(i*1.7)*.34,K['z']+.25),2),'BOTH',1,2.,1.2,.5,0,rnd=1.)
for o in S.objects:
    if o is not D:o.hide_render=True
bpy.context.view_layer.objects.active=D;D.select_set(True);bpy.context.view_layer.update();print('bake',bpy.ops.fluid.bake_all());print(sum(len(f) for _,_,f in os.walk(out)),'files')
