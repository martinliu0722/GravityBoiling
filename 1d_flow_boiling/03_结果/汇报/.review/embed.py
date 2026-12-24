import io,json,zipfile,os
from lxml import etree as e
import openpyxl as xl
from openpyxl.styles import Font, Alignment, PatternFill
from openpyxl.utils import get_column_letter as col
from pathlib import Path
z=zipfile.ZipFile('draft.pptx')
files={n:z.read(n) for n in z.namelist()}
sources=json.loads(Path('sources.json').read_text(encoding='utf8'))
C='{http://schemas.openxmlformats.org/drawingml/2006/chart}'
R='{http://schemas.openxmlformats.org/officeDocument/2006/relationships}'
P='{http://schemas.openxmlformats.org/package/2006/relationships}'
def save(t):return e.tostring(t,encoding='UTF-8',xml_declaration=True,standalone=True)
labels=['','工况','机制组合','测站','成膜指数','成膜指数','成膜指数','模型版本','工况','工况','测站','状态','距入口距离（mm）','工况','工况','估算情景']
units=['','K','K','K','mg/s','W/(m²·K)','℃','mm','K','K','℃','W','mg/s','K','K','K']
for i in range(1,16):
 key=f'ppt/slides/charts/chart{i}.xml'
 rel=f'ppt/slides/charts/_rels/chart{i}.xml.rels'
 tree=e.fromstring(files[key]); ext=tree.find(C+'externalData')
 if ext is not None:
  book=e.fromstring(files[rel])[0].get('Target').lstrip('/')
  b=xl.load_workbook(io.BytesIO(files[book]));ws=b.active
 else:
  b=xl.Workbook();ws=b.active;ws.title='Chart Data'
  book=f'ppt/slides/charts/embeddings/xy{i}.xlsx'
  for j,ser in enumerate(tree.iter(C+'ser')):
   tx=ser.find(C+'tx'); title=tx.findtext(C+'v');ws.cell(1,2*j+2,title);tx.clear()
   r=e.SubElement(tx,C+'strRef');e.SubElement(r,C+'f').text="'Chart Data'!$"+col(2*j+2)+"$1"
   cache=e.SubElement(r,C+'strCache');e.SubElement(cache,C+'ptCount',val='1')
   e.SubElement(e.SubElement(cache,C+'pt',idx='0'),C+'v').text=title
   for k,name in enumerate(['xVal','yVal']):
    node=ser.find(C+name);lit=node.find(C+'numLit');assert lit is not None
    a=2*j+k+1; cc=col(a); n=int(lit.find(C+'ptCount').get('val'))
    for point in lit.findall(C+'pt'):
     value=format(float(point.findtext(C+'v')),'.13g')
     point.find(C+'v').text=format(float(value),'.16g')
     ws.cell(2+int(point.get('idx')),a,float(value))
    ref=e.SubElement(node,C+'numRef');e.SubElement(ref,C+'f').text="'Chart Data'!$"+cc+"$2:$"+cc+"$"+str(n+1)
    lit.tag=C+'numCache';ref.append(lit)
  ext=e.SubElement(tree,C+'externalData',nsmap={'r':R[1:-1]});ext.set(R+'id','rBook');e.SubElement(ext,C+'autoUpdate',val='0')
  rels=e.Element(P+'Relationships',nsmap={None:P[1:-1]})
  e.SubElement(rels,P+'Relationship',Id='rBook',Type=R[1:-1]+'/package',Target='/'+book)
  files[rel]=save(rels);files[key]=save(tree)
 for j in range(1,ws.max_column+1):
  if j%2:ws.cell(1,j,labels[i])
  ws.column_dimensions[col(j)].width=24 if j%2 else 35
  for row in range(1,ws.max_row+1):
   c=ws.cell(row,j)
   c.font=Font(name='Microsoft YaHei',size=14,bold=row==1,color='FFFFFF' if row==1 else '102F45')
   if row==1:c.fill=PatternFill('solid',fgColor='135A70')
   if j%2==0 and row>1:c.number_format='0.00" '+units[i]+'"'
 ws.freeze_panes='A2';ws.row_dimensions[1].height=26
 k=ws.max_row+2;ws.cell(k,1,'Source');ws.cell(k,2,sources['ppt/charts/chart'+str(i)+'.xml'])
 for c in ws[k][:2]:c.font=Font(name='Microsoft YaHei',size=14,color='102F45')
 stream=io.BytesIO();b.save(stream);files[book]=stream.getvalue()
 if i in [4,5,6]:
  from zipfile import ZipFile
  xml=e.fromstring(ZipFile(io.BytesIO(files[book])).read("xl/worksheets/sheet1.xml"))
  for pt in tree.find('.//'+C+'val').iter(C+'pt'):
   val=xml.xpath('//*[local-name()="c" and @r="B%d"]/*[local-name()="v"]/text()'%(2+int(pt.get('idx'))))[0]
   pt.find(C+'v').text=val
  files[key]=save(tree)
with zipfile.ZipFile('candidate.pptx','w',zipfile.ZIP_DEFLATED) as dest:
 for k,v in files.items():dest.writestr(k,v)






