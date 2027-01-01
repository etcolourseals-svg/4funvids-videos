import skia,math,numpy as np,colorsys,subprocess,sys
W,H,FPS=1920,1080,60
TB=skia.Typeface.MakeFromFile('/usr/share/fonts/opentype/inter/Inter-Black.otf');TM=skia.Typeface.MakeFromFile('/usr/share/fonts/opentype/inter/Inter-Bold.otf')
def C(h,a=255):return skia.Color(int(h[1:3],16),int(h[3:5],16),int(h[5:7],16),int(max(0,min(255,a))))
def P(h,a=255,**k):return skia.Paint(Color=C(h,a),AntiAlias=True,**k)
def S(h,w,a=255):return P(h,a,Style=skia.Paint.kStroke_Style,StrokeWidth=w,StrokeCap=skia.Paint.kRound_Cap)
def hue(x,s=.75,v=1.):return '#%02x%02x%02x'%tuple(int(255*q) for q in colorsys.hsv_to_rgb(x%1,s,v))
def ss(a,b,t):x=max(0,min(1,(t-a)/(b-a)));return x*x*(3-2*x)
def win(a,b,t,f=.5):return ss(a,a+f,t)*(1-ss(b-f,b,t))
def text(c,s,x,y,size,col='#ffffff',a=255,tf=TB):
    if a<=1:return
    f=skia.Font(tf,size);c.drawString(s,x-f.measureText(s)/2,y,f,P(col,a))
def bg(c,a,b):c.drawRect(skia.Rect(0,0,W,H),skia.Paint(Shader=skia.GradientShader.MakeRadial((W/2,H/2),1150,[C(a),C(b)])))
def head(c,t,no,name,col):
    k=ss(0,.6,t);text(c,name,W/2,92,62,'#ffffff',255*k)
    if no:
        c.drawRoundRect(skia.Rect(60,44,330,104),30,30,P(col,235*k));text(c,f'ILLUSION {no}/10',195,86,29,'#10121e',255*k)
    text(c,'4FUNVIDS',1780,86,28,'#ffffff',120*k)
def tell(c,t,items):
    for a,b,s in items:
        if a<=t<=b:text(c,s,W/2,1030,42,'#ffffff',255*win(a,b,t),TM)
def trick(c,t,a,col):
    k=win(a,a+2.2,t,.3)
    if k>0:
        c.save();c.translate(1725,180);c.scale(.8+.2*k,.8+.2*k);c.drawRoundRect(skia.Rect(-150,-36,150,36),36,36,P(col,255*k));text(c,'THE TRICK',0,14,38,'#10121e',255*k);c.restore()
def tint(c,x,y,r,col):
    c.drawCircle(x,y,r,skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeRadial((x-r*.3,y-r*.35),r*1.5,[C('#ffffff'),C(col),C(col)],[0,.45,1])))
# ---- illusions. Reveal time is REV[name]
REV=dict(hourglass=25,tusi=25,drift=24,feet=23,munker=21,ebb=20,mib=28,cafe=21,lilac=27,spiral=30)
def hourglass(c,t,st):
    bg(c,'#15264a','#060a18');col='#58e6f2';R=REV['hourglass'];k=ss(R,R+1.2,t);sw=ss(35,36,t)
    m=.5-.5*math.cos(t*.22);rows=27;n=32
    for j in range(rows):
        u=j/(rows-1)*2-1;r1=95+215*u*u;r2=330*math.sqrt(max(0,1-u*u*.93));r=r1*(1-m)+r2*m
        for i in range(n):
            th=i*2*math.pi/n+u*.9+t*.75;x=r*math.cos(th);z=r*math.sin(th)*(1-2*(sw>.5));s0=math.sin(th)
            y=u*365+s0*r*.10*(1 if True else 0);f=z/330
            rad=4.6+k*(3.4*f);a=255*(1-k*(.5-.5*f)*.85);cc=col if k<.02 else ('#ffb13b' if f>0 else '#3f7fb0')
            if k>=.02 and k<1:c.drawCircle(W/2+x,555+y,4.6,P(col,255*(1-k)))
            c.drawCircle(W/2+x,555+y,max(1.6,rad),P(cc,a if k<.02 else a*k))
    head(c,t,1,'INSIDE OUT',col);tell(c,t,[(1,9,'Which way is it turning: left or right?'),(9.5,17,'Look at one edge, then blink'),(17.5,24.5,'Did it switch direction?'),(26,34.5,'Bright dots in front: it turns one way'),(36,44.5,'Same dots, same motion, now the other way')]);trick(c,t,R,col)
def tusi(c,t,st):
    bg(c,'#3a1548','#0d0616');col='#ff8fd6';R=REV['tusi'];cx,cy,rr=W/2,548,385;n=12
    c.drawCircle(cx,cy,rr+24,S('#ffffff',4,70));la=1-ss(8,10,t)+ss(R,R+1.2,t)
    for i in range(n):
        vis=1 if i==0 else ss(2+i*.5,2.5+i*.5,t)
        if vis<=0:continue
        a=i*math.pi/n;d=rr*math.cos(t*1.5-a);hi=i==0 and t>R+5
        c.drawLine(cx-rr*math.cos(a),cy-rr*math.sin(a),cx+rr*math.cos(a),cy+rr*math.sin(a),S('#ffe15a' if hi else '#ffffff',5 if hi else 3,(230 if hi else 80)*vis*la))
    for i in range(n):
        vis=1 if i==0 else ss(2+i*.5,2.5+i*.5,t)
        if vis>0:
            a=i*math.pi/n;d=rr*math.cos(t*1.5-a);dim=.25 if(i and t>R+5 and t<R+10)else 1
            c.drawCircle(cx+d*math.cos(a),cy+d*math.sin(a),21*vis,P(hue(i/n,.6),255*dim))
    head(c,t,2,'THE ROLLING CIRCLE',col);tell(c,t,[(.6,7.5,'Watch the dots appear one by one'),(9.5,24,'Do you see a small circle rolling inside the big one?'),(R+.8,R+5,'Nothing is rolling'),(R+5.3,39.5,'Every dot only moves in a straight line')]);trick(c,t,R,col)
def drift(c,t,st):
    bg(c,'#6a6a72','#4c4c55');col='#ffd84d';R=REV['drift'];T=3.2;q=(t/T)%2;up=q<1;u=q if up else 2-q
    y=250+u*600;x=1330;k=ss(R,R+1,t);yy,xx=st.setdefault('g',np.mgrid[-110:110,-110:110].astype('f4'))
    sg=1 if up else -1;st['ph']=st.get('ph',0)+sg*.30*(1-ss(R+6,R+7,t))
    g=np.exp(-(xx**2+yy**2)/(2*38**2));v=(.5+.5*np.sin(xx*.13-st['ph']));im=np.zeros((220,220,4),'u1');im[...,:3]=(v*255)[...,None];im[...,3]=g*255
    im[...,:3]=im[...,:3]
    if k>0:c.drawLine(x,210,x,890,S('#ffd84d',5,230*k))
    c.drawImage(skia.Image.fromarray(im,colorType=skia.kRGBA_8888_ColorType,copy=True) if False else skia.Image.fromarray(im),x-110,y-110)
    c.drawCircle(560,550,15,P('#e8263c'));c.drawCircle(560,550,5,P('#ffffff'))
    head(c,t,3,'THE CROOKED PATH',col);tell(c,t,[(.6,7,'Stare at the red dot. Do not look away'),(7.5,15,'With the corner of your eye, follow the striped ball'),(15.5,23.5,'Is it moving at a slant?'),(R+.8,R+6,'It only goes straight up and down'),(R+7,39.5,'Stop the stripes, and the slant is gone')]);trick(c,t,R,col)
def feet(c,t,st):
    R=REV['feet'];k=win(R,R+9,t,1.2);w=34;g='#8c8c94';c.drawRect(skia.Rect(0,0,W,H),P('#8c8c94'))
    for i in range(0,57,2):
        c.drawRect(skia.Rect.MakeXYWH(i*w,150,w,800),P('#ffffff',255*(1-k)));c.drawRect(skia.Rect.MakeXYWH(i*w+w,150,w,800),P('#08080c',255*(1-k)))
    q=(t/13.3)%2;q=q if q<1 else 2-q;x=120+q*1540
    for y,cc in((270,'#ffee3a'),(440,'#10188c'),(610,'#ffee3a'),(780,'#10188c')):c.drawRect(skia.Rect.MakeXYWH(x,y,w*4,58),P(cc))
    c.drawRect(skia.Rect(0,0,W,140),P('#14161f'));c.drawRect(skia.Rect(0,958,W,H),P('#14161f'))
    head(c,t,4,'THE WALKING BLOCKS','#ffe34d');tell(c,t,[(.6,10,'Are the blocks taking turns to step?'),(10.5,22,'Look at the middle. Left, right, left, right...'),(R+.6,R+8,'Take the stripes away: same speed, side by side'),(R+9,39.5,'Stripes back, and they walk again')]);trick(c,t,R,'#ffe34d')
def munker(c,t,st):
    R=REV['munker'];k=win(R,R+10,t,1.5);B=['#f0203c','#18c940','#2a48f5'];h=9;c.drawRect(skia.Rect(0,0,W,H),P('#14161f'))
    if 'lp' not in st:
        st['lp']=[skia.Path() for _ in B]
        for i,y in enumerate(range(140,958,h)):st['lp'][i%3].addRect(skia.Rect(0,y,W,min(958,y+h)))
    for i in range(3):c.drawPath(st['lp'][i],P(B[i],255*(1-k)))
    for i in range(12):
        x=270+(i%4)*460+36*math.sin(t*.7+i*1.3);y=285+(i//4)*262+14*math.cos(t*.9+i*2.1);r=102
        c.drawCircle(x,y,r,P('#f0c8a4'));c.save();p=skia.Path();p.addCircle(x,y,r);c.clipPath(p,True);z=(i+i//4)%3;c.drawPath(st['lp'][z],P(B[z],255*(1-k)));c.restore()
    head(c,t,5,'WHAT COLOR ARE THE BALLS?','#f0c8a4');tell(c,t,[(.6,9,'How many different colors of ball can you see?'),(9.5,20,'Step back from the screen to make it stronger'),(R+1,R+9.5,'Every ball is exactly the same color'),(R+10.3,37.5,'The stripes fool your eyes')]);trick(c,t,R,'#f0c8a4')
def ebb(c,t,st):
    bg(c,'#123f3c','#04110f');R=REV['ebb'];k=win(R,R+9,t,1);q=.5-.5*math.cos(t*1.25);x=W/2+330*math.cos(t*1.25);y=550-90*math.cos(t*1.25);r=62
    sr=26+80*q;d=105+105*q
    for i in range(6):
        a=i*math.pi/3+.3;c.drawCircle(x+(d+sr*.35)*math.cos(a),y+(d+sr*.35)*math.sin(a),sr*.72,P('#5d8cff',255*(1-k)))
    c.drawCircle(x,y,r,P('#ff9a2e'))
    if k>0:
        for xx in(x-r,x+r):c.drawLine(xx,y-150,xx,y+150,S('#ffffff',4,220*k))
        text(c,'same size',x,y-170,36,'#ffffff',255*k)
    head(c,t,6,'THE GROWING BALL','#ff9a2e');tell(c,t,[(.6,9,'Watch the orange ball'),(9.5,19,'Is it growing and shrinking?'),(R+.8,R+8.5,'It never changes size'),(R+9.3,35.5,'Only the blue balls around it do')]);trick(c,t,R,'#ff9a2e')
def mib(c,t,st):
    c.drawRect(skia.Rect(0,0,W,H),P('#04050c'));R=REV['mib'];cx,cy=W/2,550;k=ss(R,R+1,t);st['a']=st.get('a',0)+.020*(1-k);a=st['a']
    c.save();c.translate(cx,cy);c.rotate(math.degrees(a))
    for i in range(-3,4):
        for j in range(-3,4):
            x,y=i*87,j*87;
            if i or j:c.drawLine(x-26,y,x+26,y,S('#2f5bff',7,255*(1-k*.75)));c.drawLine(x,y-26,x,y+26,S('#2f5bff',7,255*(1-k*.75)))
    c.restore()
    for q in(-math.pi/2,math.pi*5/6,math.pi/6):c.drawCircle(cx+190*math.cos(q),cy+190*math.sin(q),11+5*k,P('#ffe92e'))
    c.drawCircle(cx,cy,9,P('#3dff7a',150+105*math.sin(t*5)))
    head(c,t,7,'THE VANISHING DOTS','#ffe92e');tell(c,t,[(.6,8,'Stare at the green dot in the middle'),(8.5,17,'Keep staring. Watch the yellow dots from the side'),(17.5,27.5,'Did one just disappear? Maybe all three?'),(R+.8,R+7,'They never left the screen'),(R+7.5,41.5,'Your brain deleted them')]);trick(c,t,R,'#ffe92e')
def cafe(c,t,st):
    c.drawRect(skia.Rect(0,0,W,H),P('#14161f'));R=REV['cafe'];k=win(R,R+8.5,t,1);s=100;off=34*math.sin(t*.5) if t<R else 34*math.sin(R*.5)*(1-ss(R+9,R+10,t))+34*ss(R+9,R+10,t)*math.sin((t-R-9)*.6+1.2)
    c.save();c.clipRect(skia.Rect(0,140,W,958))
    for j in range(8):
        o=off*[0,1,2,1,0,1,2,1][j]
        for i in range(-3,23):
            if i%2:c.drawRect(skia.Rect.MakeXYWH(i*s+o,144+j*102,s,s),P('#0a0a10'))
            else:c.drawRect(skia.Rect.MakeXYWH(i*s+o,144+j*102,s,s),P('#f6f4ee'))
    for j in range(9):c.drawLine(0,143+j*102,W,143+j*102,S('#8e8e96',5))
    for j in range(1,8):
        if k>0:c.drawLine(0,143+j*102,W*k,143+j*102,S('#ff3355',9))
    c.restore();head(c,t,8,'THE CROOKED WALL','#ff7a90');tell(c,t,[(.6,9,'Are the grey lines straight or tilted?'),(9.5,20,'Watch them bend as the tiles slide'),(R+.8,R+8,'Every line is perfectly straight'),(R+8.8,37.5,'Only the tiles moved')]);trick(c,t,R,'#ff7a90')
def lilac(c,t,st):
    c.drawRect(skia.Rect(0,0,W,H),P('#b4b4b8'));R=REV['lilac'];cx,cy=W/2,550;gap=int(t*8)%12;stop=t>R+6
    if stop:gap=-1
    for i in range(12):
        if i==gap:continue
        a=i*math.pi/6-math.pi/2;x,y=cx+310*math.cos(a),cy+310*math.sin(a)
        c.drawCircle(x,y,62,skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeRadial((x,y),62,[C('#e070e0',235),C('#d884d8',150),C('#b4b4b8',0)],[0,.45,1])))
    if R<t<R+6 and gap>=0:
        a=gap*math.pi/6-math.pi/2;c.drawCircle(cx+310*math.cos(a),cy+310*math.sin(a),66,S('#20222c',4,200))
    c.drawLine(cx-16,cy,cx+16,cy,S('#000000',5));c.drawLine(cx,cy-16,cx,cy+16,S('#000000',5))
    c.drawRect(skia.Rect(0,0,W,136),P('#14161f'));c.drawRect(skia.Rect(0,962,W,H),P('#14161f'))
    head(c,t,9,'THE GREEN GHOST','#7dffa0');tell(c,t,[(.6,9,'Stare at the black cross. Keep your eyes still'),(9.5,18,'Do you see a green dot running around?'),(18.5,26.5,'Keep staring... are the pink dots fading away?'),(R+.5,R+6,'There is no green dot, only an empty gap'),(R+6.4,41.5,'Your tired eyes painted it green')]);trick(c,t,R,'#7dffa0')
def spiral(c,t,st):
    c.drawRect(skia.Rect(0,0,W,H),P('#101018'));R=REV['spiral'];cx,cy=W/2,550
    if 'im' not in st:
        y,x=np.mgrid[-700:700,-700:700].astype('f4');r=np.hypot(x,y)+1e-3;v=np.sin(3*np.arctan2(y,x)+r*.055);v=np.clip(v*r*.05+.5,0,1)
        im=np.zeros((1400,1400,4),'u1')
        for q,(a,b) in enumerate(((28,245),(24,225),(66,190))):im[...,q]=a+(b-a)*v
        im[...,3]=255;st['im']=skia.Image.fromarray(im);g=np.random.default_rng(2);st['d']=[(g.uniform(0,W),g.uniform(150,950),g.uniform(5,22),g.random()) for _ in range(420)]
    if t<R:
        c.save();c.clipRect(skia.Rect(0,136,W,962));p=skia.Path();p.addCircle(cx,cy,400);c.clipPath(p,True);c.translate(cx,cy);c.rotate(-t*95);c.drawImage(st['im'],-700,-700,skia.SamplingOptions(skia.FilterMode.kLinear));c.restore();c.drawCircle(cx,cy,10,P('#ff3b3b'))
        text(c,str(math.ceil(R-t)),1730,590,120,'#ffd34d')
    else:
        for x,y,r,h in st['d']:c.drawCircle(x,y,r,P(hue(.55+.25*h,.55,.9)))
        c.drawCircle(cx,cy,10,P('#ff3b3b'))
    c.drawRect(skia.Rect(0,0,W,136),P('#14161f'));c.drawRect(skia.Rect(0,962,W,H),P('#14161f'))
    head(c,t,10,'THE FINAL TEST','#ffd34d');tell(c,t,[(.6,10,'Stare at the red dot until the countdown ends'),(10.5,20,'Do not look away...'),(20.5,29.8,'Almost there. Keep staring'),(R+.2,R+7,'This picture is NOT moving. Does it look alive?'),(R+7.5,44.5,'Your brain is still undoing the spin')]);trick(c,t,R+7,'#ffd34d')
# ---- satisfying
def pendulum(c,t,st):
    bg(c,'#0e2b55','#040814');n=17;u=t/42
    for i in range(n):
        x=240+i*90;f=22+i;col=hue(i/n,.65)
        c.drawLine(x,190,x,930,S('#ffffff',2,35))
        for k in range(14,-1,-1):
            y=560-330*math.cos(2*math.pi*f*(t-k*.018)/42);r=31*(1-k*.045)
            if k:c.drawCircle(x,y,r,P(col,70*(1-k/15)))
            else:tint(c,x,y,r,col)
    head(c,t,0,'THE PENDULUM WAVE','');tell(c,t,[(1,9,'17 balls. Each one is a little faster than the last'),(18,25,'They fall into patterns on their own...'),(36,44.5,'...and line up again at the end')])
def times(c,t,st):
    bg(c,'#2a1050','#08040f');cx,cy,R=W/2,552,392;n=220;m=2+5.0*(t/45);pts=[(cx-R*math.cos(2*math.pi*i/n),cy-R*math.sin(2*math.pi*i/n)) for i in range(n)]
    for i in range(n):
        a=2*math.pi*i*m/n;c.drawLine(*pts[i],cx-R*math.cos(a),cy-R*math.sin(a),S(hue(i/n+t*.03,.6),1.8,165))
    c.drawCircle(cx,cy,R,S('#ffffff',4,160));text(c,f'x {m:.1f}',1700,580,90,'#ffffff',220)
    head(c,t,0,'MATH MAKES ART','');tell(c,t,[(1,8,'Join every dot to its double: a heart appears'),(8.3,16,'Times 3 makes two loops'),(33,44.5,'Every number has its own shape')])
SP=[(0,0,[(205,1),(155,-11/7),(28,31/7)]),(0,0,[(225,1),(140,-11/5),(24,37/5)]),(0,0,[(190,1),(170,-17/9),(26,35/9)])]
def spiro(c,t,st):
    bg(c,'#0c3a34','#03100e');k=min(2,int(t//14));q=t-k*14;cx,cy=W/2,550
    if st.get('k')!=k:st['k']=k;st['s']=skia.Surface(W,H);st['s'].getCanvas().clear(0);st['l']=None;st['n']=0
    L=SP[k][2];per=[14*math.pi,10*math.pi,18*math.pi][k];N=int(min(1,q/11.5)*5200);sc=st['s'].getCanvas()
    f=lambda i:(cx+sum(a*math.cos(w*per*i/5200) for a,w in L),cy+sum(a*math.sin(w*per*i/5200) for a,w in L))
    for i in range(st['n'],N):sc.drawLine(*f(i),*f(i+1),S(hue(i/5200+k*.3,.65),3.5))
    st['n']=max(N,st['n']);al=255*(1-ss(13.4,14,q) if k<2 else 1);st['s'].draw(c,0,0,skia.Paint(Alpha=int(al)))
    if q<11.5:
        x,y=cx,cy
        for a,w in L:
            th=w*per*N/5200;x2,y2=x+a*math.cos(th),y+a*math.sin(th);c.drawCircle(x,y,a,S('#ffffff',2,60));c.drawLine(x,y,x2,y2,S('#ffffff',5,170));x,y=x2,y2
        c.drawCircle(x,y,13,P('#ffffff'))
    head(c,t,0,'THREE ARMS, ONE PEN','');tell(c,t,[(1,10,'Three spinning arms draw one line'),(15,24,'Change the speeds, get a new flower'),(30,41.5,'Which one is your favorite?')])
def intro(c,t,st):
    bg(c,'#2b1660','#06040f')
    for i in range(70):
        a=i*2.39996+t*.35;r=(28*math.sqrt(i)*3.1+t*26);tint(c,W/2+r*math.cos(a),H/2+r*.62*math.sin(a),9+i%5*4,hue(i/70+t*.05,.65))
    k=ss(.1,.7,t);c.save();c.translate(W/2,H/2);c.scale(.85+.15*k,.85+.15*k)
    c.drawRoundRect(skia.Rect(-690,-190,690,190),50,50,P('#0a0718',225*k));text(c,'10 ILLUSIONS',0,-40,140,'#ffffff',255*k);text(c,'HOW MANY WILL FOOL YOU?',0,70,74,'#ffd34d',255*ss(1,1.6,t));text(c,'Count your score. Moving patterns ahead: look away if you feel dizzy.',0,142,30,'#ffffff',200*ss(2,2.6,t),TM);c.restore()
def outro(c,t,st):
    intro(c,t,st) if False else bg(c,'#2b1660','#06040f')
    for i in range(90):
        a=i*2.39996-t*.3;r=86*math.sqrt(i)+40;tint(c,W/2+r*math.cos(a),H/2+r*.62*math.sin(a),9+i%5*4,hue(i/90+t*.05,.65))
    c.drawRoundRect(skia.Rect(270,330,1650,750),50,50,P('#0a0718',230));text(c,'HOW MANY FOOLED YOU?',W/2,475,98,'#ffffff',255*ss(0,.6,t));text(c,'0-3  Eagle eyes     4-7  Human     8-10  Totally fooled',W/2,585,42,'#ffd34d',255*ss(1,1.6,t),TM);text(c,'Comment your score',W/2,685,56,'#7dffa0',255*ss(2,2.6,t))
CL=dict(shark=('SHARK','CHOMP'),peacock=('PEACOCK','FANS'),iris=('DOUBLE','IRIS'),balloon=('BALLOON','PUMP'),volcano=('VOLCANO','KABOOM'))
CD=dict(shark=19.3,peacock=29.2,iris=25.35,balloon=20.8,volcano=18.35)
ORDER=[('intro',6),('hourglass',45),('tusi',40),('shark',0),('drift',40),('pendulum',45),('feet',40),('peacock',0),('munker',38),('ebb',36),('times',45),('iris',0),('mib',42),('cafe',38),('balloon',0),('spiro',42),('lilac',42),('volcano',0),('spiral',45),('outro',12)]
ORDER=[(a,CD.get(a,b)) for a,b in ORDER]
ENC=['-c:v','libx264','-threads','1','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-r','60','-video_track_timescale','15360','-an']
def render(name,D):
    out=f'parts/{name}.mp4'
    if name in CD:
        s=skia.Surface(W,H);c=s.getCanvas();c.clear(0);a,b=CL[name];text(c,a,262,530,78);text(c,b,262,610,78,'#ffd34d');text(c,'How high',1660,520,50,'#ffffff',230,TM);text(c,'will it go?',1660,584,50,'#ffffff',230,TM);text(c,'4FUNVIDS',1780,86,28,'#ffffff',120);s.makeImageSnapshot().save(f'parts/{name}.png')
        fc=f"[0:v]split[a][b];[a]crop=1080:608:0:900,scale=64:36,gblur=3,scale=1920:1080:flags=bicubic,eq=brightness=-.16[bg];[b]crop=1080:1400:0:250,scale=834:1080[f];[bg][f]overlay=543:0[x];[x][1:v]overlay=0:0,fade=in:0:20,fade=out:st={D-.3}:d=0.3,format=yuv420p[v]"
        subprocess.run(['ffmpeg','-v','error','-y','-i',f'c_{name}.mp4','-i',f'parts/{name}.png','-filter_complex',fc,'-map','[v]','-frames:v',str(round(D*60)),*ENC,out],check=True);return
    fn=globals()[name];s=skia.Surface(W,H);st={};n=round(D*60);p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgba','-s','1920x1080','-r','60','-i','-',*ENC,out],stdin=subprocess.PIPE)
    c=s.getCanvas()
    for f in range(n):
        t=f/60;fn(c,t,st);k=max(1-t/.35,1-(D-t)/.35,0)
        if k>0:c.drawRect(skia.Rect(0,0,W,H),P('#000000',255*min(1,k)))
        p.stdin.write(s.toarray(colorType=skia.kRGBA_8888_ColorType).tobytes())
    p.stdin.close();assert p.wait()==0
def still(name,ts):
    s=skia.Surface(W,H)
    for i,t in enumerate(ts):
        st={};globals()[name](s.getCanvas(),t,st);s.makeImageSnapshot().save(f'parts/s_{name}_{i}.png')
if __name__=='__main__':
    if sys.argv[1]=='still':still(sys.argv[2],[float(x) for x in sys.argv[3:]])
    else:render(sys.argv[1],dict(ORDER)[sys.argv[1]])
