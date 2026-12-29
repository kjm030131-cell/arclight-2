from PIL import Image,ImageDraw,ImageFont
P='/tmp/ptd/package/dist/public/static/Pretendard-';b=ImageFont.truetype(P+'Bold.otf',38);s=ImageFont.truetype(P+'Medium.otf',22)
L=[('g10','얼굴 4','얼굴 2 느낌, 등줄기 센서와 뒤로 눕힌 판'),('g11','얼굴 5','머리 위 조준 장비, 뒤쪽 안테나'),('g12','얼굴 6','크고 어두운 통유리 바이저'),('n3','얼굴 7','지금 게임 머리를 키운 것')]
W=500;o=Image.new('RGB',(W*4+50,1560),(24,27,31));d=ImageDraw.Draw(o)
for i,(f,n,t) in enumerate(L):
    a=Image.open(f'/tmp/{f}.jpg');x=10+i*(W+10);d.text((x+6,12),n,font=b,fill=(240,240,240));d.text((x+6,62),t,font=s,fill=(165,172,180))
    o.paste(a.crop((1920,130,2400,700)).resize((W,594)),(x,100));o.paste(a.crop((0,80,740,1320)).resize((W,838)),(x,704))
o.save('/mnt/project-files/haetae-game/design/얼굴시안2.jpg',quality=90)
