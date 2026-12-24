import hashlib,zipfile,os,csv
from pathlib import Path
from lxml import etree as et
orig=Path('../口琴管冷板的重力影响与局部热点风险_工程汇报版.pptx')
assert hashlib.sha256(orig.read_bytes()).hexdigest()=='9c23a273356c0e492eef9a76289ae70258adee8d87d4804170f0db10d2ca6d21'
with zipfile.ZipFile(orig) as z: f={k:z.read(k) for k in z.namelist()}
src=f.copy()
def slide(i):return 'ppt/slides/slide%d.xml'%i
def note(i):return 'ppt/notesSlides/notesSlide%d.xml'%i
def rel(i):return 'ppt/slides/_rels/slide%d.xml.rels'%i
with zipfile.ZipFile('candidate.pptx') as z:
 f[slide(14)]=z.read(slide(1));f[note(14)]=z.read(note(1))
 for a,b in zip(et.fromstring(z.read(rel(1))),et.fromstring(src[rel(14)])):
  assert a.get('Type')==b.get('Type')
  if a.get('Type').endswith(('/image','/chart')):
   f[slide(14)]=f[slide(14)].replace(a.get('Id').encode(),b.get('Id').encode())
 c='ppt/slides/charts/'
 tree=et.fromstring(z.read(c+'chart1.xml'))
 C='{http://schemas.openxmlformats.org/drawingml/2006/chart}'
 A='{http://schemas.openxmlformats.org/drawingml/2006/main}'
 ser=list(tree.iter(C+'ser'))[-1]
 pts=[r for r in csv.DictReader(open('../../分相模型/six_cases/points.csv',encoding='utf-8-sig')) if r['case']=='9090_510' and r['test']=='W' and r['sensor'].endswith('-4') and r['valid11']=='1']
 assert [r['sensor'] for r in pts]==['T14-4','T8-4','T1-4']
 for k,what in [('xVal','x_mm'),('yVal','observed_C')]:
  assert [float(q.text) for q in ser.find(C+k).iter(C+'v')]==[float(r[what]) for r in pts]
 labels=et.Element(C+'dLbls');ser.insert(ser.index(ser.find(C+'xVal')),labels)
 def style(el):
  body=et.SubElement(el,C+'txPr');et.SubElement(body,A+'bodyPr');et.SubElement(body,A+'lstStyle')
  par=et.SubElement(body,A+'p');pr=et.SubElement(et.SubElement(par,A+'pPr'),A+'defRPr',sz='1500',b='1')
  et.SubElement(et.SubElement(pr,A+'solidFill'),A+'srgbClr',val="75267E")
  et.SubElement(pr,A+'latin',typeface="Microsoft YaHei")
  et.SubElement(pr,A+'ea',typeface="Microsoft YaHei")
 def flags(el):
  for v in ['showLegendKey','showVal','showCatName','showSerName','showPercent','showBubbleSize']:et.SubElement(el,C+v,val='1' if v=='showVal' else '0')
 for i,tag in enumerate(['T14','T8','T1']):
  el=et.SubElement(labels,C+'dLbl');et.SubElement(el,C+'idx',val=str(i))
  et.SubElement(el,C+'numFmt',formatCode='"'+tag+'  "0.00',sourceLinked='0')
  style(el);et.SubElement(el,C+'dLblPos',val='l' if i==0 else 't');flags(el)
 style(labels);flags(labels)
 f[c+'chart8.xml']=et.tostring(tree,encoding='UTF-8',xml_declaration=True,standalone=True)
 f[c+'embeddings/package7.xlsx']=z.read(c+'embeddings/xy1.xlsx')
with zipfile.ZipFile('equations.pptx','w',zipfile.ZIP_DEFLATED) as z:
 for k,v in f.items():z.writestr(k,v)
print([k for k,v in src.items() if v!=f[k]])
