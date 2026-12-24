import sys,re,zipfile,json
from lxml import etree as e
from pathlib import Path
from copy import deepcopy
ns={'a':'http://schemas.openxmlformats.org/drawingml/2006/main','a14':'http://schemas.microsoft.com/office/drawing/2010/main','m':'http://schemas.openxmlformats.org/officeDocument/2006/math','p':'http://schemas.openxmlformats.org/presentationml/2006/main'}
for k,v in ns.items():e.register_namespace(k,v)
def q(k):a,b=k.split(':');return '{'+ns[a]+'}'+b
def xp(t,k):return t.xpath(k,namespaces=ns)
eq=json.loads(Path('eq.json').read_text(encoding='utf-8'))
with zipfile.ZipFile('eq.pptx') as f:
 expr=[v for k in sorted([n for n in f.namelist() if re.fullmatch('ppt/slides/slide[0-9]+.xml',n)],key=lambda s:int(re.findall('[0-9]+',s)[0])) for v in xp(e.fromstring(f.read(k)),'.//a14:m')]
assert len(expr)==len(eq),(len(expr),len(eq))
src=sys.argv[1]
with zipfile.ZipFile(src) as z:files={k:z.read(k) for k in z.namelist()}
for row,node in zip(eq,expr):
 k='ppt/slides/slide%d.xml'%row['slide']
 t=e.fromstring(files[k])
 sp=xp(t,'.//p:sp[p:nvSpPr/p:cNvPr[@name="'+row['id']+'"]]')[0]
 body=sp.find(q('p:txBody'));para=body.find(q('a:p'))
 for r in list(para):
  if r.tag!=q('a:pPr'):para.remove(r)
 pp=para.find(q('a:pPr'))
 if pp is None:pp=e.SubElement(para,q('a:pPr'))
 pp.set('algn','ctr');pp.set('marL','0');pp.set('indent','0')
 for r in list(pp):pp.remove(r)
 e.SubElement(pp,q('a:buNone'))
 def pr(tag):
  prop=e.Element(q('a:'+tag),sz=str(round(row['pt']*100)),lang='en-US',b='0',i='0')
  e.SubElement(e.SubElement(prop,q('a:solidFill')),q('a:srgbClr'),val=row['c'][1:])
  e.SubElement(prop,q('a:latin'),typeface='Cambria Math')
  return prop
 pp.append(pr('defRPr'))
 for r in xp(node,'.//m:r'):
  r.insert(r.index(r.find(q('m:t'))),pr('rPr'))
 para.append(node);para.append(pr('endParaRPr'))
 files[k]=e.tostring(t,encoding='UTF-8',xml_declaration=True,standalone=True)
with zipfile.ZipFile(sys.argv[2],'w',zipfile.ZIP_DEFLATED) as z:
 for k,v in files.items():z.writestr(k,v)
print(len(expr),'Office math blocks')

