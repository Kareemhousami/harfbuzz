# For every variable TrueType font: glyphs whose HVAR advance varies, but whose own gvar phantom points do not say so
import sys,json,glob,os,urllib.parse
from fontTools.ttLib import TTFont
from fontTools.varLib.varStore import VarStoreInstancer
from fontTools.varLib.models import normalizeLocation
import uharfbuzz as hb, itertools
part,parts=int(sys.argv[1]),int(sys.argv[2]); out=[]
for p in sorted(glob.glob('gf/**/*.ttf',recursive=True))[part::parts]:
    try:
        t=TTFont(p,lazy=True)
        if 'HVAR' not in t or 'gvar' not in t or 'glyf' not in t: out.append([os.path.basename(p),'skip']); continue
        data=open(p,'rb').read(); fc=hb.Face(data); A=hb.Font(fc); ax=t['fvar'].axes; rev={}
        cm=t.getBestCmap(); go=t.getGlyphOrder(); gid={n:i for i,n in enumerate(go)}
        for c,n in cm.items(): rev.setdefault(n,c)
        hits={}
        gv=t['gvar'].variations; cand=[n for n in cm.values() if not gv.get(n)]
        locs=[{a.axisTag:v} for a in ax for v in (a.minValue,a.maxValue) if v!=a.defaultValue]
        for loc in locs:
            i=hb.SubsetInput(); i.unicode_set.update(list(cm)); i.flags=hb.SubsetFlags.RETAIN_GIDS
            for a in ax: i.pin_axis_location(fc,a.axisTag,loc.get(a.axisTag,a.defaultValue))
            B=hb.Font(i.subset(fc)); A.set_variations(loc)
            for c,n in cm.items():
                x,y=A.get_glyph_h_advance(gid[n]),B.get_glyph_h_advance(gid[n]); d=abs(x-y)*1000/fc.upem
                if d>3:
                    h=hits.setdefault(n,[c,0,0,0,bool(gv.get(n)),t['glyf'][n].isComposite()]);
                    if d>h[1]: h[1:4]=[round(d),x,y]
        out.append([os.path.basename(p),len(cm),hits])
    except Exception as e: out.append([os.path.basename(p),'error '+repr(e)[:80]])
json.dump(out,open(f'out{part}.json','w'))
