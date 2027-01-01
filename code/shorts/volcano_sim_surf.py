def surf(x,L):
    d=x-540.;a=abs(d);s=1. if d>0 else -1.
    if a<170.:
        u=d/170.;b=1290-120*u*u;t=L-30*(1-u*u)
        if t<b:return t,60*u/170.
        return b,-240*u/170.
    return 1170+.55*(a-170),.55*s
