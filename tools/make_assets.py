"""src/received(받은 원본) → assets/ 정리. 실행: python3 tools/make_assets.py
받은 그림은 여백만 잘라 그대로 쓴다. assets/parts 에는 게임에 필요해서 받은 그림을 잇거나 일부만 지운 조각이 들어간다."""
import os, numpy as np, cv2
from scipy import ndimage as ni
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));rng=np.random.default_rng(7)
blur=lambda a,s:cv2.GaussianBlur(np.asarray(a,np.float32),(0,0),s)
grow=lambda m,n:ni.binary_dilation(m,iterations=n)
def load(n): return cv2.imread(f'{ROOT}/src/received/{n}.png',cv2.IMREAD_UNCHANGED).astype(np.float32)
def save(n,im): cv2.imwrite(f'{ROOT}/assets/{n}.png',np.round(np.clip(im,0,255)).astype(np.uint8))
def trim(im,t=8):
    ys,xs=np.where(im[...,3]>t);return im[ys.min():ys.max()+1,xs.min():xs.max()+1]
MAP=dict(poster='main/poster',cake='main/cake',sparkle='main/sparkle',pie='props/pie',pie_rays='props/pie_rays',pitcher='props/pitcher',strawberry_bowl='props/strawberry_bowl',plate='props/plate',next_saucer='props/next_saucer',launcher_bowl='props/launcher_bowl',
  btn_start='buttons/start',btn_retry='buttons/retry',btn_menu='buttons/menu',btn_pause='buttons/pause',btn_sound='buttons/sound',bubble_strawberry='bubbles/strawberry',bubble_blueberry='bubbles/blueberry',bubble_lemon='bubbles/lemon',bubble_peach='bubbles/peach',bubble_fig='bubbles/fig',
  game_background='background/game_background',awning='background/awning',awning_short='background/awning_short',gingham='background/gingham',paper_frame='background/paper_frame',label_score='background/label_score',label_level='background/label_level',aim_dot='background/aim_dot',aim_path='background/aim_path')
A={k:trim(load(k)) for k in MAP}
for k,v in MAP.items(): save(v,A[k])
k=load('full_sheet')[162:322,500:660];k[...,3]=np.where(k[...,3]<60,0,k[...,3]);l,_=ni.label(k[...,3]>0);k[...,3]*=l==l[80,80];save('bubbles/kiwi',trim(k))      # 키위는 전체 시트에서 딴다
# 종이 결: 원본 조각을 무작위로 겹쳐 만든다
def grainer(P):
    H=P-blur(P,5)
    def f(h,w):
        n,st=40,20;wn=np.outer(np.hanning(n+2)[1:-1],np.hanning(n+2)[1:-1]);o=np.zeros((h+2*n,w+2*n,3));q=np.zeros((h+2*n,w+2*n,1))
        for y in range(0,h+n,st):
            for x in range(0,w+n,st):
                a,b=rng.integers(0,H.shape[0]-n),rng.integers(0,H.shape[1]-n);o[y:y+n,x:x+n]+=H[a:a+n,b:b+n]*wn[...,None];q[y:y+n,x:x+n]+=(wn**2)[...,None]
        return (o/np.sqrt(q+1e-6))[n:n+h,n:n+w].astype(np.float32)
    return f
paper=grainer(A['paper_frame'][30:140,40:360,:3])
def erase(im,m):                                       # 글자를 지우고 주변 종이색과 결로 메운다
    c=im[...,:3];k=(~grow(m,1)&(im[...,3]>250)&(c[...,1]>185)&(c[...,0]>140)).astype(np.float32);low=blur(c*k[...,None],10)/(blur(k,10)[...,None]+1e-4)
    a=np.clip(blur(m,1)*1.6,0,1)[...,None];o=im.copy();o[...,:3]=c*(1-a)+(low+paper(*m.shape)*.8)*a;return o
def redbox(im,x0,x1,y0,y1):
    c=im[...,:3];m=(c[...,2]-c[...,1]>55);b=np.zeros_like(m);b[y0:y1,x0:x1]=True;return grow(m&b,3)
s=A['btn_start'];save('parts/start_blank',erase(s,redbox(s,146,300,14,82)))
s=A['btn_menu'];save('parts/menu_blank',erase(s,redbox(s,140,285,14,74)));save('parts/blank',erase(s,redbox(s,78,285,14,74)))
# 다음 버블 받침: 블루베리를 걷어 낸 접시
s=A['next_saucer'].copy();h,w=s.shape[:2];yy,xx=np.mgrid[0:h,0:w];B=np.hypot(xx-51.5,yy-32)<34.5
rim=((xx-51.3)/50.5)**2+((yy-57.5)/19.5)**2;inn=((xx-51.3)/42)**2+((yy-57)/13.5)**2;cr=np.median(s[62:70,8:14,:3].reshape(-1,3),0)
f=np.full((h,w,3),cr,np.float32)+paper(h,w)*.7;f[np.abs(inn-1)<.07]=(140,105,85);f[(np.abs(rim-1)<.05)]=(80,65,60);s[...,:3]=np.where((B&(rim<1.05))[...,None],f,s[...,:3]);s[...,3]=np.where(B,np.where(rim<1.03,255,0),s[...,3]);s[...,:3]=np.where(B[...,None],blur(s[...,:3],.6),s[...,:3]);save('parts/saucer',s)
# 발사 그릇: 딸기를 걷어 낸 빈 그릇
s=A['launcher_bowl'].copy();h,w=s.shape[:2];yy,xx=np.mgrid[0:h,0:w];B=np.hypot(xx-61.5,yy-44.5)<46
rim=((xx-61.5)/60.5)**2+((yy-88)/17)**2;inn=((xx-61.5)/51)**2+((yy-88)/11.5)**2;br=np.median(s[84:92,14:24,:3].reshape(-1,3),0)
f=np.full((h,w,3),(172,205,235),np.float32)+paper(h,w)*.8;sh=np.clip((yy-78)/18,0,1)[...,None];f=np.where((inn<1)[...,None],br*(.8+.35*sh)+paper(h,w)*1.6,f);f[np.abs(inn-1)<.06]=(45,70,105);f[np.abs(rim-1)<.05]=(60,75,95)
s[...,:3]=np.where((B&(rim<1.05))[...,None],f,s[...,:3]);s[...,3]=np.where(B,np.where(rim<1.03,255,0),s[...,3]);s[...,:3]=np.where(B[...,None],blur(s[...,:3],.6),s[...,:3]);save('parts/bowl',s)
# 차양: 내려올 때 위가 비지 않게 같은 줄무늬를 위로 잇는다
s=A['awning'][8:];seg=s[4:20];up=np.concatenate([seg[::-1] if i%2 else seg for i in range(40)],0);b=np.repeat(np.median(seg,0)[None],up.shape[0],0);up=up*.45+b*.55;up[...,3]=255;s=s.copy();s[:14,:,3]=255;save('parts/awning_long',np.concatenate([up,s],0))
# 식탁보 한 무늬(좌우·상하로 이어짐)
s=load('gingham')[...,:3];x0,y0,px,py=13.5,14,77,71.5;save('parts/gingham_tile',cv2.remap(s,*np.meshgrid(np.float32(x0+(np.arange(154)+.5)*px/154-.5),np.float32(y0+(np.arange(144)+.5)*py/144-.5)),cv2.INTER_CUBIC))
# 게임 배경: 받은 배경을 2배 이상 키우고, 종이 부분만 세로로 늘려 게임판 비율에 맞춘다
G=load('game_background')[4:466,4:339];Z=3.2;g=cv2.resize(G,None,fx=Z,fy=Z,interpolation=cv2.INTER_LANCZOS4);a,b=int(92*Z),int(272*Z);add=int(94*Z)
m=g[a:b];lo=cv2.resize(blur(m,9),(g.shape[1],b-a+add),interpolation=cv2.INTER_CUBIC);gr=grainer(G[95:270,50:290,:3]);W=g.shape[1];tex=cv2.resize(gr(int((b-a+add)/Z)+1,int(W/Z)+1),(W,b-a+add),interpolation=cv2.INTER_CUBIC)
x0,x1=int(13.5*Z),int(321.5*Z);n=lo.copy();n[...,:3]+=tex;side=cv2.resize(m,(W,b-a+add));fx=np.clip(np.minimum(np.arange(W)-x0,x1-np.arange(W))/10,0,1)[None,:,None];n=side*(1-fx)+n*fx
fy=np.clip(np.minimum(np.arange(b-a+add),b-a+add-1-np.arange(b-a+add))/60,0,1)[:,None,None];edge=np.concatenate([m[:(b-a)//2],np.zeros((add,W,4),np.float32),m[(b-a)//2:]],0);n=edge*(1-fy)+n*fy
save('parts/board',np.concatenate([g[:a],n,g[b:]],0))
# 세로로 긴 종이 액자: 모서리와 테두리는 받은 그림 그대로 잇고, 안쪽은 같은 종이 결로 채운다
s=A['paper_frame'];h,w=s.shape[:2];c=34;mid=s[c:h-c];n=5;t=np.concatenate([mid[::-1] if i%2 else mid for i in range(n)],0)
lo=np.median(mid[:,40:-40,:3].reshape(-1,3),0);fx=np.clip((np.minimum(np.arange(w),w-1-np.arange(w))-26)/14,0,1)[None,:,None];t[...,:3]=t[...,:3]*(1-fx)+(lo+paper(t.shape[0],w))*fx
top,bot=s[:c].copy(),s[h-c:].copy();o=np.concatenate([top,t,bot],0);save('parts/frame_tall',o)
