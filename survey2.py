# Detail survey: for every encoded glyph whose advance in an hb-subset instance differs from
# the variable font at the same location, record what each implementation gives and whether it has ink.
import sys,json,glob,os,io
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
import uharfbuzz as hb
try:
    import freetype
except Exception as e:
    freetype=None; print('no freetype',e,file=sys.stderr)
part,parts=int(sys.argv[1]),int(sys.argv[2]); out=[]
def ink(f,g):
    e=f.get_glyph_extents(g)
    return None if e is None or e.width==0 else [e.x_bearing,e.x_bearing+e.width]
for p in sorted(glob.glob('gf/*.ttf'))[part::parts]:
    try:
        t=TTFont(p,lazy=True)
        if 'HVAR' not in t or 'gvar' not in t or 'glyf' not in t: out.append([os.path.basename(p),'skip']); continue
        data=open(p,'rb').read(); fc=hb.Face(data); A=hb.Font(fc); D=hb.Font(fc)
        ax=t['fvar'].axes; cm=t.getBestCmap(); go=t.getGlyphOrder(); gid={n:i for i,n in enumerate(go)}
        gv=t['gvar'].variations; rev={}
        for c,n in sorted(cm.items()): rev.setdefault(n,c)
        locs=[{a.axisTag:v} for a in ax for v in (a.minValue,a.maxValue) if v!=a.defaultValue]
        hits={}; N=None; ftf=None
        for loc in locs:
            full={a.axisTag:loc.get(a.axisTag,a.defaultValue) for a in ax}
            i=hb.SubsetInput(); i.unicode_set.update(list(cm)); i.flags=hb.SubsetFlags.RETAIN_GIDS
            for k,v in full.items(): i.pin_axis_location(fc,k,v)
            B=hb.Font(i.subset(fc)); A.set_variations(loc)
            bad=[n for n in rev if abs(A.get_glyph_h_advance(gid[n])-B.get_glyph_h_advance(gid[n]))*1000/fc.upem>3]
            if not bad: continue
            if N is None:
                t2=TTFont(io.BytesIO(data)); del t2['HVAR']; o=io.BytesIO(); t2.save(o); N=hb.Font(hb.Face(o.getvalue()))
            N.set_variations(loc)
            T=None
            try:
                q=instancer.instantiateVariableFont(TTFont(io.BytesIO(data)),full); o=io.BytesIO(); q.save(o); T=hb.Font(hb.Face(o.getvalue())); qgid={n:i for i,n in enumerate(q.getGlyphOrder())}
            except Exception as e: print('ft instancer',p,repr(e)[:100],file=sys.stderr)
            F=None
            if freetype:
                try:
                    if ftf is None: ftf=freetype.Face(p)
                    ftf.set_var_design_coords([full[a.axisTag] for a in ax]); F=ftf
                except Exception as e: print('freetype',p,repr(e)[:100],file=sys.stderr)
            for n in bad:
                g=gid[n]; H=A.get_glyph_h_advance(g); I=B.get_glyph_h_advance(g); d=round(abs(H-I)*1000/fc.upem)
                if n in hits and hits[n]['d']>=d: continue
                gl=t['glyf'][n]; comp=gl.isComposite()
                fa=fl=None
                if F:
                    try:
                        F.load_glyph(g,freetype.FT_LOAD_NO_SCALE); fa=F.glyph.advance.x; fl=F.glyph.linearHoriAdvance
                    except Exception as e: print('ftload',p,n,repr(e)[:80],file=sys.stderr)
                hits[n]=dict(cp=rev[n],name=n,loc=loc,d=d,upem=fc.upem,comp=comp,
                    umm=bool(comp and any(c.flags&0x200 for c in gl.components)),
                    gvar=bool(gv.get(n)),compgvar=bool(comp and any(gv.get(c.glyphName) for c in gl.components)),
                    D=D.get_glyph_h_advance(g),H=H,G=N.get_glyph_h_advance(g),I=I,
                    T=(T.get_glyph_h_advance(qgid[n]) if T and n in qgid else None),Fa=fa,Fl=fl,
                    ink=ink(A,g),ink0=ink(D,g))
        out.append([os.path.basename(p),len(rev),hits])
    except Exception as e: out.append([os.path.basename(p),'error '+repr(e)[:80]])
json.dump(out,open(f'out{part}.json','w'))
