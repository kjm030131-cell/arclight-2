// one contract played for real by the bot: node con2.js guard|haul|snipe|hunt earth|space lv [diff]
const {execFileSync}=require('child_process');const [,,k,w='earth',lv='1',df='normal']=process.argv;
const K0=JSON.parse(process.env.POS||'null')||(w==='space'?{gx:4012000,gz:4009000,alt:300}:null);
(async()=>{let p=K0;if(!p){const s=await require('./shot.js')({vp:{width:320,height:180},keep:1});p=await s.p.evaluate(()=>{const q=G.saga.QUESTS.find(q=>q.id==='s11').p;return{gx:q.gx,gz:q.gz,alt:300}});await s.done()}
const c={id:'cx',k,w,n:k,where:'시험',text:'',cr:2000,...p,lv:+lv,who:'바르칸',fr:'falcon',km:5};
const sv={done:['m1','m2','m3','m4','m5','s5','s11'],base:w==='space'?'eclipse':'인천국제공항',boost:true,shield:true,track:null,seen:['x'],bases:['인천국제공항','eclipse'],forts:[],con:[c]};
console.log(k,w,lv,execFileSync('node',['sg.js',process.env.JOB||'c',JSON.stringify(sv),'cx','arclight',df],{timeout:110000}).toString().trim().split('\n').pop())})().catch(e=>console.log(k,w,'ERR',String(e.stdout||e).slice(-500)))
