import os,json,urllib.request
U=os.environ.get('MAKEFUN_ENV_URL','http://127.0.0.1:8080')
def post(p,d):
 q=urllib.request.Request(U+p,data=json.dumps(d).encode(),headers={'Content-Type':'application/json'})
 return json.loads(urllib.request.urlopen(q).read())
SQ=[]
for r in range(8):
 for k in range(4):SQ.append(chr(97+2*k+(r&1))+str(r+1))
N=[]
for i in range(32):
 r,k=i//4,i%4;f=2*k+(r&1);t=[]
 for a,b in((1,1),(1,-1),(-1,1),(-1,-1)):
  if 0<=f+a<8 and 0<=r+b<8:
   t.append(((r+b)*4+(f+a)//2,(r+2*b)*4+(f+2*a)//2 if 0<=f+2*a<8 and 0<=r+2*b<8 else -1,b))
 N.append(t)
C=[int(6-abs(2*(i%4)+(i//4&1)-3.5)-abs(i//4-3.5)) for i in range(32)]
def ev(b):
 t=0
 for i,p in enumerate(b):
  if p>0:t+=100+6*(i//4) if p==1 else 200+C[i]
  elif p<0:t-=100+6*(7-i//4) if p==-1 else 200+C[(7-i//4)*4+i%4]
 return t
def gen(b,s):
 P=[];Q=[]
 for i,p in enumerate(b):
  if p*s<=0:continue
  m=abs(p)==1
  def J(x,pa,ca):
   e=0
   for a,l,d in N[x]:
    if m and d!=s:continue
    if l>=0 and b[a]*s<0 and not b[l]:
     v=b[a];b[a]=0;b[x]=0;b[l]=p
     if m and (l//4==7 if s>0 else l//4==0):
      P.append((pa+[l],ca+[a]));e=1
     else:
      e=1;J(l,pa+[l],ca+[a])
     b[l]=0;b[a]=v;b[x]=p
   if not e and len(pa)>1:P.append((pa,ca))
  J(i,[i],[])
  if not P:
   for a,l,d in N[i]:
    if m and d!=s:continue
    if not b[a]:Q.append(([i,a],[]))
 return P or Q
def do(b,m,s):
 pa,ca=m;p=b[pa[0]];vs=[b[c] for c in ca]
 for c in ca:b[c]=0
 b[pa[0]]=0
 b[pa[-1]]=2*s if abs(p)==1 and (pa[-1]//4==7 if s>0 else pa[-1]//4==0) else p
 return p,vs
def un(b,m,s,p,vs):
 pa,ca=m;b[pa[-1]]=0;b[pa[0]]=p
 for c,v in zip(ca,vs):b[c]=v
T={};ND=[0];LM=30000
class X(Exception):pass
def q(b,s,al,be,pl):
 ND[0]+=1
 if ND[0]>LM:raise X
 ms=gen(b,s)
 if not ms:return -10000+pl
 cs=[m for m in ms if abs(m[0][1]//4-m[0][0]//4)==2]
 if not cs:return s*ev(b)
 for m in cs:
  p,vs=do(b,m,s);v=-q(b,-s,-be,-al,pl+1);un(b,m,s,p,vs)
  if v>=be:return be
  if v>al:al=v
 return al
def srch(b,s,d,al,be,pl):
 ND[0]+=1
 if ND[0]>LM:raise X
 if d<=0:return q(b,s,al,be,pl)
 ms=gen(b,s)
 if not ms:return -10000+pl
 k=(tuple(b),s);bm=T.get(k)
 if bm and bm in ms:ms=[bm]+[x for x in ms if x!=bm]
 else:ms.sort(key=lambda m:-len(m[1]))
 for m in ms:
  p,vs=do(b,m,s);v=-srch(b,-s,d-1,-be,-al,pl+1);un(b,m,s,p,vs)
  if v>=be:T[k]=m;return be
  if v>al:al=v;bm=m
 T[k]=bm
 return al
def best(b,s,ms):
 ND[0]=0;bm=ms[0]
 for d in range(1,9):
  try:
   al=-10**9;cb=bm
   for m in ms:
    p,vs=do(b,m,s);v=-srch(b,-s,d-1,-10**9,-al,1);un(b,m,s,p,vs)
    if v>al:al=v;cb=m
   bm=cb
  except X:break
 return bm
def parse(pos):
 t=pos.split();b=[0]*32
 for i,ch in enumerate(t[0]):b[i]={'b':1,'B':2,'w':-1,'W':-2}.get(ch,0)
 return b,1 if t[1]=='b' else -1
def main():
 while True:
  g=post('/game',{})
  if g.get('status')=='done':print('DONE',g,flush=True);break
  while g.get('status')=='your_move':
   b,s=parse(g['position']);ms=gen(b,s)
   m=ms[0] if len(ms)==1 else best(b,s,ms)
   mv=''.join(SQ[i] for i in m[0])
   try:g=post('/move',{'game':g['game'],'move':mv})
   except Exception as e:
    print('REJECTED',mv,e,flush=True);g=post('/game',{})
    mv=g['legal_moves'][0];g=post('/move',{'game':g['game'],'move':mv})
  print('game',g.get('game'),g.get('opponent'),g.get('outcome'),g.get('result'),g.get('reason'),'clock_left',g.get('clock_left_ms'),flush=True)
main()
