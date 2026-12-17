import cv2,os,glob,subprocess
S=1080
th=cv2.resize(cv2.imread('/home/claude/thumb/divot-days-golf-thumbnail.png'),(S,S),interpolation=cv2.INTER_AREA)
def ld(d,a,b):return [cv2.imread(f'{d}/{i:04d}.jpg') for i in range(a,b)]
s1=ld('s1',8,104);s2=ld('s2',0,78);s3=ld('s3',0,len(os.listdir('s3')))
intro=[]
for i in range(30):
    z=1+0.04*i/45;M=cv2.getRotationMatrix2D((S/2,S/2),0,z);intro.append(cv2.warpAffine(th,M,(S,S),borderMode=cv2.BORDER_REFLECT))
def xf(A,B,n):
    out=A[:-n]
    for i in range(n):
        t=(i+1)/(n+1);out.append(cv2.addWeighted(A[len(A)-n+i],1-t,B[i],t,0))
    return out+B[n:]
v=xf(intro,s1,14);v=xf(v,s2,6);v=xf(v,s3,6)
os.makedirs('out',exist_ok=True)
for f in glob.glob('out/*.jpg'):os.remove(f)
for i,f in enumerate(v):cv2.imwrite(f'out/{i:04d}.jpg',f,[cv2.IMWRITE_JPEG_QUALITY,95])
print(len(v),len(v)/60)
subprocess.run(['ffmpeg','-y','-loglevel','error','-framerate','60','-i','out/%04d.jpg','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart','divot-days-golf-animated-thumbnail.mp4'],check=True)
print(os.path.getsize('divot-days-golf-animated-thumbnail.mp4'))
