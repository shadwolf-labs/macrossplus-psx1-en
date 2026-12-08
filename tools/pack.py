import os,struct,sys,collections
def is_pack(d):
    if len(d)<8: return None
    n=struct.unpack_from('<I',d,0)[0]
    if not 1<=n<=2000 or 4+4*n>len(d): return None
    offs=struct.unpack_from(f'<{n}I',d,4)
    if offs[0]!=4+4*n and offs[0]!=(4+4*n+3)//4*4 and not (offs[0]>=4+4*n and offs[0]<=4+4*n+16): return None
    if any(b<a for a,b in zip(offs,offs[1:])) or offs[-1]>len(d): return None
    return list(offs)+[len(d)]
def kind(d):
    if len(d)>=8 and d[:4]==b'\x10\0\0\0' and d[4] in (0,1,2,3,8,9): return 'TIM%d'%({0:4,8:4,1:8,9:8,2:16,3:24}[d[4]])
    if d[:4]==b'\x41\0\0\0': return 'TMD'
    if d[:4]==b'pBAV': return 'VAB'
    if d[:4] in (b'pQES',b'SEQp'): return 'SEQ'
    if d[:4]==b'VAGp': return 'VAG'
    return None
stats=collections.Counter(); per=collections.defaultdict(collections.Counter)
def walk(d,name,depth=0,out=None):
    k=kind(d)
    if k: stats[k]+=1; per[name.split(':')[0]][k]+=1; (out.append((name,k,d)) if out is not None else None); return
    p=is_pack(d) if depth<4 else None
    if p:
        for i in range(len(p)-1):
            walk(d[p[i]:p[i+1]],f'{name}:{i}',depth+1,out)
    else:
        stats['other']+=1; per[name.split(':')[0]]['other']+=1
if __name__=='__main__':
    for root,_,fs in os.walk('.'):
        for f in sorted(fs):
            p=os.path.join(root,f)[2:].replace(chr(92),'/')
            if p.endswith(('.STR','.XA')) or p.startswith('P/') or p.startswith('SLPS') : continue
            walk(open(p,'rb').read(),p)
    print(stats)
    for k,v in per.items(): print(k,dict(v))
