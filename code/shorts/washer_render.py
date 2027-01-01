import sys,math,pickle,subprocess,numpy as np,skia
from render import C,P,grad,stroke,text,poly,surface,BI,SMP,W,H,CX,CY,R
D=pickle.load(open('washer.pkl','rb'));F=D['frames'];EV=D['ev'];B=D['burst'];COL=D['col'];NF=len(F)
rr=lambda a,b,c,d:skia.Rect(a,b,c,d)
def bubble(c,x,y,s,a=255):
    c.drawCircle(x,y,s,P('#ffffff',70*a/255));c.drawCircle(x,y,s,stroke('#ffffff',3,200*a/255));c.drawCircle(x-s*.35,y-s*.35,s*.2,P('#ffffff',235*a/255))
def bg(c):
    c.drawRect(rr(0,0,W,H),grad((0,0),(0,H),['#ffb3cf','#ff8fb8']))
    for y in range(0,1700,120):
        for x in range(-60,W,120):c.drawRoundRect(rr(x+4+(y//120%2)*60,y+4,x+116+(y//120%2)*60,y+116),12,12,P('#ffffff',46))
    c.drawRect(rr(0,1690,W,H),grad((0,1690),(0,H),['#7b5fc4','#4a3590']))
    for i in range(-3,12):c.drawLine(540+(i-4)*150,1690,540+(i-4)*330,H,stroke('#ffffff',3,45))
    c.drawLine(0,1690,W,1690,stroke('#3a2878',8))
def body(c):
    c.drawRoundRect(rr(22,215,1058,1735),60,60,P('#27406e'));c.drawRoundRect(rr(32,225,1048,1725),52,52,grad((0,225),(0,1725),['#ffffff','#dcecfa','#a9c9e6']))
    c.drawRoundRect(rr(60,250,1020,520),36,36,grad((0,250),(0,520),['#3b5c9c','#263e72']));c.drawRoundRect(rr(330,275,750,495),26,26,P('#101a34'))
    for x,q in((150,.6),(250,2.4)):
        c.drawCircle(x,350,38,P('#e9f3fb'));c.drawLine(x,350,x+26*math.cos(q),350+26*math.sin(q),stroke('#263e72',9))
    for i,h in enumerate(('#ff5d6c','#ffc93c','#4cd97b')):c.drawCircle(835+i*62,350,20,P(h))
    c.drawRoundRect(rr(110,425,285,470),14,14,P('#e9f3fb'));c.drawRoundRect(rr(800,425,975,470),14,14,P('#e9f3fb'))
    c.drawRoundRect(rr(90,1640,990,1700),18,18,P('#8fb3d6'));
    for x in(70,930):c.drawRoundRect(rr(x,1722,x+80,1765),10,10,P('#27406e'))
def duck(c,x,y):
    c.drawOval(rr(x-95,y-50,x+85,y+62),P('#ffd02e'));c.drawCircle(x+55,y-75,50,P('#ffd02e'));c.drawPath(poly([(x+95,y-88),(x+148,y-72),(x+95,y-56)]),P('#ff8a2b'));c.drawCircle(x+68,y-88,8,P('#20222c'));c.drawOval(rr(x-60,y-20,x+25,y+32),P('#f5b514'))
def sock(c,x,y,h):
    q=skia.Path();q.moveTo(x,y-90);q.lineTo(x,y);q.quadTo(x+5,y+22,x+62,y+22);c.drawPath(q,stroke(h,50));c.drawLine(x,y-90,x,y-80,stroke('#ffffff',50))
BG=surface(bg);BODY=surface(body)
def door(c,a0=0,sw=360):
    o=rr(CX-R-18,CY-R-18,CX+R+18,CY+R+18);p=lambda h,w:skia.Paint(AntiAlias=True,Color=C(h),Style=skia.Paint.kStroke_Style,StrokeWidth=w)
    for h,w in(('#27406e',46),('#7f9fc4',36),('#dfeefb',22),('#ffffff',7)):c.drawArc(o,a0,sw,False,p(h,w))
g=np.random.default_rng(5);chunks=[(i*360/9,g.uniform(22,34),g.uniform(450,950),g.uniform(-320,320)) for i in range(9)];parts=[]
for e in EV:
    g=np.random.default_rng(e['f']);m=150 if e['last'] else min(40,5+len(e['pts'])//3)
    for i in range(m):
        q=e['pts'][g.integers(len(e['pts']))];a=g.random()*6.283;v=g.uniform(40,800 if e['last'] else 240);parts.append((e['f'],q[0],q[1],v*math.cos(a),v*math.sin(a),g.uniform(7,40 if e['last'] else 17),g.uniform(.5,1.7 if e['last'] else .9)))
def frame(c,f):
    t=f/60;PS,rad,ang,_,n=F[f];le=[e for e in EV if e['f']<=f];b=(f-B)/60 if f>=B else -1;sh=0
    if le:sh=(36 if le[-1]['last'] else 2+10*len(le)/14)*math.exp(-(f-le[-1]['f'])/(11 if le[-1]['last'] else 7))
    hot=min(1,max(0,(n-60)/500));rumble=2.2*hot if b<0 else 0
    c.save();c.drawImage(BG,0,0);c.translate((sh+rumble)*math.sin(f*2.3),(sh+rumble)*.7*math.cos(f*3.1));c.drawImage(BODY,0,0)
    for s in(-1,1):
        x=CX+s*392;y=625;er=50+7*hot
        if b>=0:
            for q in(-1,1):c.drawLine(x-28,y-28*q,x+28,y+28*q,stroke('#1b2c52',14))
        else:
            c.drawCircle(x,y,er,P('#ffffff'));c.drawCircle(x,y,er,stroke('#1b2c52',6));px=x+(1-hot)*17*math.cos(ang)+hot*3*math.sin(t*60);py=y+(1-hot)*17*math.sin(ang);pr=23-9*hot
            c.drawCircle(px,py,pr,P('#1b2c52'));c.drawCircle(px-pr*.35,py-pr*.35,pr*.32,P('#ffffff'));c.drawLine(x-s*44,y-er-12-14*hot,x+s*40,y-er-12+12*hot,stroke('#1b2c52',11))
        c.drawCircle(CX+s*420,735,30,P('#ff7f9f',80+110*hot))
    c.save();cl=skia.Path();cl.addCircle(CX,CY,R+2);c.clipPath(cl,True);c.drawRect(rr(60,580,1020,1540),skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeRadial((CX,CY),460,[C('#22355f'),C('#16244a'),C('#0c1530')],[0,.65,1])))
    c.save();c.translate(CX,CY);c.rotate(math.degrees(ang))
    for ring,m in((130,10),(210,16),(290,22),(370,28)):
        for i in range(m):a=i*6.28318/m;c.drawCircle(ring*math.cos(a),ring*math.sin(a),8,P('#07102a',190))
    for k in range(4):
        c.save();c.rotate(k*90);q=skia.Path();q.moveTo(470,-27);q.lineTo(345,-12);q.quadTo(330,0,345,12);q.lineTo(470,27);q.close();c.drawPath(q,grad((0,-25),(0,25),['#bfe8fb','#62a8d8']));c.drawPath(q,stroke('#27406e',5));c.restore()
    c.restore()
    lv=CY+R-120-210*hot;w=skia.Path();w.moveTo(60,1540);w.lineTo(60,lv)
    for x in range(60,1030,20):w.lineTo(x,lv+13*math.sin(x*.016+t*5)+(x-CX)*.06*math.sin(t*2))
    w.lineTo(1020,1540);w.close();c.drawPath(w,P('#4fc3ff',70));c.restore()
    if b<0:door(c)
    text(c,'4FUNVIDS01',CX,1598,31,'#27406e',ow=0,a=170)
    for cc in range(8):
        for i in np.nonzero(COL[:n]==cc)[0]:
            x,y=PS[i];q=rad[i]*1.06*16/14.6
            if -30<x<W+30 and -30<y<H+30:c.drawImageRect(BI[cc],skia.Rect(x-q,y-q,x+q,y+q),SMP)
    if b<0:c.drawArc(rr(CX-R+45,CY-R+45,CX+R-45,CY+R-45),200,48,False,stroke('#ffffff',17,60))
    for f0,x,y,vx,vy,s,l in parts:
        q=(f-f0)/60
        if 0<=q<l:bubble(c,x+vx*q,y+vy*q-60*q*q,s*(.6+.4*q/l),255*(1-q/l))
    if b>=0:
        for a0,sw,v,w in chunks:
            am=math.radians(a0+sw/2);mx,my=CX+math.cos(am)*(R+18),CY+math.sin(am)*(R+18);c.save();c.translate(math.cos(am)*v*b,math.sin(am)*v*b+700*b*b);c.rotate(w*b,mx,my);door(c,a0,sw);c.restore()
    c.restore();duck(c,175,1835);sock(c,800,1845,'#ff6b6b');sock(c,925,1850,'#45c4b0')
    for i in range(16):
        h=(i*.618)%1;bubble(c,(i*347)%1080+24*math.sin(t*1.5+i),H-((t*(80+90*h)+i*173)%2050),9+20*((i*.37)%1),190)
    if 0<=b<.85:
        s=min(1,b/.1)*(1+.12*math.sin(min(b,.3)*20));al=255*min(1,(.85-b)/.15);c.save();c.translate(CX,CY);c.rotate(-6);c.scale(s,s)
        st=poly([(math.cos(i*math.pi/16)*(390 if i%2==0 else 285),math.sin(i*math.pi/16)*(290 if i%2==0 else 200)) for i in range(32)]);c.drawPath(st,P('#7fe3ff',al));c.drawPath(st,stroke('#2456b8',12,al));text(c,'SPLASH!',0,45,130,'#ffffff','#2456b8',26,al);c.restore()
    pop=1+(.35*math.exp(-b*7) if b>=0 else .16*math.exp(-(f-le[-1]['f'])/5) if le else 0)
    c.save();c.translate(CX,385);c.scale(pop,pop);text(c,f'{n:,}',0,54,156,'#ff9f2e' if b>=0 else '#ffffff',ow=18);c.restore()
    if b>.25:text(c,f"{D['goal']-n} SHORT!!!",CX,560,80,'#ffffff','#d6264f',ow=18)
if __name__=='__main__':
    a,bb=int(sys.argv[1]),int(sys.argv[2]);s=skia.Surface(W,H)
    if len(sys.argv)>4:frame(s.getCanvas(),a);s.makeImageSnapshot().save(sys.argv[3]);sys.exit()
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgba','-s','1080x1920','-r','60','-i','-','-c:v','libx264','-threads','1','-crf','16','-preset','medium','-pix_fmt','yuv420p',sys.argv[3]],stdin=subprocess.PIPE)
    for f in range(a,min(bb,NF)):frame(s.getCanvas(),f);p.stdin.write(s.toarray(colorType=skia.kRGBA_8888_ColorType).tobytes())
    p.stdin.close();p.wait()
