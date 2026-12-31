import json,glob
R=[r for f in sorted(glob.glob('out*.json')) for r in json.load(open(f))]
ok=[r for r in R if len(r)==3]; bad=[r for r in ok if r[2]]
print('fonts',len(R),'checked',len(ok),'encoded glyphs checked',sum(r[1] for r in ok),'fonts with a different advance',len(bad),'errors',[r for r in R if len(r)==2 and 'error' in r[1]][:3])
al=[dict(h,font=r[0]) for r in bad for h in r[2].values()]
def cnt(name,f):
    s=[h for h in al if f(h)]; print(f'{name}: glyphs {len(s)} fonts {len(set(h["font"] for h in s))}'); return s
cnt('all',lambda h:1)
cnt('no ink at the location (non-rendering)',lambda h:not h['ink'])
cnt('with ink',lambda h:h['ink'])
cnt('own gvar entry',lambda h:h['gvar'])
cnt('composite',lambda h:h['comp'])
cnt('composite with USE_MY_METRICS',lambda h:h['umm'])
cnt('composite whose components have gvar',lambda h:h['compgvar'])
cnt('simple',lambda h:not h['comp'])
same=lambda a,b:a is not None and b is not None and abs(a-b)<=1
c1=cnt('CLASS1 gvar-per-spec advance (HarfBuzz without HVAR) == HVAR advance, instance differs',lambda h:same(h['G'],h['H']))
cnt('  of these with USE_MY_METRICS',lambda h:same(h['G'],h['H']) and h['umm'])
c2=cnt('CLASS2 gvar-per-spec advance != HVAR advance (font inconsistent)',lambda h:not same(h['G'],h['H']))
cnt('  class2 composite, components vary',lambda h:not same(h['G'],h['H']) and h['compgvar'])
cnt('  class2 where ink differs from the default ink',lambda h:not same(h['G'],h['H']) and h['ink']!=h['ink0'])
cnt('  class2 where ink is frozen (same as default)',lambda h:not same(h['G'],h['H']) and h['ink']==h['ink0'])
cnt('instance == gvar-per-spec',lambda h:same(h['I'],h['G']))
cnt('instance == default advance',lambda h:same(h['I'],h['D']))
cnt('fontTools instancer == hb-subset instance',lambda h:same(h['T'],h['I']))
cnt('fontTools instancer == HVAR',lambda h:same(h['T'],h['H']))
cnt('fontTools instancer missing',lambda h:h['T'] is None)
cnt('FreeType advance.x == HVAR',lambda h:same(h['Fa'],h['H']))
cnt('FreeType advance.x == instance',lambda h:same(h['Fa'],h['I']))
cnt('FreeType linearHoriAdvance == HVAR',lambda h:same(h['Fl'],h['H']))
cnt('FreeType missing',lambda h:h['Fa'] is None)
for k in (10,50,100,200): cnt(f'diff >= {k}/1000 em',lambda h:h['d']>=k)
cnt('ink sticks out right of the instance advance by more than 2% em',lambda h:h['ink'] and (h['ink'][1]-h['I'])*1000/h['upem']>20)
cnt('  same test against the HVAR advance',lambda h:h['ink'] and (h['ink'][1]-h['H'])*1000/h['upem']>20)
cnt('instance advance wider than HVAR',lambda h:h['I']>h['H'])
cnt('instance advance narrower than HVAR',lambda h:h['I']<h['H'])
cnt('ASCII',lambda h:32<=h['cp']<127)
cnt('Latin (below U+0250)',lambda h:h['cp']<0x250)
print('ROWS font|U+|name|loc|d|comp|umm|gvar|compgvar|D default|H hvar|G gvar-per-spec|I instance|T fonttools|Fa|Fl|ink|ink0')
for h in sorted(al,key=lambda h:(h['font'],-h['d'])):
    print('ROW',h['font'],'U+%04X'%h['cp'],h['name'],h['loc'],h['d'],int(h['comp']),int(h['umm']),int(h['gvar']),int(h['compgvar']),h['D'],h['H'],h['G'],h['I'],h['T'],h['Fa'],h['Fl'],h['ink'],h['ink0'],sep='|')
