import skia,pickle,numpy as np,math,sys,subprocess
D=pickle.load(open('sim.pkl','rb'));F=D['frames'];EV=D['ev'];B=D['burst'];COL=D['col'];NF=len(F)
W,H,CX,CY,R=1080,1920,540,1060,455
C=lambda h,a=255: skia.Color(int(h[1:3],16),int(h[3:5],16),int(h[5:7],16),int(a))
def P(c,a=255,**k): return skia.Paint(Color=C(c,a),AntiAlias=True,**k)
def grad(p0,p1,cs,pos=None): return skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeLinear([p0,p1],[C(c) for c in cs],pos))
def stroke(c,w,a=255): return P(c,a,Style=skia.Paint.kStroke_Style,StrokeWidth=w,StrokeCap=skia.Paint.kRound_Cap,StrokeJoin=skia.Paint.kRound_Join)
TF=skia.Typeface.MakeFromFile('/usr/share/fonts/opentype/inter/Inter-Black.otf')
def text(c,s,x,y,size,fill,ol='#101018',ow=14,a=255,space=0):
    f=skia.Font(TF,size);w=f.measureText(s);
    if ow: c.drawString(s,x-w/2,y,f,stroke(ol,ow,a))
    c.drawString(s,x-w/2,y,f,P(fill,a))
def poly(pts,close=True):
    p=skia.Path();p.moveTo(*pts[0])
    for q in pts[1:]:p.lineTo(*q)
    if close:p.close()
    return p
def surface(fn,w=W,h=H):
    s=skia.Surface(w,h);fn(s.getCanvas());return s.makeImageSnapshot()
rg=np.random.default_rng(3)
def coral(c,x,y,a,l,w,col,dep):
    x2,y2=x+math.cos(a)*l,y+math.sin(a)*l;c.drawLine(x,y,x2,y2,stroke(col,w))
    if dep:
        for d in(-.5,.08,.55):coral(c,x2,y2,a+d+rg.uniform(-.12,.12),l*.74,w*.72,col,dep-1)
def bg(c):
    c.drawRect(skia.Rect(0,0,W,H),grad((0,0),(0,H),['#5fe0ee','#1fa3d6','#0f5fae','#0a2f6e','#071a45'],[0,.22,.5,.78,1]))
    for x,w,a in((60,90,40),(260,150,46),(520,80,34),(700,190,44),(980,90,34)):
        p=poly([(x,-20),(x+w,-20),(x+w*2.2-260,1500),(x-420,1500)])
        q=skia.Paint(AntiAlias=True,MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,16),Shader=skia.GradientShader.MakeLinear([(0,0),(0,1400)],[C('#eaffff',a*1.7),C('#eaffff',0)]));c.drawPath(p,q)
    for lay,(col,base) in enumerate((('#0d4a8c',1560),('#0a346f',1690),('#06214f',1810))):
        p=skia.Path();p.moveTo(0,H);p.lineTo(0,base)
        for i in range(7):p.quadTo(i*180+90,base-90+50*((i*7+lay*3)%4),(i+1)*180,base+20*((i+lay)%3))
        p.lineTo(W+200,H);p.close();c.drawPath(p,P(col))
    for x,y,l,col in((70,1790,88,'#d8487f'),(1000,1800,92,'#f08a3c'),(300,1850,58,'#8b4fd0'),(800,1860,60,'#e2568a')):coral(c,x,y,-1.57,l,l*.24,col,3)
    c.drawRect(skia.Rect(0,1850,W,H),grad((0,1850),(0,H),['#06214f','#041536']))
BG=surface(bg)
BC=['#f0384f','#ff8a2b','#ffc928','#38c95c','#2fc9dc','#3a6ff0','#9a55ee','#f554ab']
def ballimg(h):
    def d(c):
        c.scale(2,2);c.drawCircle(16,16,14.6,P('#15152e'))
        v=[int(h[i:i+2],16) for i in(1,3,5)];li='#%02x%02x%02x'%tuple(int(a+(255-a)*.45) for a in v);dk='#%02x%02x%02x'%tuple(int(a*.68) for a in v)
        c.drawCircle(16,16,13,skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeRadial((12,11),18,[C(li),C(h),C(dk)],[0,.45,1])))
        c.drawOval(skia.Rect.MakeXYWH(8.5,6.5,7,4.6),P('#ffffff',215))
    return surface(d,64,64)
BI=[ballimg(h) for h in BC]; SMP=skia.SamplingOptions(skia.FilterMode.kLinear,skia.MipmapMode.kLinear); BI=[b.withDefaultMipmaps() for b in BI]
def ropeseg(c,a0,a1,rad):
    n=max(1,int((a1-a0)*rad/21))
    for i in range(n):
        a=a0+(i+.5)*(a1-a0)/n;c.save();c.translate(rad*math.cos(a),rad*math.sin(a));c.rotate(math.degrees(a)+90-52)
        rr=skia.Rect.MakeXYWH(-23,-9.5,46,19);c.drawOval(rr,P('#4b2e15'))
        c.drawOval(rr.makeInset(2.3,2.3),grad((0,-9),(0,9),['#eec68a','#c28a4c','#8c5a2b']))
        c.drawLine(-12,-2.5,12,-3.5,stroke('#fbe2b4',1.6,150));c.restore()
def ring(c):
    c.translate(520,520);ropeseg(c,0,2*math.pi,R+15)
RING=surface(ring,1040,1040)
def tooth(x):
    f=x-math.floor(x);return 1-abs(2*f-1)
def edge(y0,up,teeth=True):
    xs=np.arange(CX-490,CX+491,35)
    out=[]
    for x in xs:
        dx=x-CX
        if up:out.append((x,y0+.00042*dx*dx+(50*tooth(dx/70) if teeth else 0)))
        else:out.append((x,y0-.0005*dx*dx-(50*tooth((dx+35)/70) if teeth else 0)))
    return out
def fish(c,x,y,s,col,d,t):
    c.save();c.translate(x,y);c.scale(s*d,s);w=8*math.sin(t*11)
    c.drawPath(poly([(-26,0),(-52,-20+w),(-45,0),(-52,20+w)]),P(col));c.drawOval(skia.Rect(-32,-19,34,19),P(col))
    c.drawOval(skia.Rect(-20,2,26,17),P('#ffffff',70));c.drawCircle(18,-5,6,P('#ffffff'));c.drawCircle(20,-5,3,P('#101020'));c.restore()
def shark(c,f,yu,yl,n,t):
    bd=max(0,f-B) if f>=B else -1
    c.save();cl=skia.Path();cl.addCircle(CX,CY,R+2);c.clipPath(cl,True)
    c.drawRect(skia.Rect(60,580,1020,1540),skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeRadial((CX,CY),460,[C('#2a0616'),C('#5c1029'),C('#8a1f3a')],[0,.6,1])))
    c.drawOval(skia.Rect(CX-230,yl-95,CX+230,yl+190),grad((0,yl-95),(0,yl+120),['#d8506e','#9c2c49']))
    c.drawLine(CX,yl-80,CX,yl+40,stroke('#9c2c49',6,160))
    for up,y in((True,yu),(False,yl)):
        e=edge(y,up);g=edge(y,up,False);far=500 if up else 1620;s=-1 if up else 1
        tp=poly(e+[(x,yy+s*22) for x,yy in g[::-1]])
        c.drawPath(tp,grad((0,y-60),(0,y+60),['#dfeaf2','#ffffff'] if up else ['#ffffff','#d3e2ec']));c.drawPath(tp,stroke('#253a55',4))
        gum=poly([(x,yy+s*-4) for x,yy in g]+[(CX+490,far),(CX-490,far)]);c.drawPath(gum,P('#e8607c'));c.drawPath(gum,stroke('#7a1f38',4))
        sk=poly([(x,yy+s*22) for x,yy in g]+[(CX+490,far),(CX-490,far)])
        c.drawPath(sk,grad((0,y-260),(0,y),['#3f78a8','#6fb2d8']) if up else grad((0,y),(0,y+200),['#eef6fa','#a9c8da']));c.drawPath(sk,stroke('#1d3b5c',5))
    for s in(-1,1):
        c.drawOval(skia.Rect.MakeXYWH(CX+s*38-9,yu-62,18,11),P('#1d3b5c'))
        for i in range(3):c.drawArc(skia.Rect.MakeXYWH(CX+s*(330+i*26)-16,yu-70+i*8,32,86),100 if s<0 else -80,160,False,stroke('#1d3b5c',5,170))
    fear=min(1,max(0,(n-100)/450));ey=yu-112
    for s in(-1,1):
        ex=CX+s*125;er=40+8*fear;ey=max(yu-112,622+er+22)
        if bd>=0:
            for q in(-1,1):c.drawLine(ex-26,ey-26*q,ex+26,ey+26*q,stroke('#12223a',13))
            continue
        c.drawCircle(ex,ey,er,P('#ffffff'));c.drawCircle(ex,ey,er,stroke('#12223a',5))
        jx=fear*3*math.sin(t*61);pr=19-8*fear;px=ex-s*9*(1-fear)+jx;py=ey+13*(1-.5*fear)
        c.drawCircle(px,py,pr,P('#12223a'));c.drawCircle(px-pr*.35,py-pr*.35,pr*.33,P('#ffffff'))
        y1=-44+6*fear;tilt=27*(1-2*fear)
        c.save();cc=skia.Path();cc.addCircle(ex,ey,er+3);c.clipPath(cc,True)
        if fear<.5:
            k=1-2*fear;c.drawPath(poly([(ex-s*70,ey-er-20),(ex+s*70,ey-er-20),(ex+s*70,ey-er-4),(ex-s*70,ey-er+46*k)]),P('#4f8dbb'))
        c.restore()
        c.drawLine(ex-s*50,ey-er-6+tilt,ex+s*46,ey-er-6-tilt*.35,stroke('#12223a',10))
    if fear>.35 and bd<0:
        for i in range(3):
            q=(t*1.3+i/3)%1;x=CX+(-1)**i*(215+i*14);y=yu-165+120*q;c.drawCircle(x,y,9,P('#a9ecff',230*(1-q)));c.drawPath(poly([(x-8,y-3),(x+8,y-3),(x,y-20)]),P('#a9ecff',230*(1-q)))
    c.drawCircle(CX,CY,R,stroke('#000818',16,90));c.restore()
def star(x,y,s,a):
    return poly([(x+math.cos(a+i*math.pi/5)*(s if i%2==0 else s*.45),y+math.sin(a+i*math.pi/5)*(s if i%2==0 else s*.45)) for i in range(10)])
PC=['#fff3a8','#ffd34d','#bff6ff','#ff9ccf','#a8ffbf']
parts=[]
for e in EV:
    g=np.random.default_rng(e['f']);pts=e['pts'];m=min(150,6*len(pts)+8)
    for i in range(m):
        p=pts[g.integers(len(pts))];a=g.random()*6.283;v=g.uniform(60,420);parts.append((e['f'],p[0],p[1],v*math.cos(a),v*math.sin(a)-120,g.uniform(5,11),PC[g.integers(5)],g.uniform(.35,.75)))
g=np.random.default_rng(5);chunks=[]
for i in range(11):
    a=i*2*math.pi/11;chunks.append((a,a+g.uniform(.3,.5),g.uniform(420,900),g.uniform(-320,320)))
def frame(c,f):
    t=f/60;PS,rad,yu,yl,n=F[f]
    le=[e for e in EV if e['f']<=f];sh=0
    if le:
        q=f-le[-1]['f'];amp=(34 if le[-1]['last'] else 2+9*min(1,len(le)/14));sh=amp*math.exp(-q/(9 if le[-1]['last'] else 4))
    b=(f-B)/60 if f>=B else -1
    c.save();c.drawImage(BG,0,0)
    for i in range(6):
        d=1 if i%2 else -1;sp=45+i*13;x=((i*233+d*sp*t)%1400)-160;y=[520,160,1640,270,1725,90][i]+14*math.sin(t*1.7+i)
        fish(c,x,y,[.8,1,1.15,.7,.9,.6][i],['#ffb52e','#ff6f61','#ffd84d','#8ee6ff','#ff8ad0','#b6f27c'][i],d,t+i)
    for i in range(26):
        h1=(i*.618)%1;y=H-((t*(70+90*h1)+i*173)%2050);x=(i*347)%1080+14*math.sin(t*2+i);rr=4+11*((i*.37)%1)
        c.drawCircle(x,y,rr,stroke('#d9fbff',2.5,120));c.drawCircle(x-rr*.3,y-rr*.3,rr*.25,P('#ffffff',170))
    for i in range(5):
        x0=[30,175,905,1050,985][i];p=skia.Path();p.moveTo(x0,H)
        hh=[620,380,420,660,330][i]
        for k in range(1,15):p.lineTo(x0+k*2.2*math.sin(t*1.3+i+k*.45),H-hh*k/14)
        c.drawPath(p,stroke('#0e6b5e',22));c.drawPath(p,stroke('#27a777',9))
    c.translate(sh*math.sin(f*2.9),sh*math.cos(f*3.7))
    if b>=0:
        z=1+.13*(1-math.exp(-b*5));c.translate(CX,CY);c.scale(z,z);c.translate(-CX,-CY)
    fin=skia.Path();fin.moveTo(CX-95,612);fin.quadTo(CX-20,560,CX+52,478);fin.quadTo(CX+34,560,CX+92,612);fin.close()
    c.drawPath(fin,grad((0,480),(0,610),['#6fb2d8','#3f78a8']));c.drawPath(fin,stroke('#1d3b5c',6))
    shark(c,f,yu,yl,n,t)
    if b<0:c.drawImage(RING,CX-520,CY-520)
    text(c,'4FUNVIDS01',CX,1592,31,'#dff4ff',ow=0,a=130)
    o=14.6/13
    for cc in range(8):
        for i in np.nonzero(COL[:n]==cc)[0]:
            x,y=PS[i];q=rad[i]*1.06*16/14.6
            if -30<x<W+30 and -30<y<H+30:c.drawImageRect(BI[cc],skia.Rect(x-q,y-q,x+q,y+q),SMP)
    for f0,x,y,vx,vy,s,col,l in parts:
        q=(f-f0)/60
        if 0<=q<l:c.drawPath(star(x+vx*q,y+vy*q+350*q*q,s*(1-q/l*.6),q*6),P(col,255*(1-q/l)))
    if b>=0:
        for a0,a1,v,w in chunks:
            am=(a0+a1)/2;c.save();c.translate(CX+math.cos(am)*(R+15+v*b),CY+math.sin(am)*(R+15+v*b)+700*b*b);c.rotate(w*b)
            c.translate(-math.cos(am)*(R+15),-math.sin(am)*(R+15));ropeseg(c,a0,a1,R+15);c.restore()
    c.restore()
    if 0<=b<.85:
        s=min(1,b/.1)*(1+.12*math.sin(min(b,.3)*20));al=255*min(1,(.85-b)/.15)
        c.save();c.translate(CX,CY);c.rotate(-6);c.scale(s,s)
        st=poly([(math.cos(i*math.pi/16)*(330 if i%2==0 else 235),math.sin(i*math.pi/16)*(300 if i%2==0 else 210)) for i in range(32)])
        c.drawPath(st,P('#c8f6ff',al));c.drawPath(st,stroke('#1f7fa8',12,al));text(c,'BURP!',0,50,140,'#ffffff','#1f7fa8',26,al);c.restore()
    pop=1
    if le and not(b>=0):pop=1+.16*math.exp(-(f-le[-1]['f'])/5)
    if b>=0:pop=1+.35*math.exp(-b*7)
    c.save();c.translate(CX,380);c.scale(pop,pop);text(c,f'{n:,}',0,54,156,'#ff9f2e' if b>=0 else '#ffffff',ow=18);c.restore()
    if b>.25:text(c,f"{D['goal']-n} short!",CX,520,62,'#ffffff',ow=10)
if __name__=='__main__':
    a,bb=int(sys.argv[1]),int(sys.argv[2]);s=skia.Surface(W,H)
    if len(sys.argv)>4:
        frame(s.getCanvas(),a);s.makeImageSnapshot().save(sys.argv[3]);sys.exit()
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgba','-s','1080x1920','-r','60','-i','-','-c:v','libx264','-threads','1','-crf','16','-preset','medium','-pix_fmt','yuv420p',sys.argv[3]],stdin=subprocess.PIPE)
    for f in range(a,min(bb,NF)):
        frame(s.getCanvas(),f);p.stdin.write(s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType).tobytes())
    p.stdin.close();p.wait()
