import pandas as pd, numpy as np
BASE = __import__("sys").argv[1] if len(__import__("sys").argv) > 1 else "data/"
if not BASE.endswith("/"): BASE += "/"
trapz = np.trapezoid if hasattr(np,"trapezoid") else np.trapz

def metrics(df, rid):
    r=df[df.runId==rid]
    net=r.groupby("time")["orderFulfillmentRate"].mean()
    t=net.index.values; p=net.values
    base=p[t<=9].mean(); target=base*0.95
    rec=100.0
    for i in range(len(t)):
        if t[i]>=10 and p[i]>=target: rec=t[i]; break
    m=(t>=10)&(t<=rec)
    loss=max(0.0, trapz(base-p[m], t[m]))
    return loss, rec-10, base

for D in ["7","14","30"]:
    f=f"{BASE}A1_Hub_S0_D{D}_30runs.csv"
    df=pd.read_csv(f); df["isDisrupted"]=df["isDisrupted"].astype(bool)
    L=[];R=[];B=[]
    for rid in range(1,31):
        l,rec,base=metrics(df,rid); L.append(l); R.append(rec); B.append(base)
    L=np.array(L); R=np.array(R)
    dislen=[]
    for rid in range(1,31):
        d=df[(df.runId==rid)&df.isDisrupted]
        if len(d): dislen.append(int(d.time.max()-d.time.min()+1))
    print(f"D={D:>2} | 行 {len(df)} | runId {df.runId.min()}-{df.runId.max()} | 每run10100 {bool((df.groupby('runId').size()==10100).all())} | 中断天数 {sorted(set(dislen))} | Loss {L.mean():.4f}±{L.std(ddof=1):.4f} | Rec {R.mean():.1f}")
