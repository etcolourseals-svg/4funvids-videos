import sys,math,pickle,subprocess,numpy as np,skia
import render as K
from render import C,P,grad,stroke,text,poly,surface,star,ropeseg,BI,SMP,RING,W,H,CX,CY,R
from volcano_sim_surf import surf
D=pickle.load(open('volcano.pkl','rb'));F=D['frames'];EV=D['ev'];B=D['burst'];COL=D['col'];NF=len(F)
def blur(c,a,s):return skia.Paint(AntiAlias=True,Color=C(c,a),MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,s))
def palm(c,x,y,h,s,col):
    p=skia.Path();p.moveTo(x,y);p.quadTo(x+s*10,y-h*.5,x+s*70,y-h);c.drawPath(p,stroke(col,24));tx,ty=x+s*70,y-h
    for a in(-2.9,-2.3,-1.57,-.85,-.25,.25,2.9):
        l=150;ex,ey=tx+math.cos(a)*l,ty+math.sin(a)*l*.7+45;q=skia.Path();q.moveTo(tx,ty);q.quadTo(tx+math.cos(a)*l*.6,ty+math.sin(a)*l-28,ex,ey);q.quadTo(tx+math.cos(a)*l*.5,ty+math.sin(a)*l*.6+22,tx,ty);c.drawPath(q,P(col))
def dino(c,x,y,s,d,col,t):
    c.save();c.translate(x,y);c.scale(s*d,s);w=7*math.sin(t*1.6)
    c.drawOval(skia.Rect(-95,-75,85,35),P(col))
    for lx in(-60,-25,30,60):c.drawRoundRect(skia.Rect(lx-13,0,lx+13,95),9,9,P(col))
    q=skia.Path();q.moveTo(60,-30);q.quadTo(125,-70,125+w,-185);c.drawPath(q,stroke(col,34));c.drawOval(skia.Rect(105+w,-218,180+w,-172),P(col));c.drawCircle(145+w,-202,4,P('#ffe9a8'))
    q=skia.Path();q.moveTo(-80,-25);q.quadTo(-150,-10,-205,40+w);q.quadTo(-140,25,-70,20);q.close();c.drawPath(q,P(col));c.restore()
def ptero(c,x,y,s,d,t):
    c.save();c.translate(x,y);c.scale(s*d,s);w=26*math.sin(t*6)
    c.drawPath(poly([(0,0),(-34,-16-w),(-88,-4-w*1.3),(-42,8),(0,12),(42,8),(88,-4-w*1.3),(34,-16-w)]),P('#5b1a3a'));c.drawPath(poly([(6,-6),(52,4),(14,10)]),P('#5b1a3a'));c.drawPath(poly([(14,-4),(-14,-22),(4,2)]),P('#5b1a3a'));c.restore()
def bg(c):
    c.drawRect(skia.Rect(0,0,W,H),grad((0,0),(0,H),['#ff8a3c','#ffb347','#ffd879','#ff9a5a','#c9455a'],[0,.25,.5,.75,1]))
    c.drawCircle(800,330,250,blur('#fff3c0',150,60));c.drawCircle(800,330,120,P('#fff6cf'))
    for x,y,s in((150,210,1.1),(560,120,.8),(980,560,.9),(70,640,.8)):
        for dx,dy,q in((-70,10,42),(-20,-14,58),(45,0,48),(90,16,30)):c.drawCircle(x+dx*s,y+dy*s,q*s,P('#fff0d0',170))
    for col,b,am in(('#e8705a',1330,190),('#b9455a',1480,150)):
        p=skia.Path();p.moveTo(-50,H);p.lineTo(-50,b)
        for i in range(6):p.lineTo(i*230+60,b-am*(1+.35*((i*5)%3-1)));p.lineTo(i*230+175,b+20)
        p.lineTo(W+60,H);p.close();c.drawPath(p,P(col))
    palm(c,40,1740,420,1,'#6d1f45');palm(c,1045,1760,470,-1,'#6d1f45')
    p=skia.Path();p.moveTo(0,H);p.lineTo(0,1735);p.quadTo(280,1660,560,1735);p.quadTo(820,1790,W,1700);p.lineTo(W,H);p.close();c.drawPath(p,P('#7d2748'))
    p=skia.Path();p.moveTo(0,H);p.lineTo(0,1850);p.quadTo(300,1900,600,1850);p.quadTo(860,1800,W,1862);p.lineTo(W,H);p.close();c.drawPath(p,P('#4d1434'))
BG=surface(bg);parts=[]
for e in EV:
    g=np.random.default_rng(e['f']);m=500 if e['last'] else 26+min(60,len(e['pts']))
    for i in range(m):
        a=-1.57+g.normal()*(.9 if e['last'] else .38);v=g.uniform(250,1500 if e['last'] else 850);parts.append((e['f']-2,CX+g.uniform(-120,120),1150,v*math.cos(a),v*math.sin(a),g.uniform(5,14),['#ffdf5a','#ff9a2a','#ff5a24','#fff3b0'][g.integers(4)],g.uniform(.4,1.3 if e['last'] else .8)))
g=np.random.default_rng(5);chunks=[(i*2*math.pi/11,i*2*math.pi/11+g.uniform(.3,.5),g.uniform(450,950),g.uniform(-320,320)) for i in range(11)]
xs=np.arange(CX-460,CX+461,10)
def volcano(c,f,L,n,t):
    c.save();cl=skia.Path();cl.addCircle(CX,CY,R+2);c.clipPath(cl,True)
    c.drawRect(skia.Rect(60,580,1020,1540),grad((0,600),(0,1400),['#1b0b26','#3a1030','#6a1a30']))
    for i in range(24):c.drawCircle(110+(i*379)%860,620+(i*157)%420,1.5+i%3,P('#ffe9c0',110+50*math.sin(t*2+i)))
    hot=min(1,max(0,(n-60)/600));gl=max(0,1-(L-1150)/180)
    c.drawCircle(CX,1170,190+60*gl,blur('#ff7a22',70+120*gl,55))
    dead=f>=B
    lava=[(x,min(surf(x,1250+6*math.sin(x*.05+t*5))[0],surf(x,L)[0])) for x in range(CX-170,CX+171,10)]
    c.drawPath(poly(lava+[(CX+170,1330),(CX-170,1330)]),grad((0,1130),(0,1300),['#fff08a','#ffb02e','#ff5a1f']));c.drawPath(poly(lava,False),stroke('#fff6b8',7))
    # front of cone
    out=[(x,surf(x,9999)[0]) for x in xs];shp=poly([(CX-460,1560)]+[(float(x),y) for x,y in out]+[(CX+460,1560)])
    mix=lambda a,b:'#%02x%02x%02x'%tuple(int(int(a[i:i+2],16)*(1-hot)+int(b[i:i+2],16)*hot) for i in(1,3,5))
    c.drawPath(shp,grad((0,1160),(0,1520),[mix('#a8674f','#f0553a'),mix('#6f3b3c','#a82a30')]));c.drawPath(shp,stroke('#2b0f1e',6))
    for s in(-1,1):
        for dx,l in((188,70),(262,48)):
            q=skia.Path();y=1170+.55*(dx-170);q.moveTo(CX+s*dx,y+2);q.lineTo(CX+s*(dx+6),y+l+20*gl);c.drawPath(q,stroke('#ff8a2a',22));c.drawPath(q,stroke('#ffd65a',9))
    ey=1368
    for s in(-1,1):
        ex=CX+s*92;er=36+9*hot
        if dead:
            for q in(-1,1):c.drawLine(ex-24,ey-24*q,ex+24,ey+24*q,stroke('#2b0f1e',12));continue
        else:
            c.drawCircle(ex,ey,er,P('#ffffff'));c.drawCircle(ex,ey,er,stroke('#2b0f1e',5));pr=17-6*hot;jx=hot*3*math.sin(t*59)
            c.drawCircle(ex-s*6*(1-hot)+jx,ey-6-6*gl,pr,P('#2b0f1e'));c.drawCircle(ex-s*6*(1-hot)+jx-4,ey-11-6*gl,pr*.33,P('#ffffff'))
            tl=20*(1-2*hot);c.drawLine(ex-s*42,ey-er-4+tl,ex+s*38,ey-er-4-tl*.4,stroke('#2b0f1e',10))
        c.drawCircle(CX+s*165,1415,26+12*hot,blur('#ff8a7a',90+110*hot,8))
    if dead:c.drawOval(skia.Rect(CX-26,1424,CX+26,1470),P('#2b0f1e'))
    elif gl>.35:c.drawOval(skia.Rect(CX-30-14*hot,1418,CX+30+14*hot,1452+24*hot),P('#2b0f1e'));
    elif hot<.4:
        q=skia.Path();q.moveTo(CX-36,1440);q.quadTo(CX,1418,CX+36,1440);c.drawPath(q,stroke('#2b0f1e',9))
    else:
        q=skia.Path();q.moveTo(CX-44,1438)
        for i in range(1,9):q.lineTo(CX-44+i*11,1438+(9 if i%2 else -7))
        c.drawPath(q,stroke('#2b0f1e',8))
    c.drawCircle(CX,CY,R,stroke('#14040c',16,110));c.restore()
def frame(c,f):
    t=f/60;PS,rad,L,_,n=F[f];le=[e for e in EV if e['f']<=f];sh=0;b=(f-B)/60 if f>=B else -1
    if le:q=f-le[-1]['f'];sh=(38 if le[-1]['last'] else 3+9*len(le)/14)*math.exp(-q/(10 if le[-1]['last'] else 5))
    c.save();c.drawImage(BG,0,0)
    for i in range(4):
        d=1 if i%2 else -1;ptero(c,((i*371+d*(70+20*i)*t)%1400)-160,[250,600,130,480][i]+16*math.sin(t*1.4+i),[.9,.6,.7,.5][i],d,t+i)
    dino(c,(215+6*t),1712,.72,1,'#5f1b3d',t);dino(c,(905-6*t),1752,.55,-1,'#5f1b3d',t+1)
    for i in range(34):
        y=H-((t*(80+70*((i*.618)%1))+i*131)%2000);c.drawCircle((i*347)%1080+22*math.sin(t*1.7+i),y,2.5+3*((i*.37)%1),P('#fff0a0',190))
    c.translate(sh*math.sin(f*2.9),sh*math.cos(f*3.7))
    if b>=0:z=1+.13*(1-math.exp(-b*5));c.translate(CX,CY);c.scale(z,z);c.translate(-CX,-CY)
    volcano(c,f,L,n,t)
    if b<0:c.drawImage(RING,CX-520,CY-520)
    text(c,'4FUNVIDS01',CX,1592,31,'#fff2dc',ow=0,a=170)
    for cc in range(8):
        for i in np.nonzero(COL[:n]==cc)[0]:
            x,y=PS[i];q=rad[i]*1.06*16/14.6
            if -30<x<W+30 and -30<y<H+30:c.drawImageRect(BI[cc],skia.Rect(x-q,y-q,x+q,y+q),SMP)
    for f0,x,y,vx,vy,s,col,l in parts:
        q=(f-f0)/60
        if 0<=q<l:
            X,Y=x+vx*q,y+vy*q+750*q*q
            if b>=0 or (X-CX)**2+(Y-CY)**2<(R-8)**2:c.drawCircle(X,Y,s*(1-.6*q/l),P(col,255*(1-q/l)))
    if b>=0:
        for a0,a1,v,w in chunks:
            am=(a0+a1)/2;c.save();c.translate(CX+math.cos(am)*(R+15+v*b),CY+math.sin(am)*(R+15+v*b)+700*b*b);c.rotate(w*b);c.translate(-math.cos(am)*(R+15),-math.sin(am)*(R+15));ropeseg(c,a0,a1,R+15);c.restore()
    c.restore()
    if 0<=b<.85:
        s=min(1,b/.1)*(1+.12*math.sin(min(b,.3)*20));al=255*min(1,(.85-b)/.15);c.save();c.translate(CX,CY-60);c.rotate(-6);c.scale(s,s)
        st=poly([(math.cos(i*math.pi/16)*(400 if i%2==0 else 290),math.sin(i*math.pi/16)*(290 if i%2==0 else 200)) for i in range(32)]);c.drawPath(st,P('#ffe15a',al));c.drawPath(st,stroke('#d8401f',12,al));text(c,'KABOOM!',0,45,124,'#ffffff','#d8401f',26,al);c.restore()
    pop=1+(.35*math.exp(-b*7) if b>=0 else .16*math.exp(-(f-le[-1]['f'])/5) if le else 0)
    c.save();c.translate(CX,380);c.scale(pop,pop);text(c,f'{n:,}',0,54,156,'#5dff7a' if b>=0 else '#ffffff',ow=18);c.restore()
    if b>.25:text(c,f"{D['goal']:,} reached!",CX,520,62,'#ffffff',ow=10)
if __name__=='__main__':
    a,bb=int(sys.argv[1]),int(sys.argv[2]);s=skia.Surface(W,H)
    if len(sys.argv)>4:frame(s.getCanvas(),a);s.makeImageSnapshot().save(sys.argv[3]);sys.exit()
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgba','-s','1080x1920','-r','60','-i','-','-c:v','libx264','-threads','1','-crf','16','-preset','medium','-pix_fmt','yuv420p',sys.argv[3]],stdin=subprocess.PIPE)
    for f in range(a,min(bb,NF)):frame(s.getCanvas(),f);p.stdin.write(s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType).tobytes())
    p.stdin.close();p.wait()
