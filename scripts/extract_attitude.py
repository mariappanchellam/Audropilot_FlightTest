import sys, json, math
from pymavlink import mavutil
import numpy as np
def load(path, step):
    m=mavutil.mavlink_connection(path)
    ang=[];rate=[]
    while True:
        x=m.recv_match(type=['ANG','RATE'],blocking=False)
        if x is None: break
        if x.get_type()=='ANG': ang.append((x.TimeUS/1e6,x.Roll,x.Pitch,x.Yaw))
        else: rate.append((x.TimeUS/1e6,x.R,x.P,x.Y))
    A=np.array(ang); Rt=np.array(rate)
    n=min(len(A),len(Rt)); A=A[:n]; Rt=Rt[:n]
    t0=A[0,0]; t=A[:,0]-t0
    yaw=np.degrees(np.unwrap(np.radians(A[:,3]))); yaw-=yaw[0]
    roll=A[:,1]; pitch=A[:,2]
    p,q,r=Rt[:,1],Rt[:,2],Rt[:,3]
    # RATE R/P/Y logged in deg/s? check magnitude
    return t,roll,pitch,yaw,p,q,r
def quat_three(roll,pitch,yaw):
    cr,sr=math.cos(math.radians(roll)/2),math.sin(math.radians(roll)/2)
    cp,sp=math.cos(math.radians(pitch)/2),math.sin(math.radians(pitch)/2)
    cy,sy=math.cos(math.radians(yaw)/2),math.sin(math.radians(yaw)/2)
    w=cr*cp*cy+sr*sp*sy; x=sr*cp*cy-cr*sp*sy; y=cr*sp*cy+sr*cp*sy; z=cr*cp*sy-sr*sp*cy
    # NED->three: three=(E, -D, -N): vector part maps the same way (proper rotation, det=+1)
    return (y, -z, -x, w)
out=[]
specs=json.loads(sys.argv[1])
for s in specs:
    t,roll,pitch,yaw,p,q,r=load(s['file'],s['step'])
    print(s['name'],'max|p|',np.abs(p).max(),'rad?' )
    if np.abs(p).max()<50 and np.abs(p).max()>0.5: p,q,r=np.degrees(p),np.degrees(q),np.degrees(r)
    idx=np.arange(0,len(t),s['step'])
    mag=np.sqrt(p**2+q**2+r**2)
    mv=np.where(mag>15)[0]
    if len(mv): ms,me=t[mv[0]],t[mv[-1]]
    else: ms=me=None
    sel=(t>=ms)&(t<=me) if ms is not None else np.ones_like(t,bool)
    rms=lambda a: float(np.sqrt(np.mean(a[sel]**2)))
    summ=dict(duration=round(float(t[-1]),1), moveStart=None if ms is None else round(float(ms),1), moveEnd=None if me is None else round(float(me),1),
      maxRoll=round(float(np.abs(roll).max()),1), maxPitch=round(float(np.abs(pitch).max()),1), yawSpan=round(float(yaw.max()-yaw.min()),1),
      rmsRoll=round(rms(roll),1), rmsPitch=round(rms(pitch),1),
      peakP=round(float(np.abs(p).max())), peakQ=round(float(np.abs(q).max())), peakR=round(float(np.abs(r).max())),
      rateHz=round(len(t)/t[-1]))
    rows=[]
    for i in idx:
        qx,qy,qz,qw=quat_three(roll[i],pitch[i],yaw[i])
        rows.append([round(float(t[i]),3),round(float(roll[i]),2),round(float(pitch[i]),2),round(float(yaw[i]),2),round(float(p[i]),1),round(float(q[i]),1),round(float(r[i]),1),round(qx,4),round(qy,4),round(qz,4),round(qw,4)])
    out.append(dict(name=s['name'],sub=s['sub'],summary=summ,rows=rows))
    print(summ)
json.dump(out,open(sys.argv[2],'w'),separators=(',',':'))
