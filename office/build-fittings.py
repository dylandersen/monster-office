"""Sculpt the workroom's curved fittings in Blender. Safe in a populated file."""
from math import sin, cos, pi
import bmesh, json, struct
from base64 import b64encode
from pathlib import Path

def build(folder):
    assets = {}
    def loft(name, rings, sides=32, exponent=1, bend=None, samples=1):
        # Rings run from the base to the crown. Subtle piping is part of the profile.
        bm = bmesh.new()
        rows = []
        # Uniform cubic B-splines have continuous curvature at each section.
        # Repeating the end controls keeps the seating and floor planes exact.
        if samples>1:
            pts=[rings[0]]*2+rings+[rings[-1]]*2
            curve=[]
            for i in range(len(pts)-3):
                for j in range(samples):
                    t=j/samples
                    weights=((1-t)**3, 3*t**3-6*t**2+4, -3*t**3+3*t**2+3*t+1, t**3)
                    curve.append(tuple(sum(pts[i+k][d]*weights[k] for k in range(4))/6 for d in range(3)))
            rings=curve+[rings[-1]]
        for y,w,d in rings:
            row = []
            for i in range(sides):
                angle = i * 2 * pi/sides
                # Redistribute samples to avoid long flat chords across the
                # front of a curved backrest. Upholstery corners use power spacing.
                u,v=cos(angle),sin(angle)
                if name=="shell":
                    f=(abs(u)**3.2+abs(v)**3.2)**(-1/3.2)
                    x,z=w*u*f,d*v*f
                else:
                    x=w*(1 if u>=0 else -1)*abs(u)**exponent
                    z=d*(1 if v>=0 else -1)*abs(v)**exponent
                pos = bend(x,y,z) if bend else (x,y,z)
                row.append(bm.verts.new(pos))
            if rows:
                for j in range(sides):
                    bm.faces.new([rows[-1][j-1],row[j-1],row[j],rows[-1][j]])
            rows.append(row)
        bm.faces.new(rows[0])
        bm.faces.new(rows[-1][::-1])
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
        bmesh.ops.triangulate(bm,faces=bm.faces[:])
        bm.normal_update()
        assert all(e.is_manifold for e in bm.edges)
        assert bm.calc_volume()>0
        bm.verts.index_update()
        assets[name]=[[round(n,5) for v in bm.verts for n in v.co],[v.index for f in bm.faces for v in f.verts]]
        bm.free()

    # A single bent, cushioned backrest. Its silhouette is a continuous
    # superellipse, with a gentle lumbar roll and no clipped top edge.
    profile=[]
    for i in range(57):
        a=(i/56-.5)*(pi-.058)
        u,v=cos(a),sin(a)
        f=(abs(u)**3.27+abs(v)**3.27)**(-1/3.27)
        y=.624*(1+v*f)
        profile.append((y,(.842-.037*y)*u*f, .116*(u*f)**.82))
    loft("shell",profile,72,1,
         lambda x,y,z:(x,y,z+.236*x*x-.12*y+.055*sin(y*4)))
    loft("pad",[(-.14,.76,.65),(-.12,.86,.72),(-.09,.89,.77),(.038,.89,.79),(.05,.894,.8),
                (.065,.89,.791),(.096,.864,.766),(.13,.766,.686),(.14,.58,.51)],72,.43,samples=3)
    loft("shade",[(.02,.62,.62),(.01,.68,.68),(.035,.71,.71),(.07,.71,.71),(.083,.677,.677),
                  (.104,.668,.668),(.214,.57,.57),(.285,.42,.42),(.32,.24,.24),(.341,.164,.164),
                  (.40,.14,.14),(.44,.14,.14),(.47,.122,.122)],64,samples=2)
    loft("urn",[(0,.344,.344),(.022,.40,.40),(.25,.46,.46),(.56,.48,.48),(.76,.45,.45),(.81,.435,.435),
                (.822,.45,.45),(.864,.45,.45),(.884,.42,.42)],56,samples=2)
    loft("frond",[(0,.016,.024),(.2,.043,.031),(.36,.163,.045),(.52,.211,.048),(.73,.16,.037),
                  (.83,.127,.024),(.91,.085,.02),(.965,.051,.014),(1,.011,.01)],14,1,
         lambda x,y,z:(x+.14*y*y,y,z+.81*y*y+.52*abs(x)))
    loft("banquette",[(0,.97,.98),(.04,1,1),(.19,1,1),(.21,.995,.996),(.23,1,1),(.268,.969,.97),(.28,.88,.885)],80,.30,samples=3)
    # One continuous enamel dome and rolled lip replace the intersecting
    # cone and ellipsoid of the previous task light.
    loft("dome",[(-.214,.22,.22),(-.212,.246,.246),(-.19,.257,.257),
                 (-.155,.254,.254),(.014,.204,.204),(.108,.167,.167),
                 (.155,.109,.109),(.168,.067,.067),(.17,.042,.042)],56,samples=3)
    loft("worktop",[(0,1.861,.61),(.002,1.894,.637),(.013,1.907,.648),
                    (.029,1.915,.655),(.085,1.915,.655),(.103,1.905,.647),
                    (.114,1.891,.635),(.116,1.855,.607)],96,.149,samples=2)
    loft("base",[(0,.203,.203),(.003,.224,.224),(.012,.23,.23),(.052,.23,.23),
                 (.08,.219,.219),(.085,.193,.193)],56,samples=2)
    # The long worktop uses half the coordinate scale of the smaller fittings. Use signed 16-bit
    # coordinates and unsigned 16-bit triangle indices for offline and web.
    def encode(values,fmt):
        return b64encode(struct.pack("<"+str(len(values))+fmt,*values)).decode()
    packed={key:[encode([round(x*(12288 if key=="worktop" else 24576)) for x in vertices],"h"),encode(indices,"H")]
            for key,(vertices,indices) in assets.items()}
    output=Path(folder)/"fittings.js"
    output.write_text("// Generated by Blender with build-fittings.py\nexport const fittings = "+json.dumps(packed,separators=(',',':'))+";\n")
    return {name:len(f[1])//3 for name,f in assets.items()}

if __name__ == "__main__":
    print(build(Path(__file__).parent))
