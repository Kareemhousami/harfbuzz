s=$1; t=$2; f=${3:-fuzz.py}; for i in 0 1 2 3; do python $f $((s+i)) $t > o_$i.json 2> e_$i.txt & done; wait
python - <<'P'
import json,collections
T=collections.OrderedDict(); n=0
for i in range(4):
    s=open(f'o_{i}.json').read()
    if not s: print('worker',i,'died',open(f'e_{i}.txt').read()[-600:]); continue
    d=json.loads(s); n+=d['n']
    for k,(c,e,l) in d['bad'].items():
        x=T.setdefault(k,[0,'',10**9]); x[0]+=c
        if l<x[2]: x[1],x[2]=e,l
print(n,'fonts')
for k,(c,e,l) in sorted(T.items(),key=lambda z:-z[1][0]): print(c,k,'\n      ',e[:600])
P
