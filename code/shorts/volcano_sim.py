import numpy as np,pickle
from numba import njit
r=10.3;TARGET=[2,3,5,8,13,21,34,55,90,145,230,350,520,760,1043];GOAL=1000
BE=[40];
for i in range(14):BE.append(BE[-1]+int(76-i*1.2))
@njit(cache=True)
def surf(x,L):
    d=x-540.;a=abs(d);s=1. if d>0 else -1.
    if a<170.:
        u=d/170.;b=1290-120*u*u;t=L-30*(1-u*u)
        if t<b:return t,60*u/170.
        return b,-240*u/170.
    return 1170+.55*(a-170),.55*s
@njit(cache=True)
def step(P,V,rad,n,L0,L1,burst,dt,sub):
    h=dt/sub;cs=22.;W=110;H=110;head=np.empty(W*H,np.int64);nxt=np.empty(n,np.int64);Q=np.empty((n,2))
    for s in range(sub):
        L=L0+(L1-L0)*(s+1)/sub
        for i in range(n):
            V[i,1]+=1700.*h;Q[i]=P[i];P[i]+=V[i]*h
        head[:]=-1
        for i in range(n):
            gx=min(max(int((P[i,0]+600)/cs),0),W-1);gy=min(max(int((P[i,1]+200)/cs),0),H-1);nxt[i]=head[gy*W+gx];head[gy*W+gx]=i
        for it in range(4):
            for i in range(n):
                gx=min(max(int((P[i,0]+600)/cs),0),W-1);gy=min(max(int((P[i,1]+200)/cs),0),H-1)
                for yy in range(max(gy-1,0),min(gy+2,H)):
                    for xx in range(max(gx-1,0),min(gx+2,W)):
                        j=head[yy*W+xx]
                        while j>=0:
                            if j>i:
                                dx=P[i,0]-P[j,0];dy=P[i,1]-P[j,1];d2=dx*dx+dy*dy;m=rad[i]+rad[j]
                                if d2<m*m:
                                    d=np.sqrt(d2)+1e-6;c=.45*(m-d)/d;P[i,0]+=dx*c;P[i,1]+=dy*c;P[j,0]-=dx*c;P[j,1]-=dy*c
                            j=nxt[j]
            for i in range(n):
                if (not burst) or abs(P[i,0]-540)<400:
                    y,sl=surf(P[i,0],L);k=1/np.sqrt(1+sl*sl);dd=(y-P[i,1])*k
                    if dd<rad[i] and (not burst or dd>-60):
                        e=min(rad[i]-dd,16.);P[i,0]+=sl*k*e;P[i,1]-=k*e
                if not burst:
                    dx=P[i,0]-540.;dy=P[i,1]-1060.;d=np.sqrt(dx*dx+dy*dy)+1e-6;m=455.-rad[i]
                    if d>m:P[i,0]=540.+dx*m/d;P[i,1]=1060.+dy*m/d
        for i in range(n):
            vx=(P[i,0]-Q[i,0])/h;vy=(P[i,1]-Q[i,1])/h;k=min(1.,(2600. if burst else 1280.)/(np.sqrt(vx*vx+vy*vy)+1e-6))*.9995;V[i,0]=vx*k;V[i,1]=vy*k
rng=np.random.default_rng(11);N=1200;P=np.zeros((N,2));V=np.zeros((N,2));rad=np.full(N,r);born=np.full(N,-99);col=np.zeros(N,int)
n=1;P[0]=(560,800);col[0]=5;L=1330.;fr=[];ev=[];B=None;tot=BE[-1]+112
for f in range(tot):
    k=int(np.argmin([abs(f-b) for b in BE]));ph=f-BE[k]
    nl=1330. if ph<-7 or ph>34 else 1330-175*((ph+7)/7)**1.5 if ph<=0 else 1155+175*(ph/34)**1.3
    if B is not None:nl=1150+12*np.sin(f*.5)
    rad[:n]=np.minimum(r,r*(.45+.55*(f-born[:n])/12));step(P,V,rad,n,L,nl,B is not None,1/60,8);L=nl
    if ph==0 and B is None:
        d=np.array([surf(P[i,0],L)[0]-P[i,1]+.35*abs(P[i,0]-540) for i in range(n)]);idx=np.argsort(d+rng.random(n)*40)[:TARGET[k]-n];pts=P[idx].copy();c=int(rng.integers(8))
        q=np.array([surf(P[i,0],L)[0]-P[i,1]<70 and abs(P[i,0]-540)>165 for i in range(n)])
        w=np.nonzero(q)[0];V[w,1]-=rng.uniform(450,900,len(w));V[w,0]+=np.sign(540-P[w,0])*rng.uniform(150,420,len(w))
        for i in idx:
            a=rng.random()*6.283;u=np.array([np.cos(a),np.sin(a)]);P[n]=P[i]+u*4;P[i]-=u*4
            V[n]=V[i]*.8+u*200;V[i]=V[i]*.8-u*200;col[n]=c if n<40 else rng.integers(8);born[n]=f;rad[n]=r*.45;n+=1
        ev.append(dict(f=f,n=n,pts=pts,last=k==14))
        if k==14:
            B=f;q=P[:n]-[540,1250];d=np.linalg.norm(q,axis=1)[:,None]+1;V[:n]=q/d*rng.uniform(500,1900,(n,1))+[0,-350]
    fr.append((P[:n].astype('f4').copy(),rad[:n].astype('f4').copy(),L,0,n))
pickle.dump(dict(frames=fr,ev=ev,col=col,burst=B,goal=GOAL),open('volcano.pkl','wb'));print(tot/60,n,B,BE)
