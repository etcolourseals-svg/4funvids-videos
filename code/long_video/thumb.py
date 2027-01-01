from scenes import *
s=skia.Surface(1280,720);c=s.getCanvas();B=['#f0203c','#18c940','#2a48f5'];h=14
lp=[skia.Path() for _ in B]
for i,y in enumerate(range(0,720,h)):lp[i%3].addRect(skia.Rect(0,y,1280,y+h))
for i in range(3):c.drawPath(lp[i],P(B[i]))
for i in range(3):
    x=230+i*410;y=270;c.drawCircle(x,y,186,P('#f0c8a4'));c.save();p=skia.Path();p.addCircle(x,y,186);c.clipPath(p,True);c.drawPath(lp[i],P(B[i]));c.restore()
c.drawRect(skia.Rect(0,500,1280,720),P('#0b0c16'));text(c,'SAME COLOR?!',640,655,150,'#ffe15a')
s.makeImageSnapshot().save('thumbnail.png')
