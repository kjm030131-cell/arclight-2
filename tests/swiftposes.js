/* every pose the SWIFT can take, as the place of each piece */
const X=G.models,T=THREE,V=(a=0,b=0,c=0)=>new T.Vector3(a,b,c),r=window.PR||=X.nightjar(),out={},dt=1/30;let t=0;
const inv=new T.Matrix4(),m=new T.Matrix4();
const snap=k=>{r.root.updateMatrixWorld(true);inv.copy(r.root.matrixWorld).invert();const L=[],cn=(o,vis)=>{vis=vis&&o.visible;if(o.userData.gut){let a=o,b='';while(a&&!b){for(const n in r.p)if(r.p[n]===a)b=n;a=a.parent}m.multiplyMatrices(inv,o.matrixWorld);L.push([o.userData.gut[0],o.userData.gut[1],b,m.elements.map(x=>+x.toFixed(4)),vis?1:0])}for(const c of o.children)cn(c,vis)};cn(r.root,true);if(r.shield&&!r.shield.parent)0;out[k]=L;
 out[k].ram=0};
const P=(n,f,at,k)=>{for(let i=0;i<n;i++){t+=dt;r.pose(t,dt,{aim:V(0,0,-1),push:V(),melee:-1,drop:0,crouch:0,calm:1,...f(i,V)});if(at.includes(i))snap(k+i)}};
P(90,i=>({}),[89],'stand');P(70,i=>({calm:0,aim:V(.2,.1,-1).normalize()}),[69],'ready');P(60,i=>({calm:0,aim:V(0,.7,-1).normalize()}),[59],'aimup');P(60,i=>({calm:0,aim:V(0,-.7,-1).normalize()}),[59],'aimdown');P(50,i=>({calm:0,guard:1}),[49],'guard');
P(150,i=>({stride:.5,phase:i*.05}),[30,45,60,75,90,105,120,135],'walk');P(90,i=>({stride:-.4,phase:-i*.05}),[30,50,70,89],'back');P(100,i=>({stride:1,run:1,phase:i*.12}),[50,57,64,71,78,85,92],'run');
P(90,i=>({air:1,thrust:.8,vel:V(0,0,-1),push:V(.2,0,-.6)}),[30,89],'fly');P(60,i=>({air:1,thrust:.3}),[59],'hover');P(60,i=>({slide:1,vel:V(.3,0,-.8),thrust:.6}),[30,59],'slide');P(40,i=>({skid:1-i/40,skv:V(0,0,-1)}),[8,20],'brake');P(40,i=>({crouch:1}),[39],'crouch');P(40,i=>({}),[],'z');
for(let c=0;c<4;c++){for(let i=0;i<=8;i++){P(1,()=>({melee:i/8,cutDir:['h','r','v','s'][c],calm:0}),[0],'cut'+c+'.'+i+'_')}P(20,()=>({}),[],'z')}
P(30,()=>({air:1}),[],'z');for(let i=0;i<=16;i++)P(3,()=>({air:1,morph:i/16,thrust:.4}),[2],'morph'+i+'_');P(30,()=>({air:1,morph:1,cruise:1,thrust:1}),[29],'jet');for(const a of[.3,.6,1]){r.aside=a;P(2,()=>({air:1,morph:1}),[1],'gear'+a+'_')}r.aside=0;P(60,()=>({}),[],'z');
const A=G.acts,N=Object.keys(A.C).filter(k=>k[0]!=='@');for(const k of N){r.acts=r.acts||new A.Act(r);const a=r.acts;a.k=A.C['@'+r.kind+'.'+k]?'@'+r.kind+'.'+k:k;a.w=1;a.out=false;r.act=a;for(let i=0;i<=6;i++){a.u=i/6;P(1,()=>({calm:0}),[0],'act.'+k+'.'+i+'_')}}
r.act=null;return JSON.stringify({poses:out,acts:N,rams:r.rams.map(q=>[q[4],q[5]])})
