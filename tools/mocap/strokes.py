# sword strokes of a real swordsman (CMU Motion Capture Database, subject 2) -> how hips, chest, knees and feet move under each of our strokes. Blender's Python: strokes.py
import sys;exec(open('/home/user/mocap/clips.py').read().split("if __name__=='__main__' and sys.argv[1]=='survey'")[0]);import json,numpy as np
SRC=dict(h=('02_08',57),r=('02_08',163),v=('02_07',222));W=[.17,.32,.41,.48,.56,.70,.85];LG=7.046
WV=[.18,.35,.43,.49,.56,.72,.87];out={}
for k,(f,pk) in SRC.items():
    P=load(f);O=feat(P,None);a,b=pk-16,pk+20;O=feat(P,np.median(O['hd'][a:b]));n=len(O['H']);r=[]
    for w in (WV if k=='v' else W):
        i=pk+(w-(.49 if k=='v' else .47))*36;g=lambda v:float(np.interp(i,np.arange(n),v))
        r.append([g(O['cy']),-g(O['lx']),g(O['cr']),g(O['py']),max(0,(1.17-g(O['H']))*LG),g(O['fL'][:,2])*LG,g(O['fR'][:,2])*LG,*[g(O['hL'][:,j]) for j in range(3)]])
    r=[[round(x,3) for x in q] for q in r];out[k]=r;print(k);[print(q) for q in r]
p='/home/user/haetae/js/clipdata.js';s=open(p).read();s=s[:s.index('\nwindow.STROKES')] if 'window.STROKES' in s else s;open(p,'w').write(s.rstrip()+'\nwindow.STROKES='+json.dumps(out,separators=(',',':'))+';\n')
