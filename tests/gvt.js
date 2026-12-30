// the governor on its own: fake machines, each with a cost per step. node gvt.js
const S={};global.window={G:{gfx:{v:{dyn:'1',cap:'0'},cut:{}},state:'play',resize(){}}};require(process.env.HOME?'/home/user/haetae/js/gov.js':'');const G=window.G,Z=G.gov;
const run=(name,ms,sec=90)=>{Z.reset();G.dyn=1;let t=0,log=[],l=-1;while(t<sec){const[g,c]=ms(Z.lv,G.dyn,Z.cpu,t);const r=Math.max(g,c,16.6)/1000;Z.step(r,c/1000);t+=r;if(Z.lv+Z.cpu*10!==l){l=Z.lv+Z.cpu*10;log.push(`${t.toFixed(0)}s lv${Z.lv} cpu${Z.cpu} ${(1/r).toFixed(0)}fps`)}}const[g,c]=ms(Z.lv,G.dyn,Z.cpu,t);console.log(name,log.join(' > '),'END',(1000/Math.max(g,c,16.6)).toFixed(0)+'fps')};
const fx=[1,.98,.8,.7,.6,.5,.4];
run('fast',()=>[9,6]);run('gpu90',(l,d)=>[90*d*d*fx[l],8]);run('gpu40',(l,d)=>[40*d*d*fx[l],8]);run('cpu40',(l,d,c)=>[12,c?30:40]);run('busy scene then calm',(l,d,c,t)=>[(t<30?45:12)*d*d*fx[l],8],150);
