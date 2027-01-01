import numpy as np, pickle
from numba import njit
CX,CY,R=540.,1060.,455.; r=10.3; FPS=60; SUB=8; G=1700.
TW,TH=70.,50.; BEAT=72; FIRST=42; END_HOLD=108
TARGET=[2,3,5,8,13,21,34,55,88,138,212,322,478,690,958]
GOAL=1000
@njit(cache=True)
def surf(x,y0,up):
    dx=x-540.; ph=(dx+(35. if not up else 0.))/70.; f=ph-np.floor(ph)
    t=1-abs(2*f-1); dt=(2/70.) if f<.5 else (-2/70.)
    if up: return y0+.00042*dx*dx+50*t, .00084*dx+50*dt
    return y0-.00050*dx*dx-50*t, -.00100*dx-50*dt
@njit(cache=True)
def step(P,V,rad,n,yu0,yu1,yl0,yl1,burst,dt,sub):
    h=dt/sub; cs=22.; W=110; H=110; ox,oy=-600.,-200.
    head=np.empty(W*H,np.int64); nxt=np.empty(n,np.int64); Q=np.empty((n,2))
    for s in range(sub):
        a=(s+1)/sub; yu=yu0+(yu1-yu0)*a; yl=yl0+(yl1-yl0)*a
        for i in range(n):
            V[i,1]+=1700.*h
            Q[i,0]=P[i,0];Q[i,1]=P[i,1]
            P[i,0]+=V[i,0]*h;P[i,1]+=V[i,1]*h
        head[:]=-1
        for i in range(n):
            gx=min(max(int((P[i,0]-ox)/cs),0),W-1);gy=min(max(int((P[i,1]-oy)/cs),0),H-1)
            nxt[i]=head[gy*W+gx];head[gy*W+gx]=i
        for it in range(4):
            for i in range(n):
                gx=min(max(int((P[i,0]-ox)/cs),0),W-1);gy=min(max(int((P[i,1]-oy)/cs),0),H-1)
                for yy in range(max(gy-1,0),min(gy+2,H)):
                    for xx in range(max(gx-1,0),min(gx+2,W)):
                        j=head[yy*W+xx]
                        while j>=0:
                            if j>i:
                                dx=P[i,0]-P[j,0];dy=P[i,1]-P[j,1];d2=dx*dx+dy*dy;m=rad[i]+rad[j]
                                if d2<m*m:
                                    d=np.sqrt(d2)+1e-6;c=.45*(m-d)/d
                                    P[i,0]+=dx*c;P[i,1]+=dy*c;P[j,0]-=dx*c;P[j,1]-=dy*c
                            j=nxt[j]
            for i in range(n):
                dx=P[i,0]-540.;dy=P[i,1]-1060.;d=np.sqrt(dx*dx+dy*dy)+1e-6
                if (not burst) or d<440.:
                    y,sl=surf(P[i,0],yu,True);k=1/np.sqrt(1+sl*sl);dd=(P[i,1]-y)*k
                    if dd<rad[i] and (not burst or dd>-40):
                        e=min(rad[i]-dd,14.);P[i,0]-=sl*k*e;P[i,1]+=k*e
                    y,sl=surf(P[i,0],yl,False);k=1/np.sqrt(1+sl*sl);dd=(y-P[i,1])*k
                    if dd<rad[i] and (not burst or dd>-40):
                        e=min(rad[i]-dd,14.);P[i,0]+=sl*k*e;P[i,1]-=k*e
                if not burst:
                    dx=P[i,0]-540.;dy=P[i,1]-1060.;d=np.sqrt(dx*dx+dy*dy)+1e-6;m=455.-rad[i]
                    if d>m: P[i,0]=540.+dx*m/d;P[i,1]=1060.+dy*m/d
        for i in range(n):
            vx=(P[i,0]-Q[i,0])/h;vy=(P[i,1]-Q[i,1])/h;sp=np.sqrt(vx*vx+vy*vy)+1e-6
            lim=2600. if burst else 1150.
            k=min(1.,lim/sp)*.9995
            V[i,0]=vx*k;V[i,1]=vy*k
def main():
    rng=np.random.default_rng(7); N=1100
    P=np.zeros((N,2));V=np.zeros((N,2));rad=np.full(N,r);born=np.full(N,-99);col=np.zeros(N,int)
    n=1;P[0]=(500,930);V[0]=(120,0);col[0]=4
    def openpos(n): s=min(n/800,1)**1.5; return 800-45*s,1318+62*s
    yu,yl=openpos(1); frames=[];ev=[];burstf=None;nb=len(TARGET)
    total=FIRST+BEAT*(nb-1)+END_HOLD
    for f in range(total):
        k=(f-FIRST+BEAT//2)//BEAT; ph=f-(FIRST+k*BEAT)
        ou,ol=openpos(n); need=n*np.pi*r*r/.80
        gap=min(max(92,need/830+62),ol-ou); mid=1085
        cu,cl=mid-gap*.5,mid+gap*.5
        if burstf is not None: c=0
        elif ph<-9: c=0
        elif ph<=0: c=((ph+9)/9)**2
        elif ph<7: c=1
        elif ph<30: x=(ph-7)/23; c=1-x*x*(3-2*x)
        else: c=0
        nu,nl=ou+(cu-ou)*c,ol+(cl-ol)*c
        if burstf is not None: nu,nl=yu+(740-yu)*.2,yl+(1395-yl)*.2
        nu=yu+np.clip(nu-yu,-40,40);nl=yl+np.clip(nl-yl,-40,40)
        rad[:n]=np.minimum(r,r*(.45+.55*(f-born[:n])/12))
        step(P,V,rad,n,yu,nu,yl,nl,burstf is not None,1/FPS,SUB); yu,yl=nu,nl
        if ph==0 and 0<=k<nb and burstf is None:
            add=TARGET[k]-n
            d=np.array([min(P[i,1]-surf(P[i,0],yu,True)[0],surf(P[i,0],yl,False)[0]-P[i,1]) for i in range(n)])
            idx=np.argsort(d+rng.random(n)*25)[:add]
            pts=P[idx].copy()
            c=int(rng.integers(8))
            for i in idx:
                a=rng.random()*6.283;u=np.array([np.cos(a),np.sin(a)])
                P[n]=P[i]+u*4;P[i]-=u*4;V[n]=V[i]*.3+u*330;V[i]=V[i]*.3-u*330
                col[n]=c if n<40 else rng.integers(8);born[n]=f;rad[n]=r*.45;n+=1
            last=k==nb-1
            ev.append(dict(f=f,n=n,pts=pts,last=last))
            if last:
                burstf=f
                q=P[:n]-[CX,CY];d=np.linalg.norm(q,axis=1)[:,None]+1
                V[:n]=q/d*rng.uniform(350,1500,(n,1))+[0,-420]
        frames.append((P[:n].astype('f4').copy(),rad[:n].astype('f4').copy(),yu,yl,n))
    pickle.dump(dict(frames=frames,ev=ev,col=col,burst=burstf,goal=GOAL),open('sim.pkl','wb'))
    print(total/60,'s',n,'burst',burstf)
    for e in ev: 
        p,ra,a,b,m=frames[min(e['f']+35,total-1)]; print(e['f'],m,round(a),round(b),end=' | ')
main()
