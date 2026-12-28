import json,numpy as np,pack,math
from PIL import Image
C=pack.C; w10=pack.w10; OUT='/home/user/haetae/geo'; T=json.load(open('tiles.json')); X0,X1,Y0,Y1=866,888,392,413
S=128; o=np.zeros(((Y1-Y0)*S,(X1-X0)*S,3),np.uint8); H=np.zeros(((Y1-Y0)*32,(X1-X0)*32),np.uint8); M=np.full(((Y1-Y0)*32,(X1-X0)*32),255,np.uint8)
sea=np.array([20,46,60],np.uint8); o[:]=sea; A=[]
for x,y,n,hm,_,_ in T:
    i=np.asarray(Image.open(f'{OUT}/{x}_{y}.jpg').resize((S,S),Image.BOX)); g=np.asarray(Image.open(f'{OUT}/{x}_{y}.png')); m=np.asarray(Image.fromarray(g[:1024,:1024]).resize((S,S),Image.BOX)).astype(float)/255
    a,b=(x-X0),(y-Y0); o[b*S:b*S+S,a*S:a*S+S]=i*(1-m[...,None])+(sea*.6+i*.4)*m[...,None]
    h=g[1024:1536,:512].astype(float)*64+g[1024:1536,513:1025]/4; H[b*32:b*32+32,a*32:a*32+32]=np.clip(np.sqrt(h.reshape(32,16,32,16).mean((1,3))*30),0,255); M[b*32:b*32+32,a*32:a*32+32]=np.asarray(Image.fromarray(g[:1024,:1024]).resize((32,32),Image.BOX)); A.append((x-X0)+(y-Y0)*32)
Image.fromarray(o).save(f'{OUT}/kr.jpg',quality=82); a=pack.BB; D=np.zeros(H.shape); np.add.at(D,(np.clip(((C-pack.my(a[:,1]))/w10-Y0)*32,0,D.shape[0]-1).astype(int),np.clip(((pack.mx(a[:,0])+C)/w10-X0)*32,0,D.shape[1]-1).astype(int)),a[:,2]*a[:,3]*np.sqrt(np.maximum(a[:,5],3)))
D=np.clip(np.sqrt(D/1.2e6)*255,0,255).astype(np.uint8)
Image.fromarray(np.concatenate([H,M,D])).save(f'{OUT}/kr.png')
import gu
