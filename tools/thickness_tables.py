import sys, json, numpy as np
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
import os as _os
NL004_ROOT = _os.environ.get("NL004_ROOT", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
plt.rcParams['font.sans-serif']=['Hiragino Sans GB','STHeiti']; plt.rcParams['axes.unicode_minus']=False
W=_os.environ.get('NL004_WORK', _os.path.join(NL004_ROOT,'work'))
cands={k:float(v) for k,v in (x.split("=") for x in (sys.argv[1:] or ["S15_90=0.9"]))}
out={}
for name, sc in cands.items():
    z=np.load(f"{W}/work/{name}_thickness.npz", allow_pickle=True); Tq=z["T"]; reg=z["region"]
    T=Tq*sc  # actual mm (audit stored scale_eq-normalised = eq100)
    def st(v): return dict(p10=round(float(np.percentile(v,10)),2), p50=round(float(np.median(v)),2), p90=round(float(np.percentile(v,90)),2),
                           lt_0_6=round(float((v<0.6).mean()*100),1), lt_0_8=round(float((v<0.8).mean()*100),1), lt_1_0=round(float((v<1.0).mean()*100),1),
                           lt_1_2=round(float((v<1.2).mean()*100),1), lt_3_0=round(float((v<3.0).mean()*100),1), n=int(len(v)))
    row=dict(all=st(T), regions={}); lb=np.isin(reg,["base","column","whale_body"]); dc=~lb
    row["load_bearing"]=st(T[lb]); row["decorative"]=st(T[dc])
    for r in sorted(set(reg)):
        s=reg==r
        if s.sum()<20: continue
        row["regions"][r]=st(T[s]); row["regions"][r]["area_share_pct"]=round(100*float(s.mean()),1)
    out[name]=row
    print(name,"p50",row["all"]["p50"],"<0.6",row["all"]["lt_0_6"],"<0.8",row["all"]["lt_0_8"],"<1.0",row["all"]["lt_1_0"],"<1.2",row["all"]["lt_1_2"],
          "| LB<1.2",row["load_bearing"]["lt_1_2"],"DECO<1.2",row["decorative"]["lt_1_2"])
json.dump(out, open(f"{W}/work/thickness_tables.json","w"), indent=1)
# 阈值带热力图 for S1_90 and S15_90
bands=[(0,0.6,"#d62728","<0.6"),(0.6,0.8,"#ff7f0e","0.6–0.8"),(0.8,1.0,"#ffd92f","0.8–1.0"),(1.0,1.2,"#a6d854","1.0–1.2"),(1.2,99,"#3c8dbc",">1.2 mm")]
for name in ("S1_90","S15_90"):
    z=np.load(f"{W}/work/{name}_thickness.npz", allow_pickle=True); T=z["T"]*cands[name]; pts=z["pts"]
    fig,ax=plt.subplots(1,2,figsize=(14,6.6))
    for a,(i,j,ttl) in zip(ax,[(0,2,"正面 x–z"),(0,1,"俯视 x–y")]):
        for lo,hi,col,lab in bands:
            s=(T>=lo)&(T<hi)
            if s.sum(): a.scatter(pts[s,i], pts[s,j], s=3, c=col, lw=0, label=f"{lab} mm ({s.mean()*100:.1f}%)")
        a.set_aspect("equal"); a.set_title(f"{name} · 90 mm 壁厚阈值带 · {ttl}", fontsize=11); a.grid(alpha=.2); a.legend(fontsize=7, markerscale=4, loc="upper right")
        a.set_xlabel(["x","y","z"][i]+" (mm)"); a.set_ylabel(["x","y","z"][j]+" (mm)")
    plt.tight_layout(); plt.savefig(f"{W}/screens/{name}_thickness_bands.png", dpi=110); plt.close()
print("saved band heatmaps")
