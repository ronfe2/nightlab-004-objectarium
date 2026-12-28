import sys, json, numpy as np, open3d as o3d
from scipy import ndimage as ndi
from scipy.spatial import ConvexHull
from matplotlib.path import Path as MP
import os as _os
NL004_ROOT = _os.environ.get("NL004_ROOT", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
W=_os.environ.get('NL004_WORK', _os.path.join(NL004_ROOT,'work'))
G=9.81; E=1700.0; P=0.25
def analyse(name):
    d=np.load(f"{W}/work/{name}_norm.npz"); V=d["V"]; F=d["F"].astype(np.int64)
    sc=o3d.t.geometry.RaycastingScene(); sc.add_triangles(o3d.core.Tensor(V.astype(np.float32)), o3d.core.Tensor(F.astype(np.uint32)))
    mn=V.min(0)-1; mx=V.max(0)+1; shape=tuple(int(np.ceil((mx[i]-mn[i])/P))+1 for i in range(3))
    gx,gy,gz=np.meshgrid(mn[0]+np.arange(shape[0])*P, mn[1]+np.arange(shape[1])*P, mn[2]+np.arange(shape[2])*P, indexing="ij")
    pts=np.stack([gx,gy,gz],-1).reshape(-1,3).astype(np.float32)
    occ=sc.compute_occupancy(o3d.core.Tensor(pts)).numpy().reshape(shape).astype(bool)
    i,j,k=np.nonzero(occ); x=gx[i,j,k]; y=gy[i,j,k]; z=gz[i,j,k]
    vol=len(x)*P**3/1000; mass=vol*1.01; com=np.array([x.mean(),y.mean(),z.mean()])
    S=90.0/100.105  # coords -> equivalent 100mm for whale mask/lighthouse
    q=np.stack([x,y,z],1)/S
    wh=(q[:,2]>=52)&~(((q[:,0]+4.5)**2+(q[:,1]-25.8)**2<36)&(q[:,2]<60))
    wvol=int(wh.sum())*P**3/1000; wmass=wvol*1.01; wcom=np.array([x[wh].mean(),y[wh].mean(),z[wh].mean()])
    head=np.array([x[wh][np.argmin(y[wh])], y[wh].min(), z[wh][np.argmin(y[wh])]]); it=np.argmax(z[wh]); tail=np.array([x[wh][it],y[wh][it],z[wh][it]])
    # base support
    bot=occ&(gz<mn[2]+ (gz[0,0,np.argmax(occ.sum(axis=(0,1))>0)]-mn[2]) + 1.6*S)
    ii,jj,kk=np.nonzero(bot); bp=np.stack([gx[ii,jj,kk],gy[ii,jj,kk]],1); h=ConvexHull(bp); hp=bp[h.vertices]
    ins=bool(MP(hp).contains_point(com[:2])); dmin=min(abs(np.cross(hp[(a+1)%len(hp)]-hp[a], com[:2]-hp[a]))/np.linalg.norm(hp[(a+1)%len(hp)]-hp[a]) for a in range(len(hp))); dmin=float(dmin) if ins else -float(dmin)
    # critical section: z 20..50 mm; largest 2-D component in the central column zone
    TR=np.array([[26,2.5,2.6],[30,3.2,2.2],[34,4.1,-0.4],[38,4.4,4.1],[42,6.4,0.9],[46,8.8,-5.0],[50,9.5,-5.2],[54,13.7,-7.7]],float)*S
    best=None
    for zt in np.arange(21,50.1,1.0):
        kz=int(round((zt-mn[2])/P)); sl=occ[:,:,kz].astype(np.uint8); lab,n=ndi.label(sl,structure=np.ones((3,3)))
        cands=[]
        for l in range(1,n+1):
            a,b=np.nonzero(lab==l); A=len(a)*P*P
            if A<8: continue
            X=gx[a,b,kz]; Y=gy[a,b,kz]; cx=X.mean(); cy=Y.mean()
            tcx=np.interp(zt,TR[:,0],TR[:,1]); tcy=np.interp(zt,TR[:,0],TR[:,2])
            if np.hypot(cx-tcx, cy-tcy) < 14*S: cands.append((A,cx,cy,X,Y))
        if not cands: continue
        _,cx,cy,X,Y=max(cands,key=lambda t:t[0])
        A=len(X)*P*P; dx=X-cx; dy=Y-cy
        Ixx=np.sum(dy**2)*P*P; Iyy=np.sum(dx**2)*P*P; Ixy=np.sum(dx*dy)*P*P
        w_,v_=np.linalg.eigh(np.array([[Ixx,-Ixy],[-Ixy,Iyy]])); wn=v_[:,np.argmin(w_)]; c=float(np.abs(dx*wn[0]+dy*wn[1]).max())
        rec=dict(z=round(float(zt),1), area=round(float(A),2), cx=round(float(cx),2), cy=round(float(cy),2), I_min=round(float(w_.min()),1), I_max=round(float(w_.max()),1), c=round(c,2), eq_dia=round(float(np.sqrt(4*A/np.pi)),2))
        if best is None or rec["I_min"]<best["I_min"]: best=rec
    crit=best; arm=float(np.hypot(wcom[0]-crit["cx"], wcom[1]-crit["cy"])); Wt=wmass/1000*G
    A=crit["area"]; I=crit["I_min"]; c=crit["c"]
    loads={}
    for mult in (1,5,10):
        N=mult*Wt; M=mult*Wt*arm; loads[f"self_x{mult}"]=dict(N=round(N,4), M=round(M,3), sigma=round(N/A+M*c/I,4))
    for f in (1.0,2.0):
        for nm,pt in (("head",head),("tail",tail)):
            hh=float(pt[2]-crit["z"]); M=f*hh; loads[f"lat_{nm}_{f:g}N"]=dict(N=0.0,M=round(M,2),h=round(hh,1),sigma=round(M*c/I,4),deflect_mm=round(float(f*hh**3/(3*E*I)),3))
    out=dict(name=name, volume_cm3=round(vol,2), mass_g=round(mass,2), com=[round(float(v),2) for v in com], whale_volume_cm3=round(wvol,2), whale_mass_g=round(wmass,2),
             whale_com=[round(float(v),2) for v in wcom], critical=crit, arm_mm=round(arm,2), head=[round(float(v),1) for v in head], tail=[round(float(v),1) for v in tail],
             base=dict(inside=ins, margin_mm=round(dmin,2), hull_mm2=round(float(h.volume),1), tip_angle_deg=round(float(np.degrees(np.arctan(dmin/com[2]))),1) if ins else None),
             sigma_max=round(max(v["sigma"] for v in loads.values()),3), loads=loads)
    print(name, "vol", out["volume_cm3"], "com", out["com"], "whale", out["whale_volume_cm3"], "crit", crit, "arm", out["arm_mm"], "margin", out["base"], "smax", out["sigma_max"])
    return out
res={}
names=sys.argv[1:] or [n[:-len('_norm.npz')] for n in sorted(_os.listdir(f'{W}/work')) if n.endswith('_norm.npz')]
for nm in names: res[nm]=analyse(nm)
json.dump(res, open(f"{W}/work/struct_final.json","w"), indent=1)
