from PIL import Image,ImageDraw,ImageFont
P='/tmp/ptd/package/dist/public/static/Pretendard-';b=ImageFont.truetype(P+'Bold.otf',38);s=ImageFont.truetype(P+'Medium.otf',22)
L=[('g10','방금 크기',''),('z.154','중간','방금보다 14% 작게'),('z.142','작게','방금보다 21% 작게')]
o=Image.new('RGB',(2090,1290),(24,27,31));d=ImageDraw.Draw(o)
for i,(f,n,t) in enumerate(L):
    a=Image.open(f'/tmp/{f}.jpg');x=10+i*(690+0);d.text((x+6,14),n,font=b,fill=(240,240,240));d.text((x+190,26),t,font=s,fill=(165,172,180));o.paste(a.crop((0,80,740,1320)).resize((680,1139)),(x,80))
o=o.crop((0,0,2090,1230));o.save('/mnt/project-files/haetae-game/design/머리크기.jpg',quality=90)
