import numpy as np,pickle
from scipy.signal import butter,sosfilt
from scipy.io import wavfile
D=pickle.load(open('washer.pkl','rb'));SR=48000;T=len(D['frames'])/60;N=int(T*SR);m=np.zeros((N+SR*2,2));g=np.random.default_rng(1)
def add(x,t,v=1,pan=0):
    i=int(t*SR);k=min(len(x),len(m)-i);m[i:i+k,0]+=x[:k]*v*(1-max(pan,0));m[i:i+k,1]+=x[:k]*v*(1+min(pan,0))
def tt(d):return np.arange(int(d*SR))/SR
def nz(d,lo,hi,dec):
    t=tt(d);return sosfilt(butter(2,[lo,hi],'band',fs=SR,output='sos'),g.normal(size=len(t)))*np.exp(-t/dec)
def pluck(f):
    t=tt(.5);return(np.sin(6.2832*f*t)+.35*np.sin(6.2832*3.93*f*t)*np.exp(-t/.03))*np.exp(-t/.11)*np.minimum(t/.002,1)
sc=[0,2,4,7,9]
for k,e in enumerate(D['ev']):
    t0=e['f']/60;t=tt(.3)
    add(np.sin(6.2832*(55*t+75*.03*(1-np.exp(-t/.03))))*np.exp(-t/.07),t0,.75)
    w=nz(.45,180,1500,.13);add(w*np.minimum(tt(.45)/.03,1),t0-.05,.55)
    c=min(9,1+len(e['pts'])//2)
    for j in range(c):
        d=k+j;add(pluck(330*2**((12*(d//5)+sc[d%5])/12/1.0 if d<15 else (24+12+sc[d%5])/12)),t0+.05+j*.032,.17,g.uniform(-.5,.5))
    for j in range(min(40,e['n']//12)):add(nz(.03,1800,6500,.006),t0+.1+g.exponential(.14),.07,g.uniform(-.8,.8))
    if e['last']:
        add(nz(.9,60,3500,.16),t0,1.3);t=tt(.6);add(np.sin(6.2832*(40*t+160*.09*(1-np.exp(-t/.09))))*np.exp(-t/.2),t0,1)
        add(nz(1.5,500,6000,.45),t0+.03,.6)
        for j,(h,d) in enumerate(((440,.22),(415.3,.22),(392,.22),(369.99,.6))):
            x=tt(d);w=np.sin(6.2832*np.cumsum(h*(1+.014*np.sin(6.28*6*x)))/SR);add((w+.3*np.sin(3*6.2832*h*x))*np.minimum(x/.02,1)*np.minimum((d-x)/.06,1),t0+.7+j*.24,.24)
bt=D['burst']/60;x=np.arange(int(bt*SR))/SR;rp=np.interp(x,np.arange(len(D['frames'])-1)/60,np.diff([q[2] for q in D['frames']])*60);ph=np.cumsum(42+9*rp)/SR;hum=(np.sin(6.2832*ph)+.4*np.sin(12.566*ph)+.2*np.sin(25.13*ph))*(.05+.016*rp)*np.minimum(x/.3,1);m[:len(hum)]+=hum[:,None]
m=m[:N];m=np.tanh(m*1.1);m*=.89/abs(m).max();m[-2400:]*=np.linspace(1,0,2400)[:,None]
wavfile.write('washer.wav',SR,(m*32767).astype('i2'))
