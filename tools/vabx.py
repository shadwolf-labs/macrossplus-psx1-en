# Export every voice-length sample (>= 0.6 s) of the stage sound banks S\S*.BIN to work/audio/vab/Sxx_nn.wav
# (VAB header and its sample body are separate items of the pack). Run: python -I tools/vabx.py
import sys,os,struct,glob,wave
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from pack import walk
from vag import decode_block
out='work/audio/vab'; os.makedirs(out,exist_ok=True)
for p in sorted(glob.glob('work/disc/S/*.BIN')):
    L=[];walk(open(p,'rb').read(),p,out=L)
    raw=open(p,'rb').read(); cnt=struct.unpack_from('<I',raw)[0]; offs=list(struct.unpack_from(f'<{cnt}I',raw,4))+[len(raw)]
    items=[raw[offs[i]:offs[i+1]] for i in range(cnt)]
    for n,k,d in L:
        if k!='VAB': continue
        nprog,ntones,nvags=struct.unpack_from('<HHH',d,0x12)
        hdr=0x20+0x800+nprog*16*0x20
        sizes=[struct.unpack_from('<H',d,hdr+2*i)[0]*8 for i in range(1,nvags+1)]
        total=sum(sizes)
        body=[it for it in items if abs(len(it)-total)<64]
        if not body: print(p,'no body',total,[len(it) for it in items]); continue
        d=body[0]; pos=0
        for i,s in enumerate(sizes):
            blk=d[pos:pos+s]; pos+=s
            pcm=[];s1=s2=0
            for j in range(0,len(blk)-15,16): s1,s2=decode_block(blk[j:j+16],s1,s2,pcm)
            if len(pcm)<11025*0.6: continue
            w=wave.open(f"{out}/{os.path.basename(p)[:3]}_{i:02d}.wav",'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(22050)
            w.writeframes(struct.pack(f'<{len(pcm)}h',*pcm)); w.close()
print(len(os.listdir(out)))
