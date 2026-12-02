#!/usr/bin/env python3
"""Generate a parameter-driven hydraulic cylinder DXF using ezdxf.
Edit PARAMS below and rerun to regenerate geometry. This is an external parametric generator,
not AutoCAD native constraint history. Units are millimetres.
"""
import ezdxf, math
PARAMS={"bore":80.0,"rod_dia":40.0,"stroke":250.0,"wall":8.0,"piston_thk":20.0,"cap_thk":25.0,"port_dia":12.0}
assert PARAMS['rod_dia'] < PARAMS['bore'] and PARAMS['wall']>0
D=ezdxf.new('R2013'); D.units=ezdxf.units.MM; M=D.modelspace()
for n,col in [('CYL-BARREL',4),('CYL-ROD',1),('CYL-PISTON',3),('CYL-ENDCAP',5),('CYL-PORT',2),('CYL-DIMS',7)]: D.layers.new(n,dxfattribs={'color':col})
b=PARAMS['bore']; r=PARAMS['rod_dia']; st=PARAMS['stroke']; wall=PARAMS['wall']; L=st+2*PARAMS['cap_thk']+PARAMS['piston_thk']+100
def ring(x,rad,layer):
    pts=[(x,rad*math.cos(i*2*math.pi/48),rad*math.sin(i*2*math.pi/48)) for i in range(48)]; M.add_polyline3d(pts,close=True,dxfattribs={'layer':layer})
for x in [0,L]: ring(x,b/2+wall,'CYL-BARREL'); ring(x,b/2,'CYL-BARREL')
for i in range(12):
    a=2*math.pi*i/12; y=(b/2+wall)*math.cos(a); z=(b/2+wall)*math.sin(a); M.add_line((0,y,z),(L,y,z),dxfattribs={'layer':'CYL-BARREL'})
ring(PARAMS['cap_thk'],b/2,'CYL-PISTON'); ring(PARAMS['cap_thk']+PARAMS['piston_thk'],b/2,'CYL-PISTON')
ring(L-25,r/2,'CYL-ROD'); ring(L+st,r/2,'CYL-ROD');
for i in range(12):
 a=2*math.pi*i/12; y=r/2*math.cos(a); z=r/2*math.sin(a); M.add_line((L-25,y,z),(L+st,y,z),dxfattribs={'layer':'CYL-ROD'})
M.add_text(f'HYDRAULIC CYLINDER | BORE {b:.0f} | ROD {r:.0f} | STROKE {st:.0f}',dxfattribs={'layer':'CYL-DIMS','height':18,'insert':(0,b+wall+35,0)})
D.saveas('Hydraulic_Cylinder_Parametric_Generated.dxf')
print('Generated with',PARAMS)
