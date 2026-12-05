import pathlib, numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
OUT = pathlib.Path(__file__).resolve().parent.parent / "img"
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":9})
lots = sorted([40,57,58,110,100,45,80,115,35])   # minutes at which each lot reaches the sink (illustrative)
fig, (a,b) = plt.subplots(1,2, figsize=(14,5.2))
# (a) Bloco A
a.set_title("(a) Block A: the sink only RECEIVES lots\nthere is no consumption pace, so there is no takt", fontsize=10, fontweight="bold")
a.set_xlim(0,260); a.set_ylim(0,3)
a.hlines(1.6,0,max(lots),color="#5b8def",lw=10,alpha=.35)
a.text(2,2.0,"kitchen producing (t = 0 until the last lot)",color="#2a4d9b")
for t in lots: a.plot(t,1.6,"v",color="#2a7a2a",ms=9)
a.text(max(lots)-4,1.1,"last lot = MAKESPAN",ha="right",color="#b00000",fontweight="bold")
a.axvline(max(lots),color="#b00000",ls="--")
a.axvline(240,color="#333",lw=2); a.text(238,0.35,"service start (deadline)\n[pending data]",ha="right")
a.annotate("",xy=(240,0.8),xytext=(max(lots),0.8),arrowprops=dict(arrowstyle="<->",color="#555"))
a.text((max(lots)+240)/2,0.9,"slack",ha="center",color="#555")
a.set_xlabel("minutes since shift start (t = 0)"); a.set_yticks([])
a.text(2,0.05,"▼ = one lot arriving at Sink_Pronto (illustrative times)",fontsize=8,color="#2a7a2a",bbox=dict(fc="white",ec="none",pad=1),zorder=5)
# (b) Bloco B
b.set_title("(b) Block B: the Servimento CONSUMES lots\nhere there is a consumption pace: the takt (23.1 min per lot)", fontsize=10, fontweight="bold")
cub=3.9
ts=[0]+lots+[420]; ys=[0]+[cub*(i+1) for i in range(len(lots))]+[cub*len(lots)]
b.step(ts,ys,where="post",color="#2a7a2a",lw=2,label="produced (finished lots, 3.9 trays each)")
tt=np.array([0,240,420]); cons=[0,0,30.4]
b.plot(tt,cons,color="#b00000",lw=2,label="consumed by the Servimento (takt: 5.94 min per tray)")
b.axvline(240,color="#333",lw=2); b.text(243,2,"service starts",rotation=90,va="bottom")
b.fill_between([240,420],[cub*len(lots)]*2,[0,30.4],color="#f2a900",alpha=.25)
b.text(330,33,"LEFTOVER ≈ 13%",ha="center",color="#8a5a00",fontweight="bold")
b.set_xlim(0,430); b.set_ylim(0,40); b.set_xlabel("minutes"); b.set_ylabel("cumulative trays")
b.legend(loc="upper left",fontsize=8)
plt.tight_layout(); plt.savefig(OUT/"09_takt.png",dpi=150)
