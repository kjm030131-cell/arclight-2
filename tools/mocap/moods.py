# moods.py : what a machine does when something happens to it: runs into a wall, comes down hard, is blown back two steps, sets itself behind the shield, gets its breath, looks round when it is over, puts in a magazine.
# Keyed by hand on the same Blender rig as acts.py. What every machine may do goes to js/mooddata.js; what only one of them does goes into that machine's own folder, js/mech/<id>/acts.js, and is used instead
# Blender's Python: moods.py <repo>/js [preview dir]
import sys,os,json,base64,numpy as np
JS=sys.argv[1];PRE=sys.argv[2] if len(sys.argv)>2 else None;sys.argv=[sys.argv[0]]
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import acts
from acts import keyed,solve,warp,PARTS,LEG
K=dict
REST=K(pel=(0,0,0),chest=(-.03,0,0),head=(0,0,0),tL=0,tR=0,hL=(-.55,-3.3,-.9),hR=(.55,-3.2,-1.2),kL=(-.1,0,-1),kR=(.1,0,-1))
def rest(z=0,x=0):return K(REST,hip=(x,8.1,z),fL=(x-1.5,0,z-.25),fR=(x+1.5,0,z+.25))
ALL={
 # its own speed carries it into something that does not give: arms up, the shoulder takes it, one long step back, it shakes its head clear
 'crash':(26,[(0,{}),(.10,K(hip=(0,7.7,-.5),pel=(-.12,0,0),chest=(-.15,.05,0),head=(.25,0,0),hL=(-.9,-.8,-3.1),hR=(.9,-.9,-3.1))),(.28,K(hip=(0,7.4,-.6),pel=(.02,.05,0),chest=(.12,.05,.05),head=(-.30,.1,.1),hL=(-1.3,-.2,-2.6),hR=(1.2,-.3,-2.6))),
  (.58,K(hip=(0,7.0,1.2),pel=(.14,.10,0),chest=(.20,.08,0),head=(-.05,0,0),fR=(1.7,.7,1.8),tR=.2,hL=(-2.0,-1.6,-1.6),hR=(1.9,-1.9,-1.3))),(.88,K(hip=(0,6.45,2.2),pel=(-.06,-.14,0),chest=(-.24,-.10,0),head=(.02,0,0),fR=(1.8,0,3.4),tR=0,hL=(-1.4,-2.8,-1.5),hR=(1.4,-2.8,-1.3))),
  (1.25,K(hip=(0,6.7,2.15),chest=(-.20,-.05,0),head=(-.05,.38,.05))),(1.50,K(hip=(0,6.95,2.15),chest=(-.16,0,0),head=(-.02,-.34,-.05))),(1.85,K(hip=(0,7.6,2.2),pel=(-.05,-.04,0),chest=(-.08,0,0),head=(0,0,0),fL=(-1.5,.4,1.0),hL=(-.8,-3.1,-1.1),hR=(.9,-3.1,-1.2))),(2.25,rest(2.3))]),
 # down from a height: one foot, the other knee and a fist take it. A moment there, then the legs bring it up
 'land':(24,[(0,K(hip=(0,7.5,0),pel=(-.10,0,0),hL=(-1.6,-2.8,-.2),hR=(1.6,-2.8,-.4))),(.13,K(hip=(0,5.1,.1),pel=(-.28,.05,0),chest=(-.34,0,0),head=(.35,0,0),fL=(-2.0,0,-1.5),fR=(1.7,.25,1.7),tR=-.6,hL=(-2.7,-2.1,.9),hR=(.6,-2.9,-2.4))),
  (.30,K(hip=(0,3.35,.2),pel=(-.50,.12,0),chest=(-.68,.08,0),head=(.62,-.05,0),fL=(-2.1,0,-2.1),fR=(1.8,.62,3.1),tR=-1.15,kL=(-.4,.1,-1),kR=(.3,-.7,-.9),hL=(-3.0,-1.7,1.5),hR=(.2,-2.3,-3.3))),(.50,K(hip=(0,3.55,.2),chest=(-.64,.08,0))),(.85,K(hip=(0,3.5,.2),head=(.72,.05,0))),
  (1.30,K(hip=(0,5.4,.2),pel=(-.28,.06,0),chest=(-.28,.03,0),head=(.30,0,0),fR=(1.7,.5,2.5),tR=-.75,kR=(.15,-.1,-1),hL=(-1.5,-2.8,-.5),hR=(.9,-2.9,-1.7))),(1.68,K(hip=(0,7.1,0),pel=(-.10,0,0),chest=(-.10,0,0),head=(.06,0,0),fL=(-1.6,0,-1.3),fR=(1.55,.5,.9),tR=-.15)),(1.95,K(hip=(0,7.9,-.5),fR=(1.5,0,-.3),tR=0)),(2.2,K(fL=(-1.5,.25,-1.1))),(2.45,rest(-.7))]),
 # a charge goes off against it: lifted off its heels, two long steps back, the second one deep
 'blast':(28,[(0,{}),(.11,K(hip=(0,7.55,.8),pel=(.22,0,0),chest=(.36,0,.05),head=(-.42,0,0),hL=(-2.6,-1.3,-1.7),hR=(2.5,-1.5,-1.6))),(.36,K(hip=(0,6.95,2.5),pel=(.20,-.10,0),chest=(.24,-.10,.04),head=(-.10,0,0),fR=(1.9,.95,2.7),tR=.3)),(.58,K(hip=(0,6.35,3.5),pel=(.02,-.12,-.03),chest=(.02,-.14,-.05),fR=(1.9,0,4.4),tR=0,hL=(-2.4,-1.9,-1.0),hR=(2.3,-1.9,-.8))),
  (.88,K(hip=(0,6.65,4.5),pel=(.04,.05,0),chest=(.06,.06,0),fL=(-1.9,.85,3.5),tL=.25)),(1.14,K(hip=(0,5.55,5.0),pel=(-.20,.16,0),chest=(-.36,.12,0),head=(.12,-.05,0),fL=(-1.95,0,6.1),tL=0,hL=(-1.3,-2.6,-2.2),hR=(1.5,-2.8,-1.7))),(1.55,K(hip=(0,5.75,5.0),chest=(-.32,.10,0),head=(.16,0,0))),
  (2.0,K(hip=(0,7.1,5.1),pel=(-.10,.06,0),chest=(-.12,.04,0),head=(.05,0,0),fL=(-1.6,.45,5.6),hL=(-.9,-3.1,-1.2),hR=(.9,-3.1,-1.3))),(2.35,K(hip=(0,7.9,4.9),fL=(-1.5,0,4.7),fR=(1.5,.2,4.9))),(2.6,rest(4.95))]),
 # behind the shield: left foot well ahead, right one dug in behind, low
 'brace':(10,[(0,{}),(.22,K(hip=(0,7.3,.1),pel=(-.05,-.12,0),fL=(-1.7,.5,-1.2),tL=.1)),(.50,K(hip=(0,6.15,.45),pel=(-.07,-.34,0),fL=(-1.9,0,-2.3),fR=(2.0,0,2.7),yR=-.65,yL=.05,tL=0,tR=0)),(.70,K(hip=(0,6.3,.45)))]),
 # badly hurt and nobody near: it bends, a hand on the knee, the trunk goes up and down with the pumps, then it straightens
 'spent':(36,[(0,{}),(.75,K(hip=(0,6.9,.15),pel=(-.20,.04,.04),chest=(-.36,.10,.05),head=(-.18,0,0),fL=(-1.8,0,-.7),hL=(.05,-3.2,-1.9),hR=(.7,-3.5,-1.1))),(1.35,K(hip=(0,7.1,.1),chest=(-.28,.09,.04),head=(-.12,0,0))),(1.95,K(hip=(0,6.85,.15),chest=(-.38,.10,.05),head=(-.20,.05,0))),(2.55,K(hip=(0,7.1,.1),chest=(-.28,.08,.03),head=(-.05,.0,0))),
  (3.1,K(hip=(0,7.0,.1),chest=(-.30,.06,.02),head=(.10,0,0))),(3.75,K(hip=(0,7.9,0),pel=(-.03,0,0),chest=(.02,0,0),head=(.06,0,0),hL=(-.7,-3.3,-.8),hR=(.6,-3.3,-1.1))),(4.2,rest())]),
 # over: the gun goes down, it looks to one side and then to the other
 'clear':(34,[(0,{}),(.55,K(hip=(0,8.0,0),pel=(0,.05,0),chest=(-.02,.20,0),head=(0,.55,0),hR=(.6,-3.6,-.8))),(1.30,K(head=(.02,.62,0),chest=(-.02,.24,0))),(2.05,K(pel=(0,-.06,0),chest=(-.02,-.22,0),head=(0,-.62,0))),(2.75,K(chest=(-.01,-.25,0),head=(.03,-.66,0))),(3.35,K(hip=(0,8.15,0),pel=(0,0,0),chest=(.07,0,0),head=(.06,0,0),hL=(-.8,-3.6,-.5),hR=(.7,-3.6,-.7))),(3.9,rest())]),
 # only the left arm is taken from this one: down to the hip for a magazine, over to the gun, a push, and back
 'reload':(24,[(0,{}),(.36,K(chest=(-.03,.06,0),hL=(-.35,-3.35,.75))),(.55,K(hL=(-.30,-3.45,.70))),(.95,K(chest=(-.05,-.12,0),head=(-.16,-.28,0),hL=(1.9,-2.5,-2.3))),(1.10,K(hL=(2.15,-1.85,-2.45))),(1.22,K(hL=(2.15,-2.0,-2.4))),(1.34,K(hL=(2.15,-1.70,-2.5))),(1.55,K(hL=(1.5,-2.3,-2.4),head=(-.05,-.1,0))),(2.0,rest())]),
}
OWN={
 'nightjar':{ # light on its feet even then: one leg bent under it, the other laid out long to the side, fingertips down, the free arm back with the wings
  'land':(24,[(0,K(hip=(0,7.6,0),pel=(-.06,0,0),hL=(-1.8,-2.6,.1),hR=(1.8,-2.6,.1))),(.15,K(hip=(-.3,5.2,.2),pel=(-.20,-.12,.05),chest=(-.28,-.10,0),head=(.30,.15,0),fL=(-1.6,0,-.9),fR=(3.2,0,1.0),hL=(-.8,-3.0,-2.2),hR=(2.5,-2.0,1.0))),
   (.36,K(hip=(-.5,3.75,.3),pel=(-.36,-.26,.10),chest=(-.56,-.20,.02),head=(.60,.34,0),fL=(-1.7,0,-1.4),fR=(4.3,0,1.9),yR=-.45,kL=(-.5,.1,-1),kR=(.5,.35,-1),hL=(-.25,-2.55,-3.1),hR=(2.9,-1.6,1.7))),(.58,K(hip=(-.5,3.95,.3),head=(.62,.25,0))),(.90,K(hip=(-.5,3.9,.3),head=(.66,-.05,0),chest=(-.52,-.10,0))),
   (1.35,K(hip=(-.3,5.9,.1),pel=(-.18,-.10,.04),chest=(-.20,-.05,0),head=(.22,0,0),fR=(3.0,.25,1.0),yR=-.2,kR=(.15,0,-1),kL=(-.15,0,-1),hL=(-1.1,-3.0,-1.5),hR=(1.7,-2.8,-.2))),(1.72,K(hip=(-.1,7.5,-.2),pel=(-.05,0,0),chest=(-.06,0,0),head=(.03,0,0),fR=(1.7,.25,.1),yR=-.06)),(2.0,K(hip=(0,7.95,-.5),fR=(1.5,0,-.25),fL=(-1.5,.2,-1.1))),(2.3,rest(-.5))]),
  # the weight goes over one hip, it looks back over its shoulder, rolls the other one loose and stands
  'clear':(34,[(0,{}),(.60,K(hip=(.30,7.95,0),pel=(0,.12,.06),chest=(.03,.30,-.04),head=(.04,.62,0),fL=(-1.6,0,-.7),hL=(-.9,-3.5,-.4),hR=(.7,-3.5,-.9))),(1.45,K(chest=(.05,.38,-.04),head=(.02,.85,.06))),(2.15,K(pel=(0,-.06,.05),chest=(.06,-.16,.05),head=(.05,-.45,0),hL=(-1.2,-3.1,.5))),(2.85,K(chest=(.10,-.10,-.03),head=(.10,-.10,0),hL=(-1.0,-3.4,.1))),(3.4,K(hip=(.1,8.1,0),pel=(0,0,.02),chest=(.02,0,0),head=(0,0,0),hL=(-.7,-3.4,-.6))),(3.8,rest())]),
  # struck from ahead: the gun shoulder is knocked back, the shield arm comes up by itself, and the eyes are back on the enemy before the feet have found the ground
  'hitF':(20,[(0,{}),(.09,K(hip=(0,7.8,.5),pel=(.12,-.10,0),chest=(.24,-.42,.06),head=(-.30,.16,.08),hL=(-1.7,-2.0,-2.2),hR=(2.0,-2.6,-.4))),(.30,K(hip=(.1,7.1,1.8),pel=(.14,-.22,0),chest=(.18,-.46,.04),head=(.02,.46,0),fR=(1.9,.8,2.3),tR=.25,hL=(-1.2,-1.4,-2.9),hR=(2.3,-2.2,.5))),
   (.52,K(hip=(.1,6.35,2.9),pel=(-.08,-.26,0),chest=(-.22,-.34,0),head=(.20,.52,0),fR=(2.0,0,4.2),yR=-.30,tR=0,hL=(-.6,-1.35,-3.1),hR=(2.0,-2.7,.3))),(.80,K(hip=(.1,6.55,2.85),chest=(-.18,-.32,0))),(1.14,K(hip=(0,7.45,2.8),pel=(-.04,-.10,0),chest=(-.08,-.12,0),head=(.05,.16,0),fL=(-1.5,.4,1.0),tL=-.2,hL=(-.9,-2.6,-1.9),hR=(1.1,-3.0,-.7))),(1.50,rest(2.9))],[[.35,.5],[.90,.25]]),
  # from behind: the chest is thrown out first, arms left behind it, then a long lunge catches the weight and it looks back over the shoulder
  'hitB':(20,[(0,{}),(.10,K(hip=(0,7.85,-.5),pel=(-.14,.05,0),chest=(.16,.08,0),head=(.34,0,0),hL=(-1.6,-2.5,1.4),hR=(1.5,-2.6,1.3))),(.32,K(hip=(0,6.9,-2.0),pel=(-.28,.14,0),chest=(-.24,.16,0),head=(.24,0,0),fL=(-1.8,.8,-2.5),tL=.2,hL=(-2.1,-2.0,-.6),hR=(2.0,-2.4,.2))),
   (.54,K(hip=(-.1,5.95,-3.2),pel=(-.24,.22,0),chest=(-.38,.20,0),head=(.22,.10,0),fL=(-1.9,0,-4.7),tL=0,fR=(1.5,.38,.3),tR=-.62,hL=(-1.5,-2.6,-2.0),hR=(1.9,-2.7,-.7))),(.86,K(hip=(-.1,6.25,-3.2),chest=(-.26,.42,.03),head=(.14,.80,0),hL=(-1.5,-2.7,-1.2))),(1.25,K(hip=(0,7.4,-3.2),pel=(-.08,.06,0),chest=(-.10,.10,0),head=(.03,.12,0),fR=(1.5,.6,-2.2),tR=-.2,hL=(-.9,-3.1,-1.1),hR=(.9,-3.1,-1.1))),(1.6,rest(-3.3))],[[.34,.55],[.90,.25]]),
  # from the left: it folds over the blow, the free arm goes out for balance, one long step across
  'hitL':(20,[(0,{}),(.10,K(hip=(.5,7.8,0),pel=(0,-.10,.12),chest=(-.05,-.24,.32),head=(0,.20,-.30),hL=(-1.0,-2.1,-1.9),hR=(.9,-2.9,-1.4))),(.32,K(hip=(1.9,6.9,.1),pel=(-.05,-.14,.05),chest=(-.12,-.20,.18),head=(.05,.44,-.08),fR=(3.7,.75,.3),hL=(-.6,-2.0,-2.6),hR=(2.9,-1.7,-.3))),
   (.54,K(hip=(3.0,6.1,.1),pel=(-.10,-.02,-.10),chest=(-.18,.06,-.20),head=(.08,.46,.12),fR=(5.1,0,.4),yR=-.25,hL=(-.9,-2.2,-2.6),hR=(2.7,-2.1,-.2))),(.84,K(hip=(3.0,6.35,.1),chest=(-.14,.10,-.14))),(1.2,K(hip=(3.0,7.4,0),pel=(-.04,0,-.02),chest=(-.07,.02,-.04),head=(.02,.10,0),fL=(.2,.4,-.2),hL=(-.8,-3.0,-1.3),hR=(1.1,-3.0,-1.0))),(1.55,rest(0,3.1))],[[.35,.5],[.90,.25]]),
  # a charge: both arms up before the face, thrown back behind them, the arms come down last
  'blast':(28,[(0,{}),(.12,K(hip=(0,7.5,.8),pel=(.16,-.06,0),chest=(.28,-.16,.05),head=(-.46,0,0),hL=(-.1,-.7,-3.0),hR=(.5,-1.2,-2.7))),(.38,K(hip=(0,6.9,2.5),pel=(.18,-.14,0),chest=(.20,-.22,.04),head=(-.30,.10,0),fR=(1.9,.95,2.7),tR=.3,hL=(-.2,-.5,-2.9))),(.60,K(hip=(0,6.2,3.6),pel=(-.02,-.16,-.03),chest=(-.06,-.20,-.05),head=(-.10,.15,0),fR=(1.9,0,4.5),tR=0,hL=(-.5,-1.0,-3.0),hR=(1.6,-2.0,-1.6))),
   (.90,K(hip=(0,6.6,4.5),pel=(.02,.05,0),chest=(.04,.04,0),fL=(-1.9,.85,3.5),tL=.25)),(1.16,K(hip=(0,5.3,5.0),pel=(-.22,.18,0),chest=(-.36,.10,0),head=(.16,-.10,0),fL=(-1.95,0,6.2),yL=.3,tL=0,hL=(-1.4,-2.5,-2.3),hR=(1.9,-2.7,-1.0))),(1.62,K(hip=(0,5.6,5.0),chest=(-.30,.10,0),head=(.30,-.12,0))),
   (2.1,K(hip=(0,7.1,5.1),pel=(-.10,.06,0),chest=(-.12,.04,0),head=(.06,0,0),fL=(-1.6,.45,5.6),hL=(-.9,-3.1,-1.2),hR=(.9,-3.1,-1.3))),(2.45,K(hip=(0,7.9,4.9),fL=(-1.5,0,4.7),fR=(1.5,.2,4.9))),(2.75,rest(4.95))]),
  # the eyes go down to the hip first, the hand follows, brings the pack up to the gun, strikes it home; the eyes are back ahead before the hand is
  'reload':(28,[(0,{}),(.20,K(head=(-.26,.30,0))),(.40,K(chest=(-.04,.08,.03),hL=(-.40,-3.30,.80),head=(-.34,.38,0))),(.58,K(hL=(-.34,-3.48,.72))),(.96,K(chest=(-.06,-.14,0),head=(-.24,-.34,0),hL=(.95,-2.5,-2.6))),(1.12,K(hL=(1.25,-1.85,-2.95))),(1.26,K(hL=(1.25,-2.08,-2.85))),(1.36,K(hL=(1.25,-1.62,-3.0),chest=(-.05,-.17,0))),(1.52,K(hL=(1.15,-1.85,-2.9),head=(-.02,-.06,0))),(1.78,K(hL=(.35,-2.6,-2.35),head=(0,0,0),chest=(-.03,-.04,0))),(2.1,rest())]),
  # nobody asks anything of it. It lifts the free hand, looks at it, closes it finger by finger and opens it again (js/mech/swift/life.js moves the fingers)
  'idleA':(34,[(0,{}),(.45,K(hip=(.10,8.05,0),pel=(0,.03,.02),chest=(-.03,.05,-.01),head=(-.14,.22,0),hL=(-.45,-2.9,-1.8))),(1.00,K(hip=(.16,8.0,0),chest=(-.06,.10,-.02),head=(-.36,.36,.04),hL=(.05,-1.95,-2.55))),(1.9,K(chest=(-.05,.11,-.02),hL=(.08,-1.88,-2.58),head=(-.37,.34,.05))),(2.9,K(chest=(-.06,.10,-.02),hL=(.04,-1.93,-2.55),head=(-.35,.36,.03))),(3.35,K(head=(.02,.05,0),hL=(-.1,-2.2,-2.3))),(4.0,K(hip=(.06,8.07,0),pel=(0,.01,0),chest=(-.03,.02,0),head=(0,0,0),hL=(-.62,-3.15,-1.1))),(4.6,rest())]),
  # the weight goes from one leg to the other; it searches the sky, then follows something down to the horizon on the other side
  'idleB':(40,[(0,{}),(.55,K(hip=(-.28,8.0,0),pel=(0,-.05,-.05),chest=(.03,-.05,.04),head=(.08,-.30,0),fR=(1.65,0,-.35),yR=-.16,hL=(-.72,-3.4,-.6))),(1.15,K(pel=(0,-.08,-.06),chest=(.10,-.20,.03),head=(.34,-.52,-.04))),(2.1,K(chest=(.10,-.22,.03),head=(.38,-.46,-.05))),(2.9,K(hip=(-.10,8.03,0),pel=(0,.02,-.01),chest=(.06,.04,0),head=(.26,.20,0))),(3.6,K(hip=(.28,7.98,0),pel=(0,.08,.05),chest=(.01,.22,-.03),head=(.02,.62,.02),fR=(1.55,0,-.1),yR=-.08,hL=(-.95,-3.35,-.1))),(4.5,K(chest=(.01,.24,-.03),head=(-.03,.66,.02))),(5.1,K(hip=(.10,8.06,0),pel=(0,.02,.01),chest=(-.02,.05,0),head=(0,.10,0),hL=(-.7,-3.3,-.7))),(5.7,rest())]),
  # the shoulders are rolled loose, one after the other, the chest opens, the head goes from side to side once
  'idleC':(38,[(0,{}),(.50,K(hip=(0,7.92,0),pel=(-.02,0,0),chest=(-.10,.10,.03),head=(-.08,-.04,0),hL=(-.85,-3.1,-1.5),hR=(.75,-3.3,-.5))),(1.10,K(hip=(0,8.12,0),pel=(.02,0,0),chest=(.13,.06,.02),head=(.06,-.05,.05),hL=(-1.45,-3.0,.6),hR=(1.2,-3.1,.2))),(1.60,K(hip=(0,8.0,0),chest=(.02,-.12,-.03),head=(.0,.05,.14),hL=(-.9,-3.4,-.4),hR=(1.0,-3.2,-.9))),(2.20,K(chest=(.03,-.08,-.02),head=(-.02,.06,-.15),hR=(.7,-3.5,-.6))),(2.9,K(hip=(0,8.1,0),pel=(0,0,0),chest=(.01,0,0),head=(.02,0,0),hL=(-.6,-3.4,-.7),hR=(.6,-3.3,-1.0))),(3.5,rest())])},
 'arclight':{ # squares up: a foot set down ahead, the fist closed before its chest, and the head comes up last
  'clear':(32,[(0,{}),(.45,K(hip=(0,7.75,-.1),pel=(-.03,.08,0),chest=(-.08,.10,0),head=(-.16,0,0),fL=(-1.65,.45,-.8),hL=(-.7,-2.6,-2.0),hR=(.8,-3.5,-.6))),(.80,K(hip=(0,7.6,-.35),fL=(-1.75,0,-1.5),hL=(.35,-1.6,-2.6))),(1.15,K(chest=(.08,.06,0),head=(.10,0,0),hL=(.25,-1.3,-2.5))),(1.9,K(chest=(.10,.05,0),head=(.12,0,0))),(2.5,K(hip=(0,7.9,-.2),pel=(0,.02,0),chest=(.02,0,0),head=(.03,0,0),hL=(-.6,-2.9,-1.4),fL=(-1.6,.3,-.8))),(2.9,K(fL=(-1.5,0,-.3))),(3.2,rest())])},
}
def wide(c,by):
    # a machine with plates at its hips: a hand that hangs there hangs further out, a hand that reaches for something does not
    sm=lambda a,b,x:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
    for h,s in(('L',-1),('R',1)):
        O=c['O']['chest'];q=np.einsum('nji,nj->ni',O,c['hands'][h]);x,y,z=q.T.copy();q[:,0]+=s*by*sm(2.3,3.0,-y)*(1-sm(.2,.7,z))*(1-sm(1.5,2.3,-z))*(1-sm(.9,1.6,x*s));c['hands'][h]=np.einsum('nij,nj->ni',O,q)
    return c
WIDE={'nightjar':.42}
def bake(D,by=0):
    C={}
    for k,(n,ks,*hits) in D.items():
        r=solve(wide(keyed(ks),by),1);c=warp(r,np.linspace(0,r['n']-1,n));c['t']=ks[-1][0];C[k]=c
        if hits:c['h']=hits[0] # when something meets the ground, and how hard
    return C
def pack(C):
    o={}
    for k,c in C.items():
        a=[]
        for i in range(c['n']):
            a+=[x/LEG*4000 for x in c['hip'][i]]
            for p in PARTS:
                q=c['q'][p][i];a+=[q.x*30000,q.y*30000,q.z*30000,q.w*30000]
        o[k]=dict(n=c['n'],t=c['t'],**({'h':c['h']} if 'h' in c else {}),d=base64.b64encode(np.clip(np.round(a),-32767,32767).astype('<i2').tobytes()).decode())
    return json.dumps(o,separators=(',',':'))
A=bake(ALL);open(f'{JS}/mooddata.js','w').write('// mooddata.js : what happens to a machine and how its body answers, for every machine that has no answer of its own. Keyed in Blender by tools/mocap/moods.py\nwindow.G.acts.more('+pack(A)+');\n')
for id,D in OWN.items():
    c=bake(D,WIDE.get(id,0));open(f'{JS}/mech/{id.replace("nightjar","swift")}/acts.js','w').write(f'// {id} : answers that belong to this machine alone. Keyed in Blender by tools/mocap/moods.py\nwindow.G.acts.more('+pack(c)+f",'{id}');\n")
    A.update({id+'_'+k:v for k,v in c.items()})
print({k:c['n'] for k,c in A.items()})
if PRE:acts.preview(A,PRE)
