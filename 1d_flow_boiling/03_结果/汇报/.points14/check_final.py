import zipfile, re, io, hashlib, json
from pathlib import Path
import openpyxl as xl
from lxml import etree as e
def inspect(path):
 f=zipfile.ZipFile(path)
 print(path,hashlib.sha256(Path(path).read_bytes()).hexdigest())
 ns={'m':'http://schemas.openxmlformats.org/officeDocument/2006/math','a':'http://schemas.openxmlformats.org/drawingml/2006/main'}
 def xp(t,s):return t.xpath(s,namespaces=ns)
 slides=[e.fromstring(f.read(f'ppt/slides/slide{i}.xml')) for i in range(1,22)]
 charts=[e.fromstring(f.read(k)) for k in f.namelist() if re.search(r'/charts/chart\d+\.xml$',k)]
 notes=[e.fromstring(f.read(k)) for k in f.namelist() if re.search(r'/notesSlides/notesSlide\d+.xml$',k)]
 books=[xl.load_workbook(io.BytesIO(f.read(k))).active for k in f.namelist() if k.endswith('.xlsx')]
 print("Slides,charts,workbooks,source rows,nonempty notes",len(slides),len(charts),len(books),sum(any(r[0]=='Source' and r[1] for r in w.values) for w in books),sum(len(''.join(xp(t,'.//a:t/text()')))>20 for t in notes))
 for tag in ['oMath','f','sSub','sSup','rad','nary']:
  print(tag,sum(len(xp(t,'.//m:'+tag)) for t in slides),end=' ')
 print('sum upper limit',xp(slides[5],'.//m:nary/m:sup//m:t/text()'))
 if 'roundtrip' not in str(path):
  for obj in [slides,charts]:
   print('font sizes',sorted(set(int(v)*0.01 for t in obj for v in xp(t,'.//a:rPr/@sz|.//a:defRPr/@sz|.//a:endParaRPr/@sz'))))
  print('math min',min(int(v)*0.01 for t in slides for v in xp(t,'.//m:r/a:rPr/@sz')))
  assert all('W3EQ' not in ''.join(xp(t,'.//a:t/text()')) for t in slides)
inspect(next(Path('delivery').glob('*.pptx')))
inspect('roundtrip.pptx')


