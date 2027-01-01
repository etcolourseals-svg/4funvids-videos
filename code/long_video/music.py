import numpy as np,subprocess,os
from scipy.io import wavfile
from scipy.signal import butter,sosfilt
from scenes import ORDER,REV,CD
SR=48000;T=sum(d for _,d in ORDER);N=int(T*SR);m=np.zeros((N+SR*4,2),'f4');sfx=np.zeros_like(m);g=np.random.default_rng(4)
def add(b,x,t,v,p=0):
    i=int(t*SR);k=min(len(x),len(b)-i)
    if k>0:b[i:i+k,0]+=x[:k]*v*(1-max(p,0));b[i:i+k,1]+=x[:k]*v*(1+min(p,0))
mf=lambda n:440*2**((n-69)/12)
tt=lambda d:np.arange(int(d*SR))/SR
def pad(n,d):
    t=tt(d+2.5);f=mf(n);e=np.minimum(t/1.8,1)*np.minimum((d+2.5-t)/2.5,1)
    return(sum(np.sin(6.28318*f*dt*t+i)for i,dt in enumerate((.9975,1,1.003)))/3+.22*np.sin(6.28318*2*f*t))*e
def bell(n):
    t=tt(1.8);f=mf(n);return(np.sin(6.28318*f*t)+.3*np.sin(6.28318*4*f*t)*np.exp(-t/.08))*np.exp(-t/.5)*np.minimum(t/.004,1)
def bass(n):t=tt(.9);return np.sin(6.28318*mf(n)*t)*np.exp(-t/.35)*np.minimum(t/.01,1)
PR=[[(57,60,64,67),(53,57,60,64),(48,55,60,64),(55,59,62,67)],[(50,57,60,65),(55,59,62,65),(48,55,59,64),(57,60,64,67)],[(52,59,62,67),(48,55,59,64),(50,57,62,66),(55,59,62,69)]]
pc={};bc={};bar=60/84*4;k=0
while k*bar<T:
    ch=PR[(k//16)%3][k%4];t0=k*bar
    for j,n in enumerate(ch):
        if n not in pc:pc[n]=pad(n,bar)
        add(m,pc[n],t0,.085,(-.5,.5,-.25,.25)[j])
    for q in(0,2.5):
        b=ch[0]-12;bc.setdefault(('b',b),bass(b));add(m,bc[('b',b)],t0+q*bar/4,.20)
    for s in range(8):
        if g.random()<(.45 if (k//8)%2 else .7):
            n=ch[[0,2,1,3,2,1,3,2][s]]+12+(12 if g.random()<.2 else 0);bc.setdefault(n,bell(n));add(m,bc[n],t0+s*bar/8,.075,g.uniform(-.6,.6));add(m,bc[n],t0+s*bar/8+bar*3/16,.026,g.uniform(-.8,.8))
    k+=1
t=0;duck=np.ones(len(m),'f4')
for name,d in ORDER:
    w=tt(.9);x=sosfilt(butter(2,[300,2600],'band',fs=SR,output='sos'),g.normal(size=len(w)))*np.sin(np.pi*w/.9)**2
    if t>1:add(sfx,x,t-.45,.16)
    if name in REV:
        for j,n in enumerate((72,76,79,84)):add(sfx,bell(n),t+REV[name]+j*.07,.15)
    if name=='pendulum':
        for i in range(17):
            n=[60,62,64,67,69][i%5]+12*(i//5);b=bell(n)[:SR//2]*np.exp(-tt(.5)/.12)
            for h in range(1,22+i):add(sfx,b,t+h*42/(22+i),.045,i/8-1)
    if name in CD:
        r=subprocess.run(['ffmpeg','-v','error','-i',f'c_{name}.mp4','-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True,check=True).stdout;a=np.frombuffer(r,'f4').reshape(-1,2);i=int(t*SR);a=a[:int(d*SR)];sfx[i:i+len(a)]+=a*.62;duck[i:i+int(d*SR)]=.45
    t+=d
L=SR;c=np.cumsum(np.concatenate([np.ones(L,'f4'),duck]),dtype='f8');duck=((c[L:]-c[:-L])/L)[:len(m)]
o=(m*duck[:,None]*1.5+sfx)[:N];fa=np.ones(N);fa[:SR]=np.linspace(0,1,SR);fa[-3*SR:]=np.linspace(1,0,3*SR);o*=fa[:,None];o=np.tanh(o*1.25);o*=.89/abs(o).max()
wavfile.write('music.wav',SR,(o*32767).astype('i2'));print(T,N/SR)
