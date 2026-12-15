import sys,numpy as np,csv
p=None
f=open(sys.argv[1]+'.csv','w')
m=csv.writer(f)
m.writerow(['image','moyenne','ecart','surexposes','noirs','delta'])
i=0
while True:
    v=sys.stdin.buffer.read(320*134*3)
    if not v:break
    a=np.frombuffer(v,np.uint8).astype(np.float32).reshape(134,320,3)
    m.writerow([i,round(float(a.mean()),3),round(float(a.std()),3),(a.min(2)>250).sum(),(a.max(2)<5).sum(),round(float(np.abs(a-p).mean()),4) if p is not None else 0])
    i+=1;p=a
f.close()
print(i)
