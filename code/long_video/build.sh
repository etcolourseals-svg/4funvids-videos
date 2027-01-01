set -e
python3 - 2>/dev/null <<'P'
from scenes import ORDER
import subprocess
t=0;ch=[];N=dict(intro='How many will fool you?',hourglass='Inside Out',tusi='The Rolling Circle',shark='Shark Chomp',drift='The Crooked Path',pendulum='Pendulum Wave',feet='The Walking Blocks',peacock='Peacock Fans',munker='What Color Are the Balls?',ebb='The Growing Ball',times='Math Makes Art',iris='Double Iris',mib='The Vanishing Dots',cafe='The Crooked Wall',balloon='Balloon Pump',spiro='Three Arms, One Pen',lilac='The Green Ghost',volcano='Volcano Kaboom',spiral='The Final Test',outro='Your score')
with open('list.txt','w') as f:
    for n,d in ORDER:
        r=int(subprocess.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=nb_frames','-of','csv=p=0',f'parts/{n}.mp4']));assert abs(r-d*60)<=2,(n,r,d*60)
        f.write(f"file 'parts/{n}.mp4'\n");ch.append(f'{int(t//60)}:{int(t%60):02d} {N[n]}');t+=d
c=[x for x in ch if 'How many' not in x]
open('chapters.txt','w').write('\n'.join(['0:00 Illusion 1: Inside Out']+ch[2:-1]))
P
ffmpeg -v error -y -f concat -safe 0 -i list.txt -i music.wav -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart 10_illusions.mp4
ffprobe -v error -show_entries format=duration,size:stream=codec_name,width,height,duration,nb_frames -of compact 10_illusions.mp4; cat chapters.txt
