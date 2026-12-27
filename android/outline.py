"""Produce closed, clean letter solids from our OFL typeface. Run with fonttools and shapely >=2.1."""
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen
from pathlib import Path
from shapely import Polygon, union_all, make_valid, constrained_delaunay_triangles
import string
import json

root=Path(__file__).resolve().parent
font=TTFont(root/'app/src/main/res/font/bricolage.ttf')
glyphs=font.getGlyphSet()
class Pen(BasePen):
    def __init__(self):
        super().__init__(glyphs)
        self.loops=[]
    def _moveTo(self,p):
        self.loops.append([p])
    def _lineTo(self,p):
        self.loops[-1].append(p)
    def _qCurveToOne(self,control,end):
        start=self.loops[-1][-1]
        for n in range(1,6):
            t=n*.2
            self._lineTo(tuple(round(start[i]*(1-t)**2+2*control[i]*(1-t)*t+end[i]*t**2,3) for i in (0,1)))
    def _curveToOne(self,c,d,end):
        start=self.loops[-1][-1]
        for n in range(1,8):
            t=n/7
            self._lineTo(tuple(round(start[i]*(1-t)**3+3*c[i]*t*(1-t)**2+3*d[i]*(1-t)*t*t+end[i]*t**3,3) for i in (0,1)))

def letter(code):
    glyph=glyphs[font.getBestCmap()[ord(code)]]
    pen=Pen();glyph.draw(pen)
    shells=[];holes=[]
    contours=[Polygon(path) for path in pen.loops]
    outer=max(contours,key=lambda p:p.area).exterior.is_ccw if contours else False
    for p in contours:
        (shells if p.exterior.is_ccw==outer else holes).append(make_valid(p))
    form=union_all(shells).difference(union_all(holes)).simplify(1.25)
    pts={}
    faces=[]
    def vertex(p):
        if p not in pts:pts[p]=2*len(pts)
        return pts[p]
    for piece in getattr(form,'geoms',[form]):
        for ring in [piece.exterior,*piece.interiors]:
            points=ring.coords
            for a,b in zip(points,points[1:]):
                i,j=vertex(a),vertex(b)
                faces.append((i,j,j+1,i+1))
        for t in constrained_delaunay_triangles(piece).geoms:
            a,b,c=map(vertex,list(t.exterior.coords)[:3])
            faces.append((a,b,c))
            faces.append((c+1,b+1,a+1))
    return [glyph.width,list(pts),faces]

result={c:letter(c) for c in string.ascii_uppercase+string.digits+' '}
dest=root/'build'/'letters.json'
dest.parent.mkdir(exist_ok=True)
dest.write_text(json.dumps(result,separators=(',',':'))+'\n')
