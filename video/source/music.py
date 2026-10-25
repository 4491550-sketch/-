import numpy as np, wave, sys
SR=44100; DUR=30.0; BPM=125; beat=60/BPM
NOUT=int(SR*DUR); N=NOUT+3*SR; out=np.zeros(N)
def note(f,start,length,vol,kind='pluck'):
    s=int(start*SR); n=int(length*SR); 
    if s>=N: return
    n=min(n,N-s); t=np.arange(n)/SR
    if kind=='pluck':
        w=np.sign(np.sin(2*np.pi*f*t))*0.3+np.sin(2*np.pi*f*t)*0.7
        env=np.exp(-t*6)*np.minimum(1,t*200)
    elif kind=='bell':
        w=np.sin(2*np.pi*f*t)+0.4*np.sin(2*np.pi*f*2.01*t)+0.2*np.sin(2*np.pi*f*3*t)
        env=np.exp(-t*4)*np.minimum(1,t*300)
    elif kind=='bass':
        w=np.sin(2*np.pi*f*t)+0.3*np.sin(2*np.pi*f*2*t)
        env=np.minimum(1,t*100)*np.exp(-t*2.5)
    elif kind=='pad':
        w=sum(np.sin(2*np.pi*f*d*t) for d in (0.995,1,1.005))/3
        env=np.minimum(1,t*3)*np.minimum(1,(length-t)*3)
    out[s:s+n]+=w*env*vol
def kick(st):
    s=int(st*SR); n=min(int(.25*SR),N-s); t=np.arange(n)/SR
    f=50+120*np.exp(-t*30); out[s:s+n]+=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*12)*0.9
rng=np.random.default_rng(1)
def clap(st,vol=.35):
    s=int(st*SR); n=min(int(.15*SR),N-s); t=np.arange(n)/SR
    out[s:s+n]+=rng.uniform(-1,1,n)*np.exp(-t*30)*vol
def hat(st):
    s=int(st*SR); n=min(int(.04*SR),N-s); t=np.arange(n)/SR
    x=rng.uniform(-1,1,n); x=np.diff(x,prepend=0)
    out[s:s+n]+=x*np.exp(-t*90)*0.12
def whoosh(st):
    n=int(.6*SR); s=int(st*SR)-n//2
    if s<0: s=0
    n=min(n,N-s); t=np.arange(n)/SR; x=rng.uniform(-1,1,n)
    k=np.ones(8)/8; x=np.convolve(x,k,'same')
    out[s:s+n]+=x*np.sin(np.pi*t/(n/SR))**2*0.5
hz=lambda m:440*2**((m-69)/12)
# I - V - vi - IV in C major
chords=[[60,64,67],[55,59,62],[57,60,64],[53,57,60]]
bass=[36,31,33,29]
mel=[[72,76,79,76,74,76,72,74],[71,74,79,74,72,71,67,71],[72,76,81,79,76,74,72,76],[77,76,74,72,74,72,69,67]]
bar=4*beat; nbars=int(DUR/bar)+1
for b in range(nbars):
    t0=b*bar; c=b%4
    for m in chords[c]: note(hz(m),t0,bar,0.07,'pad')
    for i in range(8): note(hz(bass[c]+(12 if i%2 else 0)),t0+i*beat/2,beat/2,0.28,'bass')
    if t0>=1.0:
        for i in range(4): kick(t0+i*beat)
        for i in (1,3): clap(t0+i*beat)
        for i in range(8): hat(t0+i*beat/2+beat/4)
    if b>=1:
        for i,m in enumerate(mel[c]): note(hz(m),t0+i*beat/2,beat/2,0.16,'pluck')
# opening sparkle + scene transitions
for i,m in enumerate([72,76,79,84,88]): note(hz(m),0.6+i*0.09,1.2,0.15,'bell')
for st in (5,10,15,20,25): whoosh(st)
for i,m in enumerate([84,88,91,96]): note(hz(m),25.3+i*0.08,1.5,0.15,'bell')
# ending: fade
out=out[:NOUT]; fade=np.ones(NOUT); fs=int(27.5*SR); fade[fs:]=np.linspace(1,0,NOUT-fs); out*=fade
out=out/np.max(np.abs(out))*0.89
st=np.stack([out,out],1)
st=(st*32767).astype(np.int16)
w=wave.open(sys.argv[1],'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes()); w.close()
