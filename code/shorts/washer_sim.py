import numpy as np,pickle
from numba import njit
r=12.4;TARGET=[2,3,5,8,13,21,34,54,86,135,205,305,440,640,999];GOAL=1000
BE=[44]
for i in range(14):BE.append(BE[-1]+int(75-i*1.1))
@njit(cache=True)
def step(P,V,rad,n,a0,om,burst,dt,sub):
    h=dt/sub;cs=26.;W=100;H=100;head=np.empty(W*H,np.int64);nxt=np.empty(n,np.int64);Q=np.empty((n,2))
    for s in range(sub):
        ang=a0+om*h*(s+1)
        for i in range(n):V[i,1]+=1700.*h;Q[i]=P[i];P[i]+=V[i]*h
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
            if not burst:
                for i in range(n):
                    dx=P[i,0]-540.;dy=P[i,1]-1060.;d=np.sqrt(dx*dx+dy*dy)+1e-6
                    if d>300.:
                        for k in range(4):
                            b=ang+k*1.5707963;ux=np.cos(b);uy=np.sin(b);l=min(max(dx*ux+dy*uy,345.),455.);ex=dx-ux*l;ey=dy-uy*l;q=np.sqrt(ex*ex+ey*ey)+1e-6;m=rad[i]+12+(l-345.)*.10
                            if q<m:e=min(m-q,14.)/q;P[i,0]+=ex*e;P[i,1]+=ey*e
                    dx=P[i,0]-540.;dy=P[i,1]-1060.;d=np.sqrt(dx*dx+dy*dy)+1e-6;m=455.-rad[i]
                    if d>m:
                        P[i,0]=540.+dx*m/d;P[i,1]=1060.+dy*m/d
                        if it==0:
                            w=.25*om*h;P[i,0]-=dy*w;P[i,1]+=dx*w
        for i in range(n):
            vx=(P[i,0]-Q[i,0])/h;vy=(P[i,1]-Q[i,1])/h;k=min(1.,(2600. if burst else 1500.)/(np.sqrt(vx*vx+vy*vy)+1e-6))*.9995;V[i,0]=vx*k;V[i,1]=vy*k
rng=np.random.default_rng(21);N=1100;P=np.zeros((N,2));V=np.zeros((N,2));rad=np.full(N,r);born=np.full(N,-99);col=np.zeros(N,int)
n=1;P[0]=(600,900);col[0]=2;ang=0.3;fr=[];ev=[];B=None;tot=BE[-1]+115
for f in range(tot):
    k=int(np.argmin([abs(f-b) for b in BE]));ph=f-BE[k];om=2.0+.06*k+(5.2*np.exp(-((ph+3)/9.)**2))
    if B is not None:om=7*np.exp(-(f-B)/40)
    rad[:n]=np.minimum(r,r*(.45+.55*(f-born[:n])/12));step(P,V,rad,n,ang,om,B is not None,1/60,8);ang+=om/60
    if ph==0 and B is None:
        d=455-np.linalg.norm(P[:n]-[540,1060],axis=1);idx=np.argsort(d+rng.random(n)*60)[:TARGET[k]-n];pts=P[idx].copy();c=int(rng.integers(8))
        for i in idx:
            a=rng.random()*6.283;u=np.array([np.cos(a),np.sin(a)]);P[n]=P[i]+u*4;P[i]-=u*4;V[n]=V[i]*.7+u*260;V[i]=V[i]*.7-u*260
            col[n]=c if n<40 else rng.integers(8);born[n]=f;rad[n]=r*.45;n+=1
        ev.append(dict(f=f,n=n,pts=pts,last=k==14))
        if k==14:
            B=f;q=P[:n]-[540,1060];d=np.linalg.norm(q,axis=1)[:,None]+1;V[:n]=(q/d+np.stack([-q[:,1],q[:,0]],1)/d*.6)*rng.uniform(400,1700,(n,1))+[0,-420]
    fr.append((P[:n].astype('f4').copy(),rad[:n].astype('f4').copy(),ang,0,n))
pickle.dump(dict(frames=fr,ev=ev,col=col,burst=B,goal=GOAL),open('washer.pkl','wb'));print(tot,n,B)
