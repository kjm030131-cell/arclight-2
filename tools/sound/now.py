from make import *
import glob
def L(n): x=np.fromfile(glob.glob(f'now/{n}_*.f32')[0],np.float32).astype(float); return np.stack([x,x],1)
def q(d,*l): return seq(d,[(L(n),a,g) for n,a,g in l])
N={'step':q(5,*[('step',i*.86,1) for i in range(4)]),'land':q(2.4,('land',0,1)),'beam':q(2.6,*[('bolt',i*.62,1) for i in range(3)]),'mg':q(2.4,*[('gat',i*.1,.8) for i in range(12)]),'rail':q(3,('railG',0,1)),'chg':q(4.4,('chargeUp',0,.6),('lance',1.7,1)),'msl':q(2,('missile',0,1)),'boot':q(8,('boot1',0,1),('boot2',2,.8),('boot4',4.2,1),('boot3',5.2,.7)),'sabOn':q(3,('saberOn',0,1)),'sabSw':q(4,('gaff',.3,1),('talon',1.4,1),('gaff',2.5,1)),'sabHit':q(3,('cut',0,1)),'boom':q(4.5,('bigboom',0,1)),'jet':q(3,('dash',0,1),('jetOn',1.2,1)),'servo':q(3,('servoUp',0,1),('joint',.9,1),('servoUp',1.7,1)),'hit':q(3,('hullhit',0,1),('hullhit',1.1,1)),'ui':q(3.4,('switch',.1,1),('switch',.6,1),('switch',1.1,1),('ready',1.9,1),('ready',2.7,1))}
for k,x in N.items(): write(k+'0',x)
