import json,glob,unicodedata as u
R=[r for f in glob.glob('out*.json') for r in json.load(open(f))]
ok=[r for r in R if len(r)==3]; bad=[r for r in ok if r[2]]
print('fonts',len(R),'checked',len(ok),'with a wrong width after pinning',len(bad),'| other',len(R)-len(ok),[r for r in R if len(r)==2 and 'error' in r[1]][:3])
big=[r for r in bad if any(h[1]>=10 for h in r[2].values())]; print('off by 1% of the em or more',len(big))
lat=[r for r in big if any(h[1]>=10 and (h[0]<0x250) for h in r[2].values())]; print('with such a Latin letter, digit or mark',len(lat))
asc=[r for r in big if any(h[1]>=10 and (32<=h[0]<127) for h in r[2].values())]; print('with an ASCII one',len(asc))
al=[h for r in bad for h in r[2].values()]; print('glyphs',len(al),'no gvar entry',sum(not h[4] for h in al),'composite',sum(h[5] for h in al))
for r in asc: print('ASCII',r[0],[(chr(h[0]),*h[1:6]) for h in r[2].values() if h[1]>=10 and 32<=h[0]<127][:8])
for r in sorted(big,key=lambda r:-max(h[1] for h in r[2].values()))[:30]: print(r[0],len(r[2]),[(chr(h[0]),*h[1:6]) for h in sorted(r[2].values(),key=lambda h:-h[1])[:3]])
