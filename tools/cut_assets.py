"""src/original.png 에서 누끼를 따서 assets/ 에 넣는다. 실행: python3 tools/cut_assets.py
픽셀은 원본 그대로 쓰고, 글자·버블을 지운 자리만 원본의 다른 부분 질감으로 메운다."""
import os, numpy as np, cv2
from scipy import ndimage as ni
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S=cv2.imread(ROOT+'/src/original.png')[...,:3].astype(np.float32)      # BGR
rng=np.random.default_rng(7)
def save(name,rgb,a=None):
    p=f'{ROOT}/assets/{name}.png';os.makedirs(os.path.dirname(p),exist_ok=True)
    im=np.clip(rgb,0,255)
    if a is not None: im=np.dstack([im,np.clip(a,0,1)*255])
    cv2.imwrite(p,np.round(im).astype(np.uint8))
blur=lambda a,s:cv2.GaussianBlur(a.astype(np.float32),(0,0),s)
def biggest(m,fill=True):
    l,n=ni.label(m)
    m=l==1+np.argmax(ni.sum(m,l,range(1,n+1)))
    return ni.binary_fill_holes(m) if fill else m
def crop(b): return S[b[1]:b[3],b[0]:b[2]].copy()
def soft(m,shrink=.6): return np.clip((blur(m,.9)-.5)*1.6+.5-shrink*.35,0,1)
def bleed(im,a):                                      # 가장자리에 남은 배경색을 안쪽 색으로 바꿔 테두리 얼룩을 없앤다
    core=a>.97;i=ni.distance_transform_edt(~core,return_distances=False,return_indices=True);o=im[i[0],i[1]];return np.where(core[...,None],im,o)
def out(name,b,m,shrink=.6):
    im=crop(b);a=soft(m,shrink);save(name,bleed(im,a),a)
def on_cream(b,t=26,close=2):                          # 크림색 종이 위 물체
    im=crop(b);bgc=np.median(np.concatenate([im[:3].reshape(-1,3),im[-3:].reshape(-1,3)]),0)
    m=np.abs(blur(im,.6)-bgc).max(2)>t
    m=np.pad(m,12);m=ni.binary_closing(m,iterations=close+1);m=biggest(m);m=ni.binary_opening(m,iterations=2);return biggest(m)[12:-12,12:-12]
def on_navy(b,close=2):                                # 남색 위 크림·빨강 물체
    im=blur(crop(b),1.0);m=(im[...,2]>135);m=ni.binary_opening(m,iterations=1);m=ni.binary_closing(np.pad(m,12),iterations=close);return ni.binary_opening(biggest(m),iterations=2)[12:-12,12:-12]
# 종이 질감 조각: 지운 자리의 결을 채운다
P=crop((1180,725,1380,850));PH=P-cv2.GaussianBlur(P,(0,0),6)
def grain(h,w,wrap=False):                             # 결 조각을 무작위로 겹쳐 반복 무늬가 보이지 않게 한다
    n,st=48,24;wn=np.outer(np.hanning(n+2)[1:-1],np.hanning(n+2)[1:-1]);H,W=(h,w) if wrap else (h+n*2,w+n*2);o=np.zeros((H,W,3));q=np.zeros((H,W,1))
    for y in range(0,H,st):
        for x in range(0,W,st):
            if not wrap and(y+n>H or x+n>W):continue
            a,b=rng.integers(0,PH.shape[0]-n),rng.integers(0,PH.shape[1]-n);iy,ix=np.ix_((np.arange(n)+y)%H,(np.arange(n)+x)%W)
            o[iy,ix]+=PH[a:a+n,b:b+n]*wn[...,None];q[iy,ix]+=(wn**2)[...,None]
    o=o/np.sqrt(q+1e-6);return (o if wrap else o[n:n+h,n:n+w]).astype(np.float32)
def erase(im,m,sig=9):                                 # m 자리를 주변 색 + 종이 결로 메운다
    k=(~m&(im[...,1]>178)&(im[...,2]>205)).astype(np.float32);den=blur(k,sig)[...,None]+1e-4;low=blur(im*k[...,None],sig)/den;f=low+grain(*m.shape);a=blur(m,1.1)[...,None];a=np.clip(a*1.6,0,1);return im*(1-a)+f*a
red=lambda im:(im[...,2]-im[...,1]>62)&(im[...,1]<150)
grow=lambda m,n:ni.binary_dilation(m,iterations=n)

# ── 버블 6종
for n,b in dict(strawberry=(1160,378,1286,502),blueberry=(1282,378,1404,502),lemon=(1400,378,1526,502),kiwi=(1160,497,1288,620),peach=(1280,497,1406,622),fig=(1399,497,1524,622)).items():
    m=on_cream(b,30,3);m=cv2.morphologyEx(np.pad(m,30).astype(np.uint8),cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(61,61)))[30:-30,30:-30]>0;ys,xs=np.where(m);x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1;c=(b[0]+x0-2,b[1]+y0-2,b[0]+x1+2,b[1]+y1+2)
    out('bubbles/'+n,c,np.pad(m[y0:y1,x0:x1],2),.9);print(n,x1-x0,y1-y0)
# ── 버튼
B=dict(start=(1164,62,1436,158),retry=(1176,157,1414,226),menu=(1176,225,1414,293),pause=(1434,114,1516,196),sound=(1434,200,1516,282))
for n,b in B.items():
    m=on_cream(b,48 if n in('pause','sound') else 40,4);out('buttons/'+n,b,m)
    if n in('start','menu'):                           # 글자만 지운 빈 버튼(아이콘은 남김)
        im=crop(b);r=red(im);cut=(1268 if n=='start' else 1276)-b[0];r[:,:cut]=False;ty=(78,128) if n=='start' else (238,274);r[:ty[0]-b[1]]=False;r[ty[1]-b[1]:]=False;r[:,1372-b[0]:]=False
        a=soft(m);save(f'buttons/{n}_blank',bleed(erase(im,grow(r,4)),a),a)
        if n=='menu': r=red(im);r[:ty[0]-b[1]]=False;r[ty[1]-b[1]:]=False;r[:,:1228-b[0]]=False;r[:,1372-b[0]:]=False;save('buttons/blank',bleed(erase(im,grow(r,4)),a),a)
# ── 메인 화면 포스터와 그 안의 요소
save('main/poster',crop((8,2,530,1022)))
out('main/title',(30,60,510,440),on_navy((30,60,510,440),2))
out('main/ribbon',(56,422,508,560),on_navy((56,422,508,560),3))
b=(24,512,516,862);im=crop(b).astype(np.uint8);g=np.full(im.shape[:2],cv2.GC_PR_BGD,np.uint8)
yy,xx=np.mgrid[b[1]:b[3],b[0]:b[2]]
plate=((xx-268.5)/240)**2+((yy-766)/77)**2;g[plate<1.0]=cv2.GC_PR_FGD;g[plate<.9]=cv2.GC_FGD;g[(plate>1.03)&(yy>770)]=cv2.GC_BGD
g[(yy>600)&(yy<800)&(xx>150)&(xx<430)&(yy>600+(xx-150)*.12)]=cv2.GC_FGD;g[(yy<700)&((xx<44)|(xx>462))]=cv2.GC_BGD
hs=(S[b[1]:b[3],b[0]:b[2],2]>150);g[(g==cv2.GC_PR_BGD)&hs&(xx>140)&(xx<452)&(yy>545)]=cv2.GC_PR_FGD
B_,G_,R_=[blur(S[b[1]:b[3],b[0]:b[2]],.6)[...,i] for i in range(3)]
g[((xx-337)/31)**2+((yy-568)/42)**2<1]=cv2.GC_FGD;g[((xx-110)/31)**2+((yy-712)/38)**2<1]=cv2.GC_FGD
leaf=(G_>B_+22)&(G_>70)&(((xx>370)&(xx<434)&(yy>536)&(yy<590))|((xx>44)&(xx<130)&(yy>640)&(yy<715)));leaf=ni.binary_closing(ni.binary_opening(leaf),iterations=2);g[leaf]=cv2.GC_FGD
cv2.grabCut(im,g,None,np.zeros((1,65)),np.zeros((1,65)),6,cv2.GC_INIT_WITH_MASK);m=(g==1)|(g==3);m=biggest(ni.binary_opening(ni.binary_closing(m|leaf,iterations=2),iterations=1)|leaf);out('main/cake',b,m)
for i,(x,y,r) in enumerate([(461,121,42),(69,198,26),(95,421,26),(462,576,28)]):   # 반짝이: 남색보다 밝은 만큼만 남긴다
    b=(x-r,y-r,x+r+1,y+r+1);im=crop(b);yy,xx=np.mgrid[-r:r+1,-r:r+1];near=np.minimum(np.abs(xx),np.abs(yy))<2.6+5*(np.hypot(xx,yy)<9)
    save(f'main/sparkle{i+1}',np.full_like(im,1)*np.array([168,214,246]),np.clip((blur(im,.4)[...,2]-105)/110,0,1)*blur(near,.7))
# ── 배경·장식
save('background/gingham',crop((1424,739,1488,804)))
b=(1163,700,1402,870);m=on_cream(b,46,3);out('background/paper_frame',b,m)
b=(1164,874,1350,918);im=crop(b);m=on_cream(b,20,2);out('background/awning_sample',b,m)
b=(1314,868,1526,1000);out('background/pie',b,on_cream(b,24,4))
Hs=(562,28,746,116);Hl=(980,26,1108,114)
for n,b,ys,tx in(('score',Hs,66,(624,690)),('level',Hl,66,(1010,1078))):
    m=on_navy(b,3);im=crop(b);a=soft(m);r=grow(red(blur(im,.5)),4)&ni.binary_erosion(m,iterations=3)
    k=r.copy();k[:ys-b[1]]=False;e=np.zeros_like(r);e[40-b[1]:67-b[1],tx[0]-b[0]:tx[1]-b[0]]=True;r=r|grow((im[...,1]<165)&e,3)
    save(f'background/label_{n}',bleed(erase(im,k),a),a)
    save(f'background/label_{n}_blank',bleed(erase(im,r),a),a)
# 종이 타일(좌우·상하 이어짐)
save('background/paper',np.array([176,216,244.])+grain(240,360,True))

# ── 게임 화면 배경판 (601×998, 원본 좌표 535~1136, 12~1010)
G=S.copy()
for b,ys in((Hs,66),(Hl,66)):
    im=crop(b);r=grow(red(blur(im,.5)),4)&ni.binary_erosion(on_navy(b,3),iterations=3);r[:ys-b[1]]=False;G[b[1]:b[3],b[0]:b[2]]=erase(im,r)
X0,X1=535,1136
# 차양: 접시 아래쪽 줄부터는 원본, 그 위는 같은 줄무늬를 위로 이어 붙인다
aw=G[138:166,X0:X1].copy();R=blur(aw,.6)[...,2];am=R>132;am[:10]=True;am=ni.binary_fill_holes(ni.binary_opening(ni.binary_closing(am,iterations=1),iterations=2)|(np.arange(28)[:,None]<10))
seg=G[137:147,X0:X1];up=np.concatenate([seg[::-1] if i%2 else seg for i in range(66)],0)[-640:]
nz=grain(up.shape[0],up.shape[1])*.8;base=ni.gaussian_filter1d(ni.median_filter(np.median(seg,0),(9,1)),.7,axis=0)[None];up=base*.85+up*.15+nz
a=np.concatenate([np.ones((up.shape[0],X1-X0)),soft(am,.4)],0);save('background/awning',bleed(np.concatenate([up,aw],0),a),a)
# 버블이 있던 자리: 틈으로 보이는 푸른 안개색을 이어 부드럽게 채우고 종이 결을 얹는다
F=G[166:700,551:1121].copy();h,w=F.shape[:2];yy,xx=np.mgrid[166:700,551:1121]
sat=F.max(2)-F.min(2);mk=np.zeros((h,w),bool);mk[:396]=True
low_y=[(700,166,480)]
free=(yy>590)|((yy>470)&(xx>735)&(xx<815)&(yy>425))|((yy>560)&((xx<600)|(xx>700))&((xx<900)|(xx>990)))|((xx>1075)&(yy>470))|((xx<592)&(yy>470))
dot=grow(red(blur(F,.5)),4);free&=~dot;free&=((xx<855)|(xx>950)|(yy>705)|~dot)
k=free.astype(np.float32);low=None
for sg in(70,28,12):
    d=blur(k,sg)[...,None];l=blur(F*k[...,None],sg)/(d+1e-5);w_=np.clip(d*4-.15,0,1);low=l if low is None else low*(1-w_)+l*w_
mist=np.array([140,118,96.]);v=np.clip(1-(yy-166)/250,0,1)**1.35;edge=np.clip(np.minimum(xx-551,1121-xx)/70,0,1);edge=(1-edge)**2*.35*np.clip((640-yy)/300,0,1)
low=low*(1-(np.clip(v*.92+edge,0,.95))[...,None])+mist*np.clip(v*.92+edge,0,.95)[...,None]
fil=low+grain(h,w)*1.15;fa=blur(ni.binary_erosion(free,iterations=5,border_value=1),4)[...,None];F=F*fa+fil*(1-fa)
G[166:700,551:1121]=F
f=red(blur(G[700:792,826:890],.5));G[700:792,826:890]=erase(G[700:792,826:890],grow(f,4),6)       # 남은 조준 점
for x0,x1 in((X0,551),(1121,X1)):                       # 옆 테두리: 버블이 겹치지 않은 아래쪽 줄을 위로 뒤집어 잇는다
    s_=G[570:836,x0:x1].copy();G[166:570,x0:x1]=np.concatenate([s_[::-1],s_,s_[::-1]],0)[-404:]
# 발사 그릇: 버블을 걷어 내고 그릇 안쪽을 이어 그린다
yy,xx=np.mgrid[0:G.shape[0],0:G.shape[1]]
m=np.hypot(xx-829.5,yy-838)<51;bowl=((xx-830)/61)**2+((yy-871)/13.2)**2<1;rim=((xx-830)/70)**2+((yy-869)/20)**2<1
z=(slice(780,900),slice(765,895));q=G[z];wallm=(m&~rim)[z]
bgk=(~grow(m,4)&~grow(rim,2)&(yy<848))[z].astype(np.float32);q2=np.median(np.concatenate([q[15:60,:12],q[15:60,-12:]]).reshape(-1,3),0)+grain(*q.shape[:2]);cl=(yy[z]>=850)
G2=q.copy();G2[wallm&~cl]=q2[wallm&~cl]
src=G[850:856,900:990].mean((0,1));ging=np.roll(G,-70,1)[z];G2[wallm&cl]=ging[wallm&cl]
cream=np.array([196,224,246.]);rm=(m&rim&~bowl)[z];G2[rm]=(cream+grain(*q.shape[:2]))[rm]
lb=G[866:880,774:786].reshape(-1,3);bm=(bowl&m)[z];br=np.median(lb,0);G2[bm]=(br*(.82+.30*np.clip((yy[z]-858)/26,0,1))[...,None]+grain(*q.shape[:2])*1.8)[bm]
e=np.abs(((xx-830)/70)**2+((yy-869)/20)**2-1)<.045;em=(e&m&(yy<869))[z];G2[em]=np.array([84,72,70.])
a_=blur(m[z],.8)[...,None];G[z]=q*(1-a_)+blur(G2,.5)*a_
# 다음 버블 접시: 블루베리를 지우고 크림색 받침만 남긴다
m=np.hypot(xx-970.5,yy-893)<34;z=(slice(850,935),slice(925,1015));im=G[z];mm=m[z];G[z]=im*(1-blur(mm,1)[...,None])+(cream+grain(*mm.shape))*blur(mm,1)[...,None]
# 일시정지 버튼 누끼 → 그 자리는 오른쪽 모서리를 뒤집어 채운다
b=(553,918,642,1006);m=np.hypot(np.mgrid[b[1]:b[3],b[0]:b[2]][1]-596.3,np.mgrid[b[1]:b[3],b[0]:b[2]][0]-962.5);out('buttons/pause_red',b,m<36.8)
G[951:1010,X0:660]=G[951:1010,1011:X1][:,::-1]
G[915:951,556:650]=np.where((np.hypot(xx-596,yy-962)<47)[915:951,556:650][...,None],G[915:951,556+158:650+158],G[915:951,556:650])
# 게임은 원본보다 판이 길어 종이 부분을 127px 늘린다(색은 이어 늘리고 결은 새로 얹는다)
ADD=127;t=G[166:570,551:1121];low=cv2.resize(blur(t,7),(570,404+ADD),interpolation=cv2.INTER_CUBIC)+grain(404+ADD,570)*1.1;fa=np.clip((np.arange(404+ADD)-(404+ADD-40))/40,0,1)[:,None,None]
tail=np.concatenate([np.zeros((ADD,570,3),np.float32),t],0);mid=np.zeros((404+ADD,X1-X0,3),np.float32);mid[:,16:586]=low*(1-fa)+tail*fa
for x0,x1 in((0,16),(586,601)): c=G[166:570,X0+x0:X0+x1];mid[:,x0:x1]=np.concatenate([c[:ADD][::-1],c],0)
save('background/game_board',np.concatenate([G[12:166,X0:X1],mid,G[570:1010,X0:X1]],0))
b=(764,114,954,137);yy,xx=np.mgrid[b[1]:b[3],b[0]:b[2]];out('background/pie_plate_front',b,((xx-858.5)/89.5)**2+((yy-100.5)/29.5)**2<1)
# 화면이 길 때 남색 띠를 늘리는 조각
s_=G[958:994,660:1100];rows=[]
for i in range(8):
    t=s_[::(-1 if i&1 else 1),::(-1 if i&2 else 1)];t=np.roll(t,int(rng.integers(0,440)),1);rows.append(np.concatenate([t,t[:,:161]],1))
n=np.concatenate(rows,0);fr=G[600:836,X0:X1];L=np.concatenate([fr,fr[::-1]],0)[:n.shape[0]]
save('background/navy_plain',n)
