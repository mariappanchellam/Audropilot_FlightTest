import json, sys, math, numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.animation import FFMpegWriter
from mpl_toolkits.mplot3d.art3d import Line3DCollection
d=json.load(open(sys.argv[1])); idx=int(sys.argv[2]); out=sys.argv[3]; title=sys.argv[4]; sub=sys.argv[5]
s=d[idx]; R=np.array(s['rows']); t=R[:,0]; roll,pitch,yaw,p,q,r=R[:,1],R[:,2],R[:,3],R[:,4],R[:,5],R[:,6]
FPS=25; T=np.arange(0,t[-1],1/FPS)
def rot(ro,pi,ya):
    ro,pi,ya=map(math.radians,(ro,pi,ya))
    cr,sr,cp,sp,cy,sy=math.cos(ro),math.sin(ro),math.cos(pi),math.sin(pi),math.cos(ya),math.sin(ya)
    # body->NED
    return np.array([[cp*cy, sr*sp*cy-cr*sy, cr*sp*cy+sr*sy],[cp*sy, sr*sp*sy+cr*cy, cr*sp*sy-sr*cy],[-sp, sr*cp, cr*cp]])
arms=[np.array([math.cos(math.radians(a)),math.sin(math.radians(a)),0]) for a in (30,90,150,210,270,330)]
plt.rcParams.update({'font.size':10})
fig=plt.figure(figsize=(12.8,7.2),dpi=100)
fig.suptitle(title,fontsize=15,fontweight='bold',x=0.02,ha='left',y=0.975)
fig.text(0.02,0.925,sub,fontsize=10,color='#444')
ax3=fig.add_axes([0.0,0.06,0.46,0.82],projection='3d')
axs=[fig.add_axes([0.53,0.70-i*0.28,0.44,0.21]) for i in range(3)]
for a,y,lab,c in zip(axs,(roll,pitch,yaw),('Roll (deg)','Pitch (deg)','Yaw change (deg)'),('#2a6fdb','#d9822b','#3a9a5b')):
    a.plot(t,y,color=c,lw=1.3); a.set_ylabel(lab); a.set_xlim(0,t[-1]); a.grid(alpha=.3)
    lo,hi=min(y.min(),-5),max(y.max(),5); pad=(hi-lo)*.1; a.set_ylim(lo-pad,hi+pad)
    if s['summary']['moveStart'] is not None: a.axvspan(s['summary']['moveStart'],s['summary']['moveEnd'],color='#f2c94c',alpha=.18)
axs[-1].set_xlabel('Time since log start (s)')
cur=[a.axvline(0,color='k',lw=1) for a in axs]
info=fig.text(0.02,0.03,'',fontsize=11,family='monospace')
sm=s['summary']
fig.text(0.53,0.008,f"Onboard log 400 Hz, shown at 50 Hz.\nMax roll {sm['maxRoll']}°, max pitch {sm['maxPitch']}°, yaw span {sm['yawSpan']}°, peak roll rate {sm['peakP']}°/s",fontsize=9,color='#444')
def draw(k):
    ti=T[k]; i=min(np.searchsorted(t,ti),len(t)-1)
    ax3.cla(); ax3.set_xlim(-1.3,1.3); ax3.set_ylim(-1.3,1.3); ax3.set_zlim(-1.3,1.3)
    ax3.set_box_aspect((1,1,1)); ax3.view_init(elev=22,azim=-60); ax3.set_axis_off()
    M=rot(roll[i],pitch[i],yaw[i])
    conv=lambda v: np.array([v[1],v[0],-v[2]])  # NED -> ENU for plotting
    segs=[];cols=[]
    for j,a in enumerate(arms):
        e=conv(M@a); segs.append([[0,0,0],e]); cols.append('#d33' if j in (0,5) else '#333')
        ang=np.linspace(0,2*np.pi,24); rv=np.array([conv(M@(a+0.28*np.array([math.cos(x),math.sin(x),0]))) for x in ang])
        ax3.plot(rv[:,0],rv[:,1],rv[:,2],color='#888',lw=1)
    ax3.add_collection3d(Line3DCollection(segs,colors=cols,linewidths=4))
    nose=conv(M@np.array([1.2,0,0])); ax3.quiver(0,0,0,*nose,color='#d33',lw=2,arrow_length_ratio=.15)
    g=np.linspace(-1.2,1.2,5)
    for v in g:
        ax3.plot([v,v],[-1.2,1.2],[-1.25,-1.25],color='#ddd',lw=.6); ax3.plot([-1.2,1.2],[v,v],[-1.25,-1.25],color='#ddd',lw=.6)
    ax3.text2D(0.05,0.92,'CUAV X7 board, hexacopter frame (red = front)',transform=ax3.transAxes,fontsize=9,color='#555')
    for c in cur: c.set_xdata([ti,ti])
    info.set_text(f"t={ti:5.1f}s  roll={roll[i]:7.1f}°  pitch={pitch[i]:6.1f}°  yaw={yaw[i]:6.1f}°")
w=FFMpegWriter(fps=FPS,codec='libx264',extra_args=['-pix_fmt','yuv420p','-crf','28','-preset','medium','-movflags','+faststart'])
with w.saving(fig,out,100):
    for k in range(len(T)):
        draw(k); w.grab_frame()
print('done',out)
