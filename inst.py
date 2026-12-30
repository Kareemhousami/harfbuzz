import unicodedata as ud,uharfbuzz as hb,random,sys,time,json,collections,math
seed,secs=int(sys.argv[1]),float(sys.argv[2]); R=random.Random(seed); t0=time.time()
import glob,os,signal
F=[]; D={}
fs=sorted(glob.glob('fonts/*.ttf')); R.shuffle(fs)
for p in fs[:18]:
    f=os.path.basename(p)
    try:
        fc=hb.Face(hb.Blob.from_file_path(p)); ax=[(x.tag,x.min_value,x.default_value,x.max_value) for x in fc.axis_infos]
        if ax: D[f]=(fc,ax,sorted(fc.unicodes)); F.append(f)
    except Exception as e: print(f,e,file=sys.stderr)
class Pen:
    def __init__(s): s.v=[]
    def moveTo(s,p): s.v.append(('M',p))
    def lineTo(s,p): s.v.append(('L',p))
    def qCurveTo(s,*p): s.v.append(('Q',*p))
    def curveTo(s,*p): s.v.append(('C',*p))
    def closePath(s): s.v.append(('Z',))
    def endPath(s): s.v.append(('E',))
def outline(font,g):
    p=Pen(); font.draw_glyph_with_pen(g,p); return p.v
def odiff(a,b):
    if [x[0] for x in a]!=[x[0] for x in b] or [len(x) for x in a]!=[len(x) for x in b]: return 'structure'
    return max([0]+[max(abs(p[0]-q[0]),abs(p[1]-q[1])) for x,y in zip(a,b) for p,q in zip(x[1:],y[1:])])
def shape(font,t,feat,dirn):
    b=hb.Buffer(); b.add_str(t); b.guess_segment_properties()
    if dirn: b.direction=dirn
    hb.shape(font,b,feat); return [(i.codepoint,i.cluster,p.x_advance,p.y_advance,p.x_offset,p.y_offset) for i,p in zip(b.glyph_infos,b.glyph_positions)]
UP={f:D[f][0].upem/1000 for f in F}
bad=collections.OrderedDict(); n=0
def rep(k,sz,*a):
    b=bad.setdefault(k,[0,'',10**9]); b[0]+=1
    if sz<b[2]: b[1],b[2]=' | '.join(map(str,a)),sz
def rnd(lo,hi):
    return lo if lo==hi else min(hi,max(lo,R.choice((lo,hi,round(R.uniform(lo,hi),R.choice((0,0,2)))))))
while time.time()-t0<secs:
    f=R.choice(F); fc,ax,un=D[f]; n+=1
    k=R.choice((3,12,40)); s=R.randrange(len(un)); cps=un[s:s+k] if R.random()<.5 else R.sample(un,min(k,len(un))); cps=list(set(cps)|({65,86,84,111,102,105} if R.random()<.5 else set()))
    inp=hb.SubsetInput(); cps=[c for c in cps if ud.normalize('NFD',chr(c))==chr(c) and not ud.combining(chr(c)) and ud.category(chr(c)) not in('Cf','Mn','Zs','Mc')] or [65]; cps.append(32); inp.unicode_set.update(cps); fl=hb.SubsetFlags.RETAIN_GIDS|hb.SubsetFlags.NOTDEF_OUTLINE
    if R.random()<.3: fl|=hb.SubsetFlags.NO_HINTING
    if R.random()<.3 and hasattr(hb.SubsetFlags,'OPTIMIZE_IUP_DELTAS'): fl|=hb.SubsetFlags.OPTIMIZE_IUP_DELTAS
    inp.flags=fl; feats={}
    if R.random()<.5: inp.layout_feature_tag_set.invert() if False else inp.layout_feature_tag_set.update([int.from_bytes(q.encode(),'big') for q in ['smcp','onum','salt','ss01','ss02','frac','case','zero','calt']]); feats={t:True for t in R.sample(['smcp','onum','salt','ss01','ss02','frac','case','zero','calt'],2)}
    lim={}; desc=[]
    for t,a,d,b in ax:
        r=R.random()
        if r<.35: v=rnd(a,b); inp.pin_axis_location(fc,t,v); lim[t]=(v,v); desc.append(f'{t}={v}')
        elif r<.8:
            lo,hi=sorted((rnd(a,b),rnd(a,b)))
            if lo==hi: lim[t]=(a,b); continue
            nd=min(max(d,lo),hi) if R.random()<.5 else rnd(lo,hi)
            try: inp.set_axis_range(fc,t,lo,hi,nd)
            except TypeError: inp.set_axis_range(fc,t,(lo,nd,hi))
            lim[t]=(lo,hi); desc.append(f'{t}={lo}:{nd}:{hi}')
        else: lim[t]=(a,b)
    desc=' '.join(desc)
    try: nf=inp.subset(fc)
    except Exception as e: rep('EXC '+repr(e)[:80],len(desc),f,desc); continue
    A,B=hb.Font(fc),hb.Font(nf)
    for _ in range(3):
        L={t:rnd(*lim[t]) for t in lim}; A.set_variations(L); B.set_variations({t:v for t,v in L.items() if lim[t][0]!=lim[t][1]}); loc=' '.join(f'{t}={v}' for t,v in L.items())
        txt=''.join(chr(R.choice(cps)) for _ in range(R.randint(2,9))); dr=None
        x,y=shape(A,txt,feats,dr),shape(B,txt,feats,dr)
        if [i[:2] for i in x]!=[i[:2] for i in y]: rep('shape glyphs '+f,len(txt)+len(desc),desc,'at',loc,ascii(txt),feats,dr,x,y); continue
        dv=max(abs(p-q) for i,j in zip(x,y) for p,q in zip(i[2:],j[2:]))
        if dv>3*UP[f]+1: rep('positions '+f,len(txt)+len(desc),dv,desc,'at',loc,ascii(txt),feats,dr,x,y)
        for g in {i[0] for i in x}:
            o,p=outline(A,g),outline(B,g); e=odiff(o,p)
            if e=='structure' or e>3*UP[f]+1: rep('outline '+f+(' structure' if e=='structure' else ''),len(desc)+len(loc),e,desc,'at',loc,'glyph',g,A.get_glyph_name(g))
            e1,e2=A.get_glyph_extents(g),B.get_glyph_extents(g)
            if e1 and e2 and max(abs(p-q) for p,q in zip(e1,e2))>5*UP[f]+2: rep('extents '+f,len(desc),desc,loc,g,e1,e2)
        m1=A.get_font_extents('ltr'); m2=B.get_font_extents('ltr')
        if max(abs(p-q) for p,q in zip((m1.ascender,m1.descender,m1.line_gap),(m2.ascender,m2.descender,m2.line_gap))  )>3*UP[f]+1: rep('font extents '+f,len(desc),desc,loc,m1,m2)
        for tg in ('xhgt','cpht','undo','unds','stro','sbyo'):
            try:
                T=getattr(hb.OTMetricsTag,{'xhgt':'X_HEIGHT','cpht':'CAP_HEIGHT','undo':'UNDERLINE_OFFSET','unds':'UNDERLINE_SIZE','stro':'STRIKEOUT_OFFSET','sbyo':'SUBSCRIPT_EM_Y_OFFSET'}[tg]); u,v=A.get_metric_position(T),B.get_metric_position(T)
                if u is not None and v is not None and abs(u-v  )>3*UP[f]+1: rep(f'metric {tg} '+f,len(desc),desc,loc,u,v)
            except AttributeError: pass
print(json.dumps(dict(n=n,bad=bad)))
