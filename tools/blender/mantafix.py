# mantafix.py : in the pip build of Blender (seen on 4.5, 5.1 and 5.3) the gas solver's Python classes come out without their base classes,
# and every bake stops at "'LevelsetGrid' object has no attribute 'setConst'". This writes the family tree back in before a bake. CPython 3.11-3.13, 64 bit
import manta,ctypes
P=ctypes.c_void_p;BASE,BASES,MRO=256,336,344;keep=[]
def put(t,off,o):
    keep.append(o);ctypes.pythonapi.Py_IncRef(ctypes.py_object(o));P.from_address(id(t)+off).value=id(o)
def child(sub,*up):
    t=getattr(manta,sub,None);u=[getattr(manta,b) for b in up if hasattr(manta,b)]
    if not t or not u or len(t.__mro__)>2:return
    put(t,BASE,u[0]);put(t,BASES,(u[0],));put(t,MRO,(t,*u,object));ctypes.pythonapi.PyType_Modified(ctypes.py_object(t))
for g in('RealGrid','IntGrid','VecGrid'):child(g,'GridBase','PbClass')
child('LevelsetGrid','RealGrid','GridBase','PbClass');child('FlagGrid','IntGrid','GridBase','PbClass');child('MACGrid','VecGrid','GridBase','PbClass')
for g in('Grid4Real','Grid4Int','Grid4Vec3','Grid4Vec4'):child(g,'Grid4dBase','PbClass')
for g in('BasicParticleSystem','TurbulenceParticleSystem','VortexParticleSystem'):child(g,'ParticleBase','PbClass')
for g in('PdataReal','PdataInt','PdataVec3'):child(g,'ParticleDataBase','PbClass')
for g in('Box','Sphere','Cylinder','NullShape','Slope'):child(g,'Shape','PbClass')
for g in('GridBase','Grid4dBase','ParticleBase','ParticleDataBase','Shape','Mesh','FluidSolver','Timing','WaveletNoiseField'):child(g,'PbClass')
