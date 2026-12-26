import pandas as pd, numpy as np
BASE = __import__("sys").argv[1] if len(__import__("sys").argv) > 1 else "data/"
if not BASE.endswith("/"): BASE += "/"
trapz = np.trapezoid if hasattr(np,"trapezoid") else np.trapz

def metrics(r):
    net=r.groupby("time")["orderFulfillmentRate"].mean()
    t=net.index.values; p=net.values
    base=p[t<=9].mean(); target=base*0.95
    rec=100.0
    for i in range(len(t)):
        if t[i]>=10 and p[i]>=target: rec=t[i]; break
    m=(t>=10)&(t<=rec)
    loss=max(0.0, trapz(base-p[m], t[m]))
    return loss, rec-10

for mm in ["0.2","0.4","0.6","0.8"]:
    f=f"{BASE}C1_S0_M{mm}_30runs.csv"
    df=pd.read_csv(f)
    seg=df[(df.time>=10)&(df.time<=98)]
    base=df[df.time<=9]["orderFulfillmentRate"].mean()
    sizes=df.groupby("runId").size()
    L=[];R=[]
    for rid in range(1,31):
        l,rec=metrics(df[df.runId==rid].copy()); L.append(l); R.append(rec)
    L=np.array(L); R=np.array(R)
    print(f"M={mm} | 行 {len(df)} | runId {df.runId.min()}-{df.runId.max()} | 每run10100 {(sizes==10100).all()} "
          f"| 乘数 {seg.financialShockMultiplier.unique().tolist()} | 基线OFR {base:.4f} | 冲击期OFR {seg.orderFulfillmentRate.mean():.4f} "
          f"| Loss {L.mean():.4f}±{L.std(ddof=1):.4f} | Rec {R.mean():.1f}")
