import os,json,urllib.request
U=os.environ['MAKEFUN_ENV_URL'];F='abcdefgh';N=0;CAP=30000

def xy(i):
 r=i//4;return r,(i%4)*2+(r&1)
def ix(r,c):return r*4+(c-(r&1))//2 if 0<=r<8 and 0<=c<8 and (c&1)==(r&1) else -1
def sq(i):
 r,c=xy(i);return F[c]+str(r+1)
def parse(s):return [*map(lambda x:'b' if x=='b' else 'B' if x=='B' else 'w' if x=='w' else 'W' if x=='W' else None,s.split()[0])]
def dirs(p):return ((1,-1),(1,1)) if p=='b' else ((-1,-1),(-1,1)) if p=='w' else ((1,-1),(1,1),(-1,-1),(-1,1))
def caps(a,i,p,path):
 r,c=xy(i);z=[]
 for dr,dc in dirs(p):
  j=ix(r+dr,c+dc);k=ix(r+2*dr,c+2*dc)
  if j>=0 and k>=0 and a[j] and a[j].lower()!=p.lower() and not a[k]:
   b=a[:];b[i]=None;b[j]=None;b[k]=p
   q=p
   if p=='b' and k//4==7:q='B'
   if p=='w' and k//4==0:q='W'
   if q!=p:b[k]=q
   t=caps(b,k,q,path+[k])
   z += t or [(path+[k],b)]
 return z
def moves(a,side):
 z=[];jump=False
 for i,p in enumerate(a):
  if p and p.lower()==side:
   q=caps(a,i,p,[i])
   if q:jump=True;z+=q
 if jump:return z
 for i,p in enumerate(a):
  if p and p.lower()==side:
   r,c=xy(i)
   for dr,dc in dirs(p):
    j=ix(r+dr,c+dc)
    if j>=0 and not a[j]:
     q=p
     if p=='b' and j//4==7:q='B'
     if p=='w' and j//4==0:q='W'
     b=a[:];b[i]=None;b[j]=q;z.append(([i,j],b))
 return z
def ev(a,me):
 s=0
 for i,p in enumerate(a):
  if p:
   v=300 if p.isupper() else 100+(xy(i)[0] if p=='b' else 7-xy(i)[0])*4
   s+=v if p.lower()==me else -v
 return s
def search(a,side,me,d,al,be):
 global N;N+=1
 if N>=CAP:return ev(a,me),None
 z=moves(a,side)
 if not z:return (-9999 if side==me else 9999),None
 if d<1:return ev(a,me),None
 mx=side==me;best=-100000 if mx else 100000;bm=None
 for path,b in z:
  v,_=search(b,'w' if side=='b' else 'b',me,d-1,al,be)
  if (mx and v>best) or (not mx and v<best):best,bm=v,path
  if mx:al=max(al,best)
  else:be=min(be,best)
  if be<=al:break
 return best,bm
def post(p,x):
 q=urllib.request.Request(U+p,data=json.dumps(x).encode(),headers={'content-type':'application/json'})
 return json.load(urllib.request.urlopen(q))
def choose(g):
 global N; a=parse(g['position']);me=g['colour'][0]; legal=g['legal_moves']; mp={tuple(int(legal[k][i:i+2][1])-1 for i in range(0,len(legal[k]),2)):legal[k] for k in range(len(legal))}
 N=0;v,p=search(a,me,me,4,-100000,100000)
 if p:
  key=tuple(x for x in p)
  for s in legal:
   t=[]
   for i in range(0,len(s),2):
    r=int(s[i+1])-1;c=F.index(s[i]);t.append(ix(r,c))
   if tuple(t)==key:return s
 return legal[0]
while 1:
 g=post('/game',{})
 if g['status']=='done':break
 while g['status']=='your_move':g=post('/move',{'game':g['game'],'move':choose(g)})
