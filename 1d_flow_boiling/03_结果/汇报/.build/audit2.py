import sys,zipfile,io,collections,re
from lxml import etree as e
from pathlib import Path
from openpyxl import load_workbook
fn=next(Path('delivery').glob('*.pptx'))
with zipfile.ZipFile(fn) as z:
 assert z.testzip() is None
 sheets=[t for t in z.namelist() if t.endswith('xlsx')]
 assert len(sheets)==12
 for n in sheets:
  a=load_workbook(io.BytesIO(z.read(n))).active
  assert a.cell(a.max_row,1).value=='Source'
 sizes=collections.Counter()
 for k in range(1,19):
  v=e.fromstring(z.read('ppt/notesSlides/notesSlide%d.xml'%k))
  t=''.join(v.itertext())
  assert 'Notes' in t and 'Sources' in t and len(t)>70,(k,t[:80])
  assert v.xpath('count(//*[local-name()="buChar"])')>=2
 for name in z.namelist():
  if not re.search(r'/(?:slides/slide|charts/chart|slideMasters/slideMaster|slideLayouts/slideLayout)\d+.xml$',name):continue
  if 'slideLayouts' in name or 'slideMasters' in name:
   a=e.fromstring(z.read(name));t=''.join(a.itertext())
   if not any(v in t for v in ('Title','Subtitle','1')):continue
  v=e.fromstring(z.read(name))
  for node in v.xpath('//*[@sz]'):
   if e.QName(node).localname in ('defRPr','rPr','endParaRPr'):sizes[int(node.get('sz'))/100]+=1
 print(sizes)
 print(fn,fn.stat().st_size,'bytes, 18 speaker notes, 12 embedded workbooks verified')


