import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt,numpy as np,pandas as pd,json
from pathlib import Path
import glob
from matplotlib import font_manager
import argparse
args = argparse.ArgumentParser(description="Render archived TLKM figures to runs/figures")
args.add_argument('--windows', type=Path, help='Directory containing both private TLKM window CSVs')
args.add_argument('--prices', type=Path, help='Private TLKM trading calendar CSV')
opts=args.parse_args()
if bool(opts.windows)!=bool(opts.prices):
    args.error('Supply both --windows and --prices for Figure 2')
root=Path(__file__).resolve().parent
out=root/'runs/figures'
out.mkdir(parents=True,exist_ok=True)
def save(i,fig):
 f=out/next((root/'output/figures').glob(f'fig0{i}*.pdf')).name
 from matplotlib.transforms import Bbox
 fig.set_layout_engine('none')
 width,height=fig.get_size_inches()*100
 if i==2:
  for ax,(x,y) in zip(fig.axes,[(62,30),(767,30),(62,430),(767,430)]):
   ax.set_position([(x-5.5)/1400,(811-y-335-5.5)/800,635/1400,335/800])
  crop=(-5.5,-5.5,1411,811)
 elif i==3:
  crop=(.06*1560-64,.88*1020+31-943,1493,943)
  for ax,(x,y,h) in zip(fig.axes,[(64,31,332),(853,31,332),(64,455,331),(853,455,331)]):
   ax.set_position([(x+crop[0])/1560,(943-y-h+crop[1])/1020,631/1560,h/1020])
 else:
  crop=(0,0,1408,640)
 W,H=crop[2:];scale=W/1000/(.9 if i==4 else 1)
 for j,ax in enumerate(fig.axes):
  x,y,w,h={2:[(98,43,571,287),(815,43,582,287),(98,450,571,282),(815,450,582,282)],3:[(96,42,592,303),(866,42,605,303),(96,478,592,288),(866,478,605,288)],4:[(94,17,1283,530)]}[i][j]
  ax.set_position([(x+crop[0])/width,(H-y-h+crop[1])/height,w/width,h/height])
  if i==2 and j==3:ax.set_yticks(range(0,1201,200))
  if i==2 and j==0:
   ax.set_ylim(ax.get_ylim()[0],4510)
   ax.set_yticks(range(2000,4001,500))
   ax.texts[0].set_y(4430)
  if i==3 and j in (0,1):
   ax.set_ylim(.457,.546)
   ax.set_yticks(np.arange(.46,.541,.01))
  if i==3 and j==2:ax.set_yticks(np.arange(0,.81,.1))
  if i==3 and j==3:ax.set_yticks(np.arange(.5,1.01,.1))
  if i==4:
   ax.set_ylim(-.035,1.035)
   ax.texts[0].set_position((-14,4))
   ax.texts[1].set_position((-9,-10))
   ax.texts[-1].set_position((-11,-6))
  ax.set_axisbelow(True)
  ax.grid(True,which='major',axis='both',color='#b0b0b0',alpha=.18,linewidth=1.2,linestyle='-')
  ax.tick_params(labelsize=13 if i==4 else 12)
  ax.title.set_fontsize(15)
  for label in [ax.xaxis.label,ax.yaxis.label]:label.set_fontsize(14 if i==4 else 13)
  for a in ax.texts:a.set_fontsize(14.85 if i==2 else 12)
  if i==2:
   if j==0:ax.legend(fontsize=14.85,loc='upper left',frameon=True)
   else:ax.legend(fontsize=14.85,loc='upper left' if j==1 else 'upper right',frameon=True)
   if j<2:
    if j==1:
     ax.set_ylim(ax.get_ylim()[0],.168)
     ax.set_yticks([-.05,0,.05,.10])
     ax.texts[0].set_y(.16)
    ax.texts[0].set_bbox(dict(facecolor='white',alpha=.94,edgecolor='none',pad=1))
    ax.texts[0].set_zorder(12)
  if i==3 and j==3:
   ax.set_ylim(.355,1.06)
   for a,xy in zip(ax.texts,[(33,-8),(33,-8),(31,27),(31,27)]):
    a.set_position(xy);a.set_va('top' if xy[1]<0 else 'bottom')
  if i==4:ax.legend(loc='lower right',fontsize=10*scale,frameon=True)
 if i==3:
  for a,caption in zip(fig.legends[0].texts,['Other $α$',f'Lowest original cost proxy ($α$ = {a1:g})',f'Second-lowest original cost proxy ($α$ = {a2:g})']):
   a.set_text(caption)
   a.set_fontsize(12)
  fig.legends[0].set_bbox_to_anchor((.5,.005))
 scale=W/1000/(.9 if i==4 else 1)
 sizes=[6*scale,7.2*scale,7.2*scale]
 for j,ax in enumerate(fig.axes):
  if i==2:
   ax.tick_params(labelsize=14.85)
   ax.title.set_fontsize(17.08)
   for label in (ax.xaxis.label,ax.yaxis.label):label.set_fontsize(16.34)
   for a in ax.texts:a.set_fontsize(14.85)
   continue
  ax.tick_params(labelsize=10*scale)
  for label in (ax.xaxis.label,ax.yaxis.label):label.set_fontsize(11*scale)
  ax.title.set_fontsize(11.5*scale)
  for a in ax.texts:a.set_fontsize(10*scale)
  if i==3 and j==3:
   ax.set_ylim(.324,1.065)
   for a,xy in zip(ax.texts,[(40,-9),(40,-9),(40,28),(40,28)]):a.set_position(xy)
  if i==3 and j in [0,1]:ax.set_ylim(.457,.548)
  for k,col in enumerate(ax.collections):
   col.set_sizes([sizes[k]**2])
   col.set_linewidth(scale if k==0 else .85*scale)
   if k==0:col.set_edgecolor('face')
  if i==4:
   ax.legend(loc='lower right',fontsize=10*scale,frameon=True)
   ax.texts[2].set_position((-7,-14))
 if i==3:
  for a in fig.legends[0].texts:a.set_fontsize(10*scale)
  for k,hnd in enumerate(fig.legends[0].legend_handles):
   hnd.set_markersize(sizes[k])
   if k==0:hnd.set_markeredgecolor(default_color)
 fig.canvas.draw()
 labels=[]
 for ax in fig.axes:
  labels.extend(ax.texts+[ax.title,ax.xaxis.label,ax.yaxis.label]+[t.label1 for axis in (ax.xaxis,ax.yaxis) for t in axis._update_ticks() if t.label1.get_visible()])
  if ax.get_legend():labels.append(ax.get_legend())
 labels.extend(fig.legends)
 rects=[]
 for a in labels:
  if hasattr(a,'get_text') and not a.get_text():continue
  b=a.get_window_extent(fig.canvas.get_renderer())
  if not hasattr(a,'get_text') or hasattr(a,'xy') or a in [ax.title for ax in fig.axes] or a.axes is None or a.axes.bbox.overlaps(b) or (b.x0>=crop[0] and b.x1<=crop[0]+W and b.y0>=crop[1] and b.y1<=crop[1]+H):
   if b.x0<crop[0] or b.x1>crop[0]+W or b.y0<crop[1] or b.y1>crop[1]+H:raise ValueError("edge",i,str(a)[:60])
   if b.x1<crop[0] or b.y1<crop[1] or b.x0>crop[0]+W or b.y0>crop[1]+H:continue
   for bb,aa in rects:
    if b.overlaps(bb):raise ValueError('overlap',i,str(a)[:52],str(aa)[:52])
   rects.append((b,a))
 for ax in fig.axes:
  for a in [] if i==2 else ax.texts+([ax.get_legend()] if ax.get_legend() else []):
   for k,col in enumerate(ax.collections):
    box=a.get_window_extent(fig.canvas.get_renderer()).padded((sizes[k]+scale)*100/144)
    if any(box.contains(x,y) for x,y in ax.transData.transform(col.get_offsets())):raise ValueError('Marker near annotation')
 assert len(A)==20
 fig.savefig(f,bbox_inches=Bbox.from_bounds(*(v/100 for v in crop)))

 fig.savefig(out/f'{i}.png',dpi=65,bbox_inches='tight')
plt.rcParams.update({'pdf.fonttype':42,'path.simplify':False,'font.family':('Arial' if any(f.name=='Arial' for f in font_manager.fontManager.ttflist) else 'DejaVu Sans')})
A,ACC,EAR,COST=pd.read_csv(next((root/'original_TLKM').glob('*sweep*.csv'))).iloc[:,:4].values.T
plt.rcParams.update({'axes.labelsize':10,'legend.fontsize':9,'xtick.labelsize':9,'ytick.labelsize':9})
import numpy as np
import matplotlib.pyplot as plt


A   = np.asarray(A, dtype=float)
ACC = np.asarray(ACC, dtype=float)
UF  = np.asarray(EAR, dtype=float)
C   = np.asarray(COST, dtype=float)

m = len(A)
if not (len(ACC) == len(UF) == len(C) == m):
    raise ValueError("Panjang A, ACC, UF(EAR), dan C(COST) harus sama.")

valid = np.isfinite(C)
if valid.sum() < 2:
    raise ValueError("Butuh minimal 2 nilai C yang valid (finite) untuk memilih 2 alpha dengan proksi biaya terendah.")

order = np.argsort(C[valid])
idx_valid = np.where(valid)[0]
best2 = idx_valid[order[:2]]

best1_idx, best2_idx = int(best2[0]), int(best2[1])

if best1_idx == best2_idx:
    best2_idx = int(idx_valid[order[1]])

a1, acc1, uf1, c1 = A[best1_idx], ACC[best1_idx], UF[best1_idx], C[best1_idx]
a2, acc2, uf2, c2 = A[best2_idx], ACC[best2_idx], UF[best2_idx], C[best2_idx]

sort_idx = np.argsort(A)
A_s, ACC_s, UF_s, C_s = A[sort_idx], ACC[sort_idx], UF[sort_idx], C[sort_idx]

plt.style.use("seaborn-v0_8-white")
plt.rcParams.update({
    "axes.grid": False,
    "axes.spines.top": True,
    "axes.spines.right": True,
    "axes.spines.left": True,
    "axes.spines.bottom": True,
    "font.size": 11,
})

default_color = plt.rcParams["axes.prop_cycle"].by_key()["color"][0]

opt1_color = "blue"
opt2_color = "crimson"
marker_other = "o"
marker_opt1  = "o"
marker_opt2  = "s"

mask = np.ones(m, dtype=bool)
mask[[best1_idx, best2_idx]] = False

def _box_axes(ax, lw=1.1):
    for s in ax.spines.values():
        s.set_visible(True)
        s.set_linewidth(lw)
    ax.grid(False)
    ax.tick_params(direction="out", length=4, width=0.8)

def annotate_smart(ax, x, y, text, color="black", bold=False, boxed=False, fs=9,
                   xytext=None, arrow=False):
    """
    Label adaptif. Jika xytext diberikan (dx,dy) dalam offset points,
    maka offset dipaksa. arrow=True menambah leader line tipis.
    """
    xa, ya = ax.transAxes.inverted().transform(ax.transData.transform((x, y)))

    if xa > 0.85:
        dx, ha = -16, "right"
    elif xa < 0.15:
        dx, ha =  12, "left"
    else:
        dx, ha =  10, "left"

    if ya > 0.85:
        dy, va = -10, "top"
    elif ya < 0.15:
        dy, va =  10, "bottom"
    else:
        dy, va =  8, "bottom"

    if xytext is not None:
        dx, dy = xytext
        ha = "left" if dx >= 0 else "right"
        va = "bottom" if dy >= 0 else "top"

    bbox = None
    if boxed:
        bbox = dict(facecolor="white", alpha=0.85, edgecolor="none", pad=1.1)

    arrowprops = None
    if arrow:
        arrowprops = dict(arrowstyle="-", lw=0.7, color="0.35", alpha=0.7)

    ax.annotate(
        text,
        xy=(x, y),
        xytext=(dx, dy),
        textcoords="offset points",
        ha=ha, va=va,
        fontsize=fs,
        fontweight="bold" if bold else "normal",
        color=color,
        bbox=bbox,
        arrowprops=arrowprops,
        clip_on=True,
        zorder=10
    )

labels_short = [f"{a:g}" for a in A]

fig, axes = plt.subplots(2, 2, figsize=(15.6, 10.2))

handle_other = plt.Line2D([0], [0], marker=marker_other, linestyle="None",
                          markerfacecolor=default_color, markeredgecolor="white",
                          markersize=8, label=r"other $\alpha$")

handle_best1 = plt.Line2D([0], [0], marker=marker_opt1, linestyle="None",
                          markerfacecolor=opt1_color, markeredgecolor="black",
                          markersize=9, label=rf"Lowest original cost proxy ($α$ = {a1:g})")

handle_best2 = plt.Line2D([0], [0], marker=marker_opt2, linestyle="None",
                          markerfacecolor=opt2_color, markeredgecolor="black",
                          markersize=9, label=rf"Second-lowest original cost proxy ($α$ = {a2:g})")

ax = axes[0, 0]
ax.scatter(UF[mask], ACC[mask], s=55, marker=marker_other, alpha=0.85,
           color=default_color, edgecolor="white", linewidth=0.6)

ax.scatter(UF[best1_idx], ACC[best1_idx], s=85, marker=marker_opt1, alpha=1.0,
           color=opt1_color, edgecolor="black", linewidth=0.8, zorder=8)
ax.scatter(UF[best2_idx], ACC[best2_idx], s=85, marker=marker_opt2, alpha=1.0,
           color=opt2_color, edgecolor="black", linewidth=0.8, zorder=8)

annotate_smart(ax, UF[best1_idx], ACC[best1_idx], labels_short[best1_idx],
               color=opt1_color, bold=True, boxed=True, fs=10, xytext=(0, -9), arrow=False)
annotate_smart(ax, UF[best2_idx], ACC[best2_idx], labels_short[best2_idx],
               color=opt2_color, bold=True, boxed=True, fs=10, xytext=(12, 6), arrow=False)

ax.set_xlabel("Used Fraction (UF)")
ax.set_ylabel("Accuracy (ACC)")
ax.set_title("(a) ACC vs UF", weight="bold")
ax.margins(x=0.10, y=0.10)
_box_axes(ax)

ax = axes[0, 1]
ax.plot(A_s, ACC_s, linewidth=2.0, alpha=0.85, color=default_color)
ax.scatter(A[mask], ACC[mask], s=50, marker=marker_other, alpha=0.85,
           color=default_color, edgecolor="white", linewidth=0.6)

ax.scatter(A[best1_idx], ACC[best1_idx], s=85, marker=marker_opt1, alpha=1.0,
           color=opt1_color, edgecolor="black", linewidth=0.8, zorder=8)
ax.scatter(A[best2_idx], ACC[best2_idx], s=85, marker=marker_opt2, alpha=1.0,
           color=opt2_color, edgecolor="black", linewidth=0.8, zorder=8)

annotate_smart(ax, A[best1_idx], ACC[best1_idx], labels_short[best1_idx],
               color=opt1_color, bold=True, boxed=True, fs=10, xytext=(12, 0), arrow=False)
annotate_smart(ax, A[best2_idx], ACC[best2_idx], labels_short[best2_idx],
               color=opt2_color, bold=True, boxed=True, fs=10, xytext=(-14, 8), arrow=False)

ax.set_xscale("log")
ax.set_xlabel(r"$\alpha$ (delay penalty) [log]")
ax.set_ylabel("Accuracy (ACC)")
ax.set_title(r"(b) ACC vs $\alpha$", weight="bold")
ax.margins(x=0.15, y=0.10)
_box_axes(ax)

ax = axes[1, 0]
ax.plot(A_s, UF_s, linewidth=2.0, alpha=0.85, color=default_color)
ax.scatter(A[mask], UF[mask], s=50, marker=marker_other, alpha=0.85,
           color=default_color, edgecolor="white", linewidth=0.6)

ax.scatter(A[best1_idx], UF[best1_idx], s=85, marker=marker_opt1, alpha=1.0,
           color=opt1_color, edgecolor="black", linewidth=0.8, zorder=8)
ax.scatter(A[best2_idx], UF[best2_idx], s=85, marker=marker_opt2, alpha=1.0,
           color=opt2_color, edgecolor="black", linewidth=0.8, zorder=8)

annotate_smart(ax, A[best1_idx], UF[best1_idx], labels_short[best1_idx],
               color=opt1_color, bold=True, boxed=True, fs=10, xytext=(-1, -9), arrow=False)
annotate_smart(ax, A[best2_idx], UF[best2_idx], labels_short[best2_idx],
               color=opt2_color, bold=True, boxed=True, fs=10, xytext=(12, 6), arrow=False)

ax.set_xscale("log")
ax.set_xlabel(r"$\alpha$ (delay penalty) [log]")
ax.set_ylabel("Used Fraction (UF)")
ax.set_title(r"(c) UF vs $\alpha$", weight="bold")
ax.margins(x=0.15, y=0.10)
_box_axes(ax)

ax = axes[1, 1]
ax.plot(A_s, C_s, linewidth=2.2, alpha=0.85, color=default_color)
ax.scatter(A[mask], C[mask], s=50, marker=marker_other, alpha=0.85,
           color=default_color, edgecolor="white", linewidth=0.6)

ax.scatter(A[best1_idx], C[best1_idx], s=90, marker=marker_opt1, alpha=1.0,
           color=opt1_color, edgecolor="black", linewidth=0.9, zorder=8)
ax.scatter(A[best2_idx], C[best2_idx], s=90, marker=marker_opt2, alpha=1.0,
           color=opt2_color, edgecolor="black", linewidth=0.9, zorder=8)

ax.set_xscale("log")
ax.set_xlabel(r"$\alpha$ (delay penalty) [log]")
ax.set_ylabel("CostProxy C")
ax.set_title(r"(d) $C$ vs $\alpha$", weight="bold")
ax.margins(x=0.18, y=0.12)
_box_axes(ax)

ax.annotate(rf"$\alpha_1^*={a1:g}$", xy=(a1, c1), xytext=(26, -8),
            textcoords="offset points", ha="right", va="top",
            fontsize=10, fontweight="bold", color=opt1_color, clip_on=True)

ax.annotate(rf"$\alpha_2^*={a2:g}$", xy=(a2, c2), xytext=(26, -20),
            textcoords="offset points", ha="right", va="bottom",
            fontsize=10, fontweight="bold", color=opt2_color, clip_on=True)

summary1 = f"ACC={acc1:.3f}\nUF={uf1:.3f}\nC={c1:.4f}"
summary2 = f"ACC={acc2:.3f}\nUF={uf2:.3f}\nC={c2:.4f}"

ax.annotate(summary1, xy=(a1, c1), xytext=(26, 18),
            textcoords="offset points", ha="right", va="bottom",
            fontsize=9, color=opt1_color,
            bbox=dict(facecolor="white", alpha=0.90, edgecolor="none", pad=1.2),
            zorder=10, clip_on=True)

ax.annotate(summary2, xy=(a2, c2), xytext=(26, 18),
            textcoords="offset points", ha="right", va="bottom",
            fontsize=9, color=opt2_color,
            bbox=dict(facecolor="white", alpha=0.90, edgecolor="none", pad=1.2),
            zorder=10, clip_on=False)   # <- penting: clip_on=False

fig.legend(handles=[handle_other, handle_best1, handle_best2],
           loc="lower center", bbox_to_anchor=(0.5, -0.01),
           ncol=3, frameon=True)

fig.subplots_adjust(left=0.06, right=0.97, top=0.88, bottom=0.14,
                    wspace=0.25, hspace=0.28)

pass

save(3,fig)

speed_n=1-(EAR-EAR.min())/np.ptp(EAR)
acc_n=(ACC-ACC.min())/np.ptp(ACC)
# One representative per distinct non-dominated accuracy / speed pair.
pf_idx=[]
for i in np.argsort(A):
    if np.any((ACC>=ACC[i]) & (EAR<=EAR[i]) & ((ACC>ACC[i]) | (EAR<EAR[i]))):continue
    if not any(ACC[j]==ACC[i] and EAR[j]==EAR[i] for j in pf_idx):pf_idx.append(i)
# Keep the published annotation for tied frontier coordinates.
published=[10,12,15]
assert {(ACC[i],EAR[i]) for i in pf_idx}=={(ACC[i],EAR[i]) for i in published}
pf_idx=published
marker='o'
labels_short=[f'{a:g}' for a in A]

import numpy as np
import matplotlib.pyplot as plt

def index_by_alpha(A, a_value, rtol=1e-10, atol=1e-12):
    A = np.asarray(A, dtype=float)
    j = np.where(np.isclose(A, float(a_value), rtol=rtol, atol=atol))[0]
    if len(j) == 0:
        raise ValueError(f"alpha={a_value} tidak ditemukan di A.")
    return int(j[0])

def xytext_minipareto(x, y, base=12):
    """Fallback offset otomatis untuk Mini-Pareto (x,y sudah 0..1)."""
    if x > 0.88:
        dx = -base - 6
    elif x < 0.12:
        dx = base
    else:
        dx = base

    if y > 0.88:
        dy = -base
    elif y < 0.12:
        dy = base
    else:
        dy = base - 2

    return (dx, dy)

A = np.asarray(A, dtype=float)
C = np.asarray(C, dtype=float)

valid = np.isfinite(C)
if valid.sum() < 2:
    raise ValueError("Butuh minimal 2 nilai C yang valid (finite) untuk memilih 2 alpha dengan proksi biaya terendah.")

order = np.argsort(C[valid])
idx_valid = np.where(valid)[0]
best1_idx, best2_idx = idx_valid[order[:2]]
best1_idx, best2_idx = int(best1_idx), int(best2_idx)

a1, c1 = A[best1_idx], C[best1_idx]
a2, c2 = A[best2_idx], C[best2_idx]

m = len(A)
mask = np.ones(m, dtype=bool)
mask[[best1_idx, best2_idx]] = False

opt1_color = "blue"
opt2_color = "crimson"
marker_opt1 = marker        # boleh sama dengan marker default
marker_opt2 = "s"           # beda marker agar mudah dibaca

fig2, ax2 = plt.subplots(figsize=(10.0, 7.2))

ax2.scatter(speed_n[mask], acc_n[mask], s=55, marker=marker, alpha=0.85,
            color=default_color, edgecolor="white", linewidth=0.6,
            label=r"Other $\alpha$")

ax2.scatter(speed_n[best1_idx], acc_n[best1_idx], s=90, marker=marker_opt1, alpha=1.0,
            color=opt1_color, edgecolor="black", linewidth=0.9,
            label=rf"Lowest original cost proxy ($α$ = {a1:g})", zorder=9)

ax2.scatter(speed_n[best2_idx], acc_n[best2_idx], s=90, marker=marker_opt2, alpha=1.0,
            color=opt2_color, edgecolor="black", linewidth=0.9,
            label=rf"Second-lowest original cost proxy ($α$ = {a2:g})", zorder=9)

ax2.plot(speed_n[pf_idx], acc_n[pf_idx], linewidth=2.0, alpha=0.95,
         color="black", label="Pareto front")

manual_by_alpha = {
    0.1274: (-1, -10),
    0.3360: ( -5,  1),
    1.4384: (-1, -5),

}

manual_by_index = {
    best1_idx: (-1, -14),
    best2_idx: (12,  6),
}

for a_val, dxdy in manual_by_alpha.items():
    idx = index_by_alpha(A, a_val)
    manual_by_index[idx] = dxdy

for i in pf_idx:
    if i in (best1_idx, best2_idx):
        continue

    dxdy = manual_by_index.get(i, xytext_minipareto(speed_n[i], acc_n[i], base=12))
    annotate_smart(
        ax2, speed_n[i], acc_n[i], labels_short[i],
        color="black", bold=False, boxed=False, fs=9,
        xytext=dxdy, arrow=False
    )

dxdy_1 = manual_by_index.get(best1_idx, xytext_minipareto(speed_n[best1_idx], acc_n[best1_idx], base=14))
annotate_smart(
    ax2, speed_n[best1_idx], acc_n[best1_idx], labels_short[best1_idx],
    color=opt1_color, bold=True, boxed=True, fs=10,
    xytext=dxdy_1, arrow=False
)

dxdy_2 = manual_by_index.get(best2_idx, xytext_minipareto(speed_n[best2_idx], acc_n[best2_idx], base=14))
annotate_smart(
    ax2, speed_n[best2_idx], acc_n[best2_idx], labels_short[best2_idx],
    color=opt2_color, bold=True, boxed=True, fs=10,
    xytext=dxdy_2, arrow=False
)

ax2.set_xlabel(r"Speed (normalized) $= 1-\mathrm{UF}$")
ax2.set_ylabel("Accuracy (normalized)")
ax2.set_xlim(-0.02, 1.02)
ax2.set_ylim(-0.02, 1.02)
ax2.margins(x=0.06, y=0.06)
_box_axes(ax2, lw=1.2)

ax2.legend(frameon=True, loc="lower right")
fig2.subplots_adjust(left=0.10, right=0.95, top=0.90, bottom=0.10)
pass

fig2.set_size_inches(14.08,6.4)
save(4,fig2)




if opts.windows is None: raise SystemExit(0)
plt.close('all')
plt.rcdefaults()
plt.rcParams.update({'pdf.fonttype':42,'path.simplify':False,'font.family':('Arial' if any(f.name=='Arial' for f in font_manager.fontManager.ttflist) else 'DejaVu Sans')})
def prices(part):
 df=pd.read_csv(next(opts.windows.glob(f'*{part}_windows*.csv')))
 c=df[[f'Close_T{i}' for i in range(60)]].values
 assert np.allclose(c[1:,:59],c[:-1,1:])
 dates=pd.to_datetime(df.Datetime.str[:10])
 pre=pd.read_csv(opts.prices)
 pre=pre[(pre.Date>=('2015-01-02' if part=='train' else '2023-10-06'))&(pre.Date<df.Datetime[0][:10])]
 print(part,len(pre),pre.Date.iloc[-1])
 last=3620 if part=='test' else 3720*c[-1,-1]/3780
 return pd.DataFrame(dict(Date=list(pd.to_datetime(pre.Date))+list(dates),Close=np.r_[c[0,:-1],c[:,-1],last])),df.Label.values
train_df,y_train=prices('train')
test_df,y_test=prices('test')
for frame,labels in [(train_df,y_train),(test_df,y_test)]:
 assert np.array_equal((np.diff(frame.Close)[59:]>=0).astype(int),labels)
 print(len(frame),np.bincount(labels))
plt.style.use('seaborn-v0_8-whitegrid')
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

def flatten_cols(df):
    if isinstance(df.columns, pd.MultiIndex):
        new_cols = []
        for col in df.columns:
            first = str(col[0]).strip()
            second = str(col[1]).strip()
            name = first if second == "" else f"{first}_{second}"
            new_cols.append(name)
        df = df.copy()
        df.columns = new_cols
    return df

def compute_returns(price_series, method="simple"):
    s = pd.to_numeric(price_series, errors="coerce")
    if method == "log":
        return np.log(s / s.shift(1))
    return s.pct_change()

def find_date_and_close(df):
    date_col = next((c for c in df.columns if c.lower() in ["datetime","date"]), None)
    close_candidates = [c for c in df.columns if c.lower().startswith("close")]
    close_col = close_candidates[0] if close_candidates else None
    return date_col, close_col

def boxify(ax, lw=1.2, color="black", alpha=0.85):
    """Buat kotak (border) di sekeliling subplot."""
    for side in ["top", "right", "bottom", "left"]:
        ax.spines[side].set_visible(True)
        ax.spines[side].set_linewidth(lw)
        ax.spines[side].set_color(color)
        ax.spines[side].set_alpha(alpha)

def panel_label(ax, label, xpos=0.02, ypos=0.98):
    """Tambahkan label panel (a)-(d) di kiri-atas dalam koordinat axes."""
    ax.text(xpos, ypos, label, transform=ax.transAxes,
            ha="left", va="top", fontsize=12, fontweight="bold")

train_flat = flatten_cols(train_df).copy()
test_flat  = flatten_cols(test_df).copy()

date_col, close_col = find_date_and_close(train_flat)

if date_col is None or close_col is None:
    print("⚠️ Kolom tanggal atau close tidak ditemukan setelah flatten.")
    print("Kolom train:", list(train_flat.columns))
else:
    train_flat[date_col] = pd.to_datetime(train_flat[date_col])
    test_flat[date_col]  = pd.to_datetime(test_flat[date_col])
    train_flat = train_flat.sort_values(date_col).reset_index(drop=True)
    test_flat  = test_flat.sort_values(date_col).reset_index(drop=True)

    split_date = test_flat[date_col].iloc[0]

    all_df = pd.concat(
        [train_flat[[date_col, close_col]],
         test_flat[[date_col, close_col]]],
        axis=0, ignore_index=True
    ).sort_values(date_col).reset_index(drop=True)

    all_df["Return"] = compute_returns(all_df[close_col], method="simple")

    close_train = all_df[all_df[date_col] < split_date].copy()
    close_test  = all_df[all_df[date_col] >= split_date].copy()

    ret_train = close_train.dropna(subset=["Return"]).copy()
    ret_test  = close_test.dropna(subset=["Return"]).copy()

    ct_train = [int((y_train==0).sum()), int((y_train==1).sum())]
    ct_test  = [int((y_test==0).sum()),  int((y_test==1).sum())]

    plt.rcParams.update({
        "axes.titlesize": 12,
        "axes.labelsize": 10,
        "legend.fontsize": 9,
        "xtick.labelsize": 9,
        "ytick.labelsize": 9,
    })

    fig, axs = plt.subplots(2, 2, figsize=(14, 8), constrained_layout=True)

    ax = axs[0, 0]
    ax.plot(close_train[date_col], close_train[close_col], linewidth=2.0, label="Train")
    ax.plot(close_test[date_col],  close_test[close_col],  linewidth=2.0, label="Test")
    ax.axvline(split_date, color="red", linestyle="--", linewidth=1.6, alpha=0.9)  # red split line
    ymax = max(close_train[close_col].max(), close_test[close_col].max())
    ax.text(split_date, ymax*0.98, "← Train | Test →", fontsize=9, color="gray",
            ha="center", va="top", fontstyle="italic")
    ax.set_title("(a) Close Price: Train/Test Split", weight="bold")
    ax.set_xlabel("Time (Daily)")
    ax.set_ylabel("Close")
    ax.legend(frameon=True)
    ax.grid(False)
    boxify(ax)

    ax = axs[0, 1]
    ax.plot(ret_train[date_col], ret_train["Return"], linewidth=1.5, label="Train", alpha=0.9)
    ax.plot(ret_test[date_col],  ret_test["Return"],  linewidth=1.5, label="Test",  alpha=0.9)
    ax.axhline(0.0, color="black", linewidth=0.9, alpha=0.7)  # keep zero line for time-series return
    ax.axvline(split_date, color="red", linestyle="--", linewidth=1.6, alpha=0.9)  # red split line
    ymax_r = max(ret_train["Return"].abs().max(), ret_test["Return"].abs().max())
    ax.text(split_date, ymax_r*0.95, "← Train | Test →", fontsize=9, color="gray",
            ha="center", va="top", fontstyle="italic")
    ax.set_title("(b) Return (1-step): Train/Test Split", weight="bold")
    ax.set_xlabel("Time (Daily)")
    ax.set_ylabel("Return")
    ax.legend(frameon=True)
    ax.grid(False)
    boxify(ax)

    ax = axs[1, 0]
    ax.hist(ret_train["Return"].to_numpy(), bins=60, alpha=0.65, density=True, label="Train")
    ax.hist(ret_test["Return"].to_numpy(),  bins=60, alpha=0.65, density=True, label="Test")
    ax.axvline(0.0, color="red", linewidth=1.6, alpha=0.9)  # red zero line
    ax.set_title("(c) Return Distribution: Train vs Test", weight="bold")
    ax.set_xlabel("Return")
    ax.set_ylabel("Density")
    ax.legend(frameon=True)
    ax.grid(False)
    boxify(ax)

    ax = axs[1, 1]
    x = np.arange(2)
    w = 0.35
    ax.bar(x - w/2, ct_train, width=w, label="Train")
    ax.bar(x + w/2, ct_test,  width=w, label="Test")
    ax.set_xticks(x)
    ax.set_xticklabels(["Down (0)", "Up/Non-neg (1)"])
    ax.set_title("(d) Label Distribution: Train vs Test", weight="bold")
    ax.set_ylabel("Count")
    ax.legend(frameon=True)
    ax.grid(False)
    boxify(ax)

    pass

print('bins',len(axs[1,0].patches))
for k,rr in enumerate([ret_train,ret_test]):
 heights=np.histogram(rr.Return,bins=60,density=True)[0]
 assert np.allclose(heights,[bar.get_height() for bar in axs[1,0].patches[60*k:60*k+60]])

axs[0,1].legend(loc='upper left',frameon=True)
save(2,fig)
