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

# ══ 스테이지 선택 화면 (src/received/stage_select.png) ══
from PIL import Image, ImageDraw, ImageFont
os.makedirs(ROOT+'/assets/stage',exist_ok=True)
Q=cv2.imread(ROOT+'/src/received/stage_select.png').astype(np.float32);pg=grainer(A['paper_frame'][30:140,40:360,:3])
cream=np.median(Q[985:1040,700:850].reshape(-1,3),0)
def fill(im,m,col,amp=.8,s=1.5):
    a=np.clip(blur(m,s)*1.5,0,1)[...,None];return im*(1-a)+(col+pg(*m.shape)*amp)*a
def piece(b,t=34,op=2,col=None):
    c=Q[b[1]:b[3],b[0]:b[2]];m=np.abs(blur(c,.7)-(cream if col is None else col)).max(2)>t;m=ni.binary_closing(np.pad(m,8),iterations=3);l,n=ni.label(ni.binary_fill_holes(m));m=l==1+np.argmax(ni.sum(l>0,l,range(1,n+1)));m=ni.binary_opening(ni.binary_fill_holes(m),iterations=op)[8:-8,8:-8]
    return c.copy(),np.clip((blur(m,.8)-.45)*1.8,0,1)
rgba=lambda c,a:np.dstack([c,a*255])
# 타일: 숫자와 별을 지운 빈 타일
c,a=piece((144,416,330,606));OA=a;m=np.zeros(a.shape,bool);m[450-416:558-416,184-144:290-144]=True;save('stage/tile_open',trim(rgba(fill(c,m,np.median(c[100:104,42:130].reshape(-1,3),0)),a)))
c,a=Q[795:985,512:698].copy(),OA;m=np.zeros(a.shape,bool);m[830-795:888-795,566-512:642-512]=True;save('stage/tile_lock',trim(rgba(fill(c,m,np.median(c[96:99,42:130].reshape(-1,3),0),.5),a)))
c,a=piece((183,520,219,557),45,1);save('stage/star_on',trim(rgba(c,a)));c,a=piece((954,709,990,746),35,1);save('stage/star_off',trim(rgba(c,a)))
def circ(x,y,r):
    b=Q[y-r-2:y+r+3,x-r-2:x+r+3];yy,xx=np.mgrid[-r-2:r+3,-r-2:r+3];return rgba(b,np.clip(r-np.hypot(xx,yy)+.5,0,1))
save('stage/arrow',circ(1125,698,51));save('stage/dot_on',circ(551,1012,16));save('stage/dot_off',circ(598,1012,16))
# 숫자 0~9: 원본 숫자를 그대로 따서 1~50을 조합한다
for d,(x0,y0,x1,y1) in {1:(224,455,251,505),2:(402,454,442,505),3:(583,454,622,506),4:(764,454,802,505),5:(951,454,991,506),6:(219,644,256,694),7:(408,644,444,694),8:(582,642,620,694),9:(767,643,803,694),0:(966,644,1000,693)}.items():
    c=Q[y0-2:y0+52,x0-1:x1+1];al=np.clip((200-c[...,1])/130,0,1);k=(al>.9)[...,None];co=np.where(k,c,np.median(c[al>.9],0));save(f'stage/num_{d}',rgba(co,al))
# 배경: 타일·화살표·점을 지운 판
B_=Q.copy()
for x0,x1 in((14,150),(1062,1186)): B_[632:766,x0:x1]=B_[498:632,x0:x1]
yy,xx=np.mgrid[0:Q.shape[0],0:Q.shape[1]];m=(xx>140)&(xx<1066)&(yy>=415)&(yy<995)&~((xx<209)&(yy>963))&~((xx>985)&(yy>978));m|=(xx>525)&(xx<675)&(yy>985)&(yy<1040)
f=cream+pg(*m.shape)*.9;a=np.clip(blur(ni.binary_erosion(m,iterations=3),2.2),0,1)[...,None];B_=B_*(1-a)+f*a;save('stage/stage_bg',B_)
# ══ 버튼 글자 새기기: 휴대폰 글자 크기 설정과 상관없이 늘 맞는다 ══
def word(base,text,box_,out):
    im=Image.open(f'{ROOT}/assets/parts/{base}.png').convert('RGBA');z=4;x0,y0,x1,y1=box_;s=90
    while True:
        f=ImageFont.truetype(ROOT+'/src/fonts/Lobster-Regular.ttf',s*z);b=f.getbbox(text)
        if b[2]-b[0]<=(x1-x0)*z and b[3]-b[1]<=(y1-y0)*z:break
        s-=1
    M=Image.new('L',(im.width*z,im.height*z));ImageDraw.Draw(M).text((((x0+x1)*z-b[0]-b[2])/2,((y0+y1)*z-b[1]-b[3])/2),text,font=f,fill=255);M=np.array(M.resize(im.size,Image.LANCZOS),np.float32)/255
    n=np.array(im,np.float32);col=np.array([170,28,30.])+paper(*M.shape)[...,::-1]*1.1;n[...,:3]=n[...,:3]*(1-M[...,None])+col*M[...,None];Image.fromarray(np.clip(n,0,255).astype('uint8')).save(f'{ROOT}/assets/buttons/{out}.png')
word('start_blank','Next',(150,22,286,76),'next');word('start_blank','Resume',(150,16,304,84),'resume');word('blank','Home',(70,20,278,72),'home')

# ══ 앱 아이콘과 설치 버튼 ══
from PIL import ImageFilter
os.makedirs(ROOT+'/icons',exist_ok=True)
def app_icon(n,full):
    S=1024;im=Image.new('RGBA',(S,S));nv=Image.open(ROOT+'/assets/parts/navy_plain.png').convert('RGB').crop((40,10,300,270)).resize((S,S),Image.LANCZOS);im.paste(nv)
    k=.8 if full else 1.;c=S/2;d=ImageDraw.Draw(im)                       # 마스크형은 바깥이 잘려도 되게 가운데로 모은다
    pts=[(c+k*np.cos(t)*(405+30*abs(np.cos(4*t))),c+k*np.sin(t)*(405+30*abs(np.cos(4*t)))) for t in np.linspace(0,2*np.pi,721)]
    d.polygon([(x,y+16*k) for x,y in pts],fill=(18,34,62));d.polygon(pts,fill=(170,28,30));q=[(c+(x-c)*.945,c+(y-c)*.945) for x,y in pts]
    m=Image.new('L',(S,S));ImageDraw.Draw(m).polygon(q,fill=255);p=np.clip(np.array([248,228,192.])+paper(S//2,S//2)[...,::-1].repeat(2,0).repeat(2,1),0,255).astype('uint8');im.paste(Image.fromarray(p),(0,0),m)
    ck=Image.open(ROOT+'/assets/main/cake.png').convert('RGBA');w=int(690*k);h=w*ck.height//ck.width;ck=ck.resize((w,h),Image.LANCZOS).filter(ImageFilter.UnsharpMask(3,90,2))
    x,y=int(c-w/2),int(c-h/2-8*k);sh=Image.new('RGBA',(S,S));sh.paste((60,20,10,120),(x,y+int(14*k)),ck.split()[3]);im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)));im.alpha_composite(ck,(x,y))
    if not full:
        r=Image.new('L',(S,S));ImageDraw.Draw(r).rounded_rectangle((0,0,S-1,S-1),200,fill=255);im.putalpha(r)
    return im.resize((n,n),Image.LANCZOS)
app_icon(512,0).save(ROOT+'/icons/icon-512.png',optimize=True);app_icon(192,0).save(ROOT+'/icons/icon-192.png',optimize=True)
app_icon(512,1).convert('RGB').save(ROOT+'/icons/maskable-512.png',optimize=True);app_icon(180,1).convert('RGB').save(ROOT+'/icons/apple-touch-icon.png',optimize=True)
word('blank','Install App',(44,20,304,78),'install')
