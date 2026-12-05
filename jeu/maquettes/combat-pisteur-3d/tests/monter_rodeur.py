import os, subprocess
from PIL import Image, ImageDraw, ImageFont
f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',26)
f2=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',20)
clips=[('/tmp/rod/film2',78,"Il court vers le Pisteur et mord"),('/tmp/rod/film1b',96,"Il se ramasse, bondit et le plaque au sol")]
k=0; L=open('/tmp/rod/m/liste.txt','w')
for vitesse,dur in (("vitesse réelle",1/30),("au ralenti",1/10)):
    for d0,n,titre in clips:
        for i in range(n):
            S=Image.new('RGB',(1320,660),(20,22,28)); d=ImageDraw.Draw(S)
            im=Image.open('%s/f%03d.png'%(d0,i)).convert('RGB').resize((1320,600),Image.LANCZOS)
            S.paste(im,(0,60)); d.text((20,16),titre,fill=(255,230,120),font=f)
            d.text((1300-d.textlength(vitesse,font=f2),20),vitesse,fill='white',font=f2)
            S.save('/tmp/rod/m/%04d.png'%k); L.write("file '%04d.png'\nduration %f\n"%(k,dur)); k+=1
L.write("file '%04d.png'\n"%(k-1)); L.close()
subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i','/tmp/rod/m/liste.txt','-vf','fps=30,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','21','/tmp/rod/rodeur-nouveaux-mouvements.mp4'],check=True)
print('ok',k)
