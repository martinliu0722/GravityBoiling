import hashlib,zipfile,os,re
from pathlib import Path
from lxml import etree as et
orig=Path('../口琴管冷板的重力影响与局部热点风险_工程汇报版.pptx')
assert hashlib.sha256(orig.read_bytes()).hexdigest()=='babf45a2d023569db2682d4bc83d5d580d8de962e3ccc07e5e4091bb4727c45e'
with zipfile.ZipFile(orig) as z: f={k:z.read(k) for k in z.namelist()}
src=f.copy()
def slide(i):return 'ppt/slides/slide%d.xml'%i
def note(i):return 'ppt/notesSlides/notesSlide%d.xml'%i
def rel(i):return 'ppt/slides/_rels/slide%d.xml.rels'%i
def update(k,old,new):
 a=old.encode()
 assert a in f[k],(k,old)
 f[k]=f[k].replace(a,new.encode())
f[slide(21)]=src[slide(14)]
f[rel(21)]=src[rel(14)].replace(b'notesSlide14.xml',b'notesSlide21.xml')
f[note(21)]=src[note(14)]
update(slide(21),'四组壁温方差都更接近实测，中段温差仍偏小','备查 5    四组壁温方差更接近实测，中段温差仍偏小')
update(slide(21),'四组 44 点的壁温均方根误差从 7.12 降至 3.94 K。温差更接近实测，热点位置也对吗？','四组 44 点的壁温均方根误差从 7.12 降至 3.94 K。两版对比采用相同的测点和边界。')
update(slide(13),'成膜假设会改变预测温差。接下来用相同测点检验两版模型能否复现实测的温度起伏。','同一位置的预测壁温相差近 10 ℃。沿整块冷板看，高温区会向哪里移动？')
update(note(20),'不同于备查 5 按测温排高度','不同于第 14 页按测温排高度')
update(note(15),'因此改进程度还要看上一页误差和方差。','因此改进程度还要看备查 5 的误差和方差。')
update(slide(15),'底图为液膜版预测，圆点填色为实测。上排三个圆点从左到右依次为 T14、T8、T1。','四组液膜版均取 β = 1。底图为预测，圆点为实测，上排依次为 T14、T8、T1。')
with zipfile.ZipFile('candidate.pptx') as z:
 f[slide(14)]=z.read(slide(1));f[note(14)]=z.read(note(1))
 f[rel(14)]=src[rel(21)].replace(b'notesSlide21.xml',b'notesSlide14.xml')
 for a,b in zip(et.fromstring(z.read(rel(1))),et.fromstring(src[rel(21)])):
  assert a.get('Type')==b.get('Type')
  if a.get('Type').endswith(('/image','/chart')):
   update(slide(14),a.get('Id'),b.get('Id'))
 c='ppt/slides/charts/'
 f[c+'chart8.xml']=z.read(c+'chart1.xml')
 f[c+'_rels/chart8.xml.rels']=z.read(c+'_rels/chart1.xml.rels').replace(b'xy1.xlsx',b'package7.xlsx')
 f[c+'embeddings/package7.xlsx']=z.read(c+'embeddings/xy1.xlsx')
for i in [6,7,8]:
 assert f['ppt/media/image%d.png'%i]==src['ppt/media/image%d.png'%i]
with zipfile.ZipFile('equations.pptx','w',zipfile.ZIP_DEFLATED) as z:
 for k,v in f.items():z.writestr(k,v)
print([k for k,v in src.items() if v!=f[k]])
