import fs from 'node:fs/promises';
import path from 'node:path';
import {Presentation, PresentationFile} from 'file:///C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1221-1159-0_26.1221.1159.0_x64__3k8sg7r9htsxt/dependencies/node/node_modules/@oai/artifact-tool/dist/artifact_tool.mjs';
import png from 'file:///C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1221-1159-0_26.1221.1159.0_x64__3k8sg7r9htsxt/dependencies/node/node_modules/pngjs/lib/png.js';
import {defineLayoutSlot,fillLayoutSlot,addSlideNumber} from 'file:///C:/Users/martin/.codex/plugins/cache/openai-primary-runtime/presentations/26.1221.11919/skills/presentations/container_tools/native_layout_slots.mjs';
import {makeSpeakerNotesParagraphs,finalizePresentation,applyPresentationChartFont} from 'file:///C:/Users/martin/.codex/plugins/cache/openai-primary-runtime/presentations/26.1221.11919/skills/presentations/container_tools/artifact_tool_utils.mjs';
const p=Presentation.create({slideSize:{width:1280,height:720}}),d=JSON.parse(await fs.readFile('data.json')),chartSources={};let count=0;
const ink='#102F45',blue='#1966A0',teal='#007E83',red='#C7401A',sky='#D9EFF6',mut='#4E6677',lt='#D1E0E6',white='#FFFFFF',blk='#17232C',font='Microsoft YaHei',none={style:'solid',fill:'none',width:0},pos=(left,top,width,height)=>({left,top,width,height}),ln=(fill,width=2,style='solid')=>({fill,width,style});let s;
function txt(v,x,y,w,h,pt=18,c=ink,b=false,a='left',name='说明'){if(pt<14)throw Error('font');let t=s.shapes.add({geometry:'textbox',name,position:pos(x,y,w,h),fill:'none',line:none}); t.text=String(v);t.text.style={fontSize:pt+'pt',typeface:font,color:c,bold:b,alignment:a,verticalAlignment:'middle',wrap:'none',autoFit:'none',insets:{top:0,left:0,right:0,bottom:0}};return t}

const master=p.masters.add('课题组汇报'),layout=p.layouts.add('研究结果');layout.setParentLayoutId(master.id);
const style=(pt,c=ink,b=false,a='left')=>({fontSize:pt+'pt',typeface:font,bold:b,color:c,wrap:'none',autoFit:'none',insets:{left:0,right:0,top:0,bottom:0},alignment:a,verticalAlignment:'middle'});
const titleSlot=defineLayoutSlot(layout,{name:'Title',type:'title',index:0,position:pos(54,24,1182,62),style:style(28,ink,true)});
const subSlot=defineLayoutSlot(layout,{name:'Subtitle',type:'subtitle',index:1,position:pos(56,93,1172,52),style:style(18,mut)});
addSlideNumber(master,{position:pos(1176,647,54,41),style:style(15,mut,false,'right')})
function add(n,title,sub){s=p.slides.add(title?{layoutId:layout.id}:{});s.background.fill=white;if(n!==p.slides.items.length)throw Error('slide number');if(title){fillLayoutSlot(s,titleSlot,title);fillLayoutSlot(s,subSlot,sub)}}
function notes(cues,sources){s.speakerNotes.text=makeSpeakerNotesParagraphs({cues,sources})}
const mid=(v,x,y,w,h=40,pt=17,c=ink,b=false)=>txt(v,x,y,w,h,pt,c,b,'center'),head=(v,x,y,w)=>txt(v,x,y,w,41,19,ink,true,'left','Panel heading'),end=(v,c=teal)=>txt(v,56,633,1110,61,19,c,true);
const sh=(geometry,x,y,w,h,fill,line=none,name='示意')=>s.shapes.add({name,geometry,position:pos(x,y,w,h),fill,line});
const box=(x,y,w,h,f,lc=none,name)=>sh('rect',x,y,w,h,f,lc,name),dot=(x,y,r,f,lc=none)=>sh('ellipse',x-r,y-r,r*2,r*2,f,lc);
const seg=(x,y,X,Y,c=mut,t=2)=>{if(x===X||y===Y)return sh('line',Math.min(x,X),Math.min(y,Y),Math.abs(X-x),Math.abs(Y-y),'none',ln(c,t),'引线');return poly([[x,y],[X,Y]],'none',ln(c,t),false)};
function poly(pts,f,line=none,closed=true,name='示意剖面'){let x=Math.min(...pts.map(e=>e[0])),y=Math.min(...pts.map(e=>e[1])),w=Math.max(...pts.map(e=>e[0]))-x,h=Math.max(...pts.map(e=>e[1]))-y;return s.shapes.add({name,geometry:'custom',position:pos(x,y,w,h),fill:f,line,customPaths:[{width:w,height:h,commands:[...pts.map(([X,Y],i)=>({[i?'lineTo':'moveTo']:{x:X-x,y:Y-y}})),...(closed?[{close:{}}]:[])]}]})}
function arrow(x,y,X,Y,c=teal,t=4,a=12){let q=Math.atan2(Y-y,X-x),u=Math.cos(q),v=Math.sin(q),A=X-u*a,B=Y-v*a;seg(x,y,A,B,c,t);poly([[X,Y],[A-v*a*.55,B+u*a*.55],[A+v*a*.55,B-u*a*.55]],c)}
const g=(x,y,h=83)=>{arrow(x,y,x,y+h,red,4,14);txt('g',x+10,y+h/2-20,39,38,19,red,true)};
const alloy='#C0D0D9',liquid='#2F9AC2',gas='#E6F4F7',accent='#E46731';
function plate(x,y,w,h,N=48,rev=false){let b=Math.floor(w*.083);box(x,y,w,h,'#E8F1F4',ln(mut,2),'铝板');for(let i=0;i<N;i++) box(x+b,y+4+i*(h-8)/N,w-2*b,(h-8)/N*.69,'#9DD6E3',none,'微通道 '+(rev?i+1:N-i));for(let X of [x,x+w-b]){box(X,y,b,h,'#C8E8ED',ln('#3C8191',2),'集管');dot(X+b/2,y+h*(rev?.534:.466),b*.30,white,ln(teal,2));dot(X+b/2,y+h*(rev?.534:.466),b*.14,teal)}}
const scale=[[10,[30,77,134]],[18,[29,136,169]],[24,[93,194,193]],[30,[241,231,167]],[40,[249,162,82]],[50,[222,76,38]],[65,[143,21,47]]];
function rgb(v){let i=1;while(i<scale.length-1&&scale[i][0]<v)i++;let [lo,l]=scale[i-1],[hi,h]=scale[i],k=Math.max(0,Math.min(1,(v-lo)/(hi-lo)));return l.map((a,j)=>Math.round(a+(h[j]-a)*k))}
function raster(fn,w,h,x,y,W,H,alt){let pic=new png.PNG({width:w,height:h});for(let i=0;i<w;i++)for(let j=0;j<h;j++){let c=fn(i/(w-1),j/(h-1));pic.data.set([...c,255],4*(j*w+i))}s.images.add({blob:png.PNG.sync.write(pic),contentType:'image/png',alt,position:pos(x,y,W,H),fit:'contain'})}
function field(arr,x,y,w,h,alt){let m=0;let lookup=Array.from({length:w*2},(_,i)=>{let a=i/(w*2-1)*671.28;while(m<78&&d.x[m+1]<a)m++;return [m,Math.min(1,Math.max(0,(a-d.x[m])/(d.x[m+1]-d.x[m]))) ]});raster((u,v)=>{let [m,t]=lookup[Math.round(u*(w*2-1))],z=Math.min(47,Math.max(0,(1-v)*48-.5)),j=Math.min(46,Math.floor(z)),b=z-j;let f=r=>arr[r][m]*(1-t)+arr[r][m+1]*t;return rgb(f(j)*(1-b)+f(j+1)*b)},w*2,h*2,x,y,w,h,alt)}
function key(x,y,w){raster(u=>rgb(10+55*u),2*w,28,x,y,w,14,'温度色标，10 至 65 ℃');for(let a of [10,20,30,40,50,65])mid(a,x+w*(a-10)/55-22,y+17,44,32,15,mut);txt('℃',x+w+30,y-10,54,36,16,mut)}
const ts={typeface:font,fontSize:20,fill:ink},ax={textStyle:ts,line:ln('#A2B9C4',1.4),tickLabelPosition:'low',majorGridlines:null,numberFormatCode:'0.##'};
const colors=[teal,blue,red,'#714F96','#D27D10','#40646F'];
function chart(type,x,y,w,h,series,source,o={}){let c=s.charts.add(type,{position:pos(x,y,w,h),series,chartFill:'none',chartLine:none,plotAreaLine:none,hasLegend:o.legend??false,legend:{position:'bottom',overlay:false,textStyle:ts},barOptions:type==='bar'?{direction:o.direction||'column',grouping:'clustered',gapWidth:o.gap||65}:undefined,scatterOptions:type==='scatter'?{style:'lineWithMarkers'}:undefined,categories:o.cat,xAxis:{...ax,...o.x},yAxis:{...ax,majorGridlines:ln('#D3E1E6',1.1),...o.y},dataLabels:o.labels?{showValue:true,showLegendKey:false,showCategoryName:false,showSeriesName:false,showPercent:false,showBubbleSize:false,position:'outEnd',numberFormatSourceLinked:false,numberFormatCode:o.labels,textStyle:{...ts,bold:true}}:undefined});applyPresentationChartFont(c,{fontFamily:font});chartSources['ppt/charts/chart'+(++count)+'.xml']=source;return c}
function ser(name,xValues,values,c,marker='none',weight=4,dash='solid'){return {name,xValues,values,fill:c,line:weight?ln(c,weight,dash):none,marker:{symbol:marker,size:9,fill:c,line:ln(c,1)},smooth:false}}
const range=(min,max,majorUnit)=>({min,max,majorUnit,numberFormatCode:'0'}),idx=Array.from({length:48},(_,i)=>i+1)
const bar=(name,values,c=teal,points=[])=>({name,values,fill:c,line:none,points:points.map(([idx,fill])=>({idx,fill}))});
function lineKey(x,y,w,t,c,marker=false){if(marker)dot(x+17,y+17,7,c);else seg(x,y+17,x+34,y+17,c,5);txt(t,x+46,y,w-46,34,16,c,true)}
const ref='《口琴管重力影响研究逻辑链》',root='03_结果/分相模型/',six='03_结果/分相模型/six_cases/',mec='03_结果/分相模型/results/mechanisms/',cou='03_结果/分相模型/G4_coupled075/',rep='代表工况采用单板流量 28.55 kg/h、入口绝压 480 kPa、入口干度 0.139 和单侧加热 1056.8 W。',warn='代表工况与 9090_510 的边界不同，实测点只作为模型演进的参照。';
const policy={basis:'design',families:[font]};



const eqList=[],W3='02_方法/分相模型/phase_split_model.py',method='02_方法/分相模型/模型说明/分相模型.md',liq='02_方法/分相模型/liquid_film.py',km='02_方法/基准模型/physics.py',probeSrc='03_结果/分相模型/G4_coupled075/previous.npz、coupled.npz、strong.npz，第 41 孔，X = 348.396 mm，数组索引 [40,41]。'
function eq(tex,x,y,w,h,pt=23,c=ink){let id='W3EQ'+String(eqList.length+1).padStart(3,'0');eqList.push({id,tex,pt,c,slide:p.slides.items.length});txt(id,x,y,w,h,pt,c,false,'center',id)}
function def(t,x,y,w=565,c=mut,pt=16){txt(t,x,y,w,37,pt,c)}
function caption(t,x,y,w=558){mid(t,x,y,w,44,16,mut)}
function cap(t,x,y,w=545){txt(t,x,y,w,42,19,ink,true,'left','Panel heading')}
function label(s,x,y,w,c=ink,pt=17){mid(s,x,y,w,39,pt,c,true)}
const refCase='代表工况采用单板流量 28.55 kg/h、入口绝压 480 kPa、入口干度 0.139、热负荷 1056.8 W。'

const pairs=JSON.parse(await fs.readFile('paired.json')),pairSrc='汇报/.review/pairs.csv、residuals.csv，paired.py 按 01_背景/分相模型/six_cases/boundaries.csv 的 W 口径复算两版。',stations=['T14','T8','T1'],normal=[0,1,3,4],cases=normal.map(i=>pairs[i].case),navy='#184665',gold='#B76C13',gray='#E1EAEE',dusk='#69889A'
function mark(t,x,y,w=76,c=ink,pt=19){eq(t,x-w/2,y-23,w,46,pt,c)}
function dim(x,y,u,v,c=mut){arrow(x,y,u,v,c,2,10);arrow(u,v,x,y,c,2,10)}
function heat(x,y,w,n=4,dist=48){for(let i=1;i<=n;i++)arrow(x+i*w/(n+1),y-dist,x+i*w/(n+1),y,red,4,12)}
function lineChart(x,y,w,h,sets,src,cats,lim,legend=true){
chart('line',x,y,w,h,sets.map(([n,v,c,m,k])=>ser(n,undefined,v,c,m||'circle',k??4)),src,{cat:cats,legend,y:lim})}
function panel(x,y,w,h){box(x,y,w,h,gas,ln(mut,2),'流体域')}
function frac(x,y,w,f,rev=false){box(x,y,w,50,'#DEEBF0');box(x,y,w*f,50,teal);if(f>.19)mid((100*f).toFixed(1)+'%',x,y+2,w*f,46,16,white,true);if(f<=.19)mid((100*f).toFixed(1)+'%',x+w*f+3,y+2,106,46,16,teal,true)}
function plate3(x,y,w,h){
const t=32,v=21,m=48
poly([[x,y],[x+t,y-v],[x+w+t,y-v],[x+w,y]],'#A9C3CF',ln(mut,1.5))
poly([[x+w,y],[x+w+t,y-v],[x+w+t,y+h-v],[x+w,y+h]],'#7091A5',ln(mut,1.5))
box(x,y,w,h,'#BFD3DD',ln(mut,2),'正面剖开')
for(let i=0;i<48;i++){let a=y+5+i*(h-10)/48;box(x+m,a,w-2*m,(h-10)/48*.67,i>23?'#4B9DC2':'#87C6DD',none,'孔 '+(48-i))}
for(let a of [x,x+w-m]){box(a,y,m,h,'#CFEBF1',ln(mut,2),'竖直集管');dot(a+m/2,y+.466*h,18,white,ln(teal,3));dot(a+m/2,y+.466*h,10,teal)}
for(let j=0;j<3;j++)arrow(x+105,y+h*(.19+.31*j),x+w-94,y+h*(.19+.31*j),ink,5,20)
label('48',x+49,y+3,50);label('01',x+49,y+h-43,50)
}
add(1)

txt('R134a 直冷冷板     /     课题组技术汇报',58,38,1180,51,19,teal,true)
txt('重力作用下口琴管的两相流分配与局部传热',55,100,1180,82,35,ink,true,'left','Title')
txt('为什么出口上排更热，怎样改善上部供液？',58,190,1170,57,21,mut)
plate3(209,312,798,250)
arrow(74,429,201,429,teal,5,16);arrow(1046,429,1189,429,teal,5,16)
label('入口',65,365,115,teal,18);label('出口',1065,365,121,teal,18)
arrow(1122,480,1122,573,red,5,16);txt('重力',1144,498,95,48,17,red,true)
seg(730,265,885,265,red,3);seg(885,265,922,348,red,3);dot(922,348,6,red)
label('上排测温区',543,243,184,red,17)
for(let i=0;i<4;i++)arrow(306+i*156,623,380+i*156,567,red,4,13)
label('单侧加热',809,588,176,red,18)
txt('组件 2 结构示意',56,637,460,44,16,mut)
notes(['先看冷板正面剖视。制冷剂沿 48 条水平孔向右流动，重力沿孔列向下，热量从面向观众的盖板进入。红点用来指示上部区域。','汇报先看实验，再解释压力、相态、液膜与铝板如何联算，最后以 440、510 两个设定档的四组实验检查预测能力，并提出入口结构试验。'],[ref+'，第 1 节',method+'，第 1 节',W3+'，几何常量'])
add(2,'出口附近，上排外壁比下排高 24.31 K','实验测量   /   9090_510 对应 9C、9 分钟和 510 kPa 压力设定档。圆点为外壁温度（℃）。')
let st=['T27','T21','T14','T8','T1'];let loc=[185,505,628,751,1039];
for(let i=0;i<5;i++)mid(st[i],loc[i]-66,164,132,43,19,i===4?red:ink,true);
for(let j=0;j<3;j++){let y=263+j*113;txt(['上排','中排','下排'][j],54,y-20,90,44,18,ink,true);seg(148,y,1100,y,'#DDE8EC',3);for(let i=0;i<5;i++){let v=d.obs[j][i],x=loc[i];dot(x,y,49,v===null?'#EDF2F4':v>40?'#C13A1F':v>=33?'#F5AB65':v>24?'#FEE5B0':v<20?'#A5D7E8':'#CEEBEF');mid(v==null?'缺测':v.toFixed(2),x-52,y-23,104,46,v==null?15:18,v==null?mut:v>40?white:ink,true)}}
seg(1112,263,1130,263,red,3);seg(1130,263,1130,347,red,3);seg(1130,410,1130,489,red,3);seg(1112,489,1130,489,red,3);mid('24.31 K',1072,351,172,52,22,red,true);arrow(160,558,1092,558,teal,3,15);[50,265,347,429,621].forEach((v,i)=>{seg(loc[i],552,loc[i],565,teal,3);mid(v,loc[i]-52,568,104,40,16,mut)});def('距入口',51,567,102);def('mm',1100,567,87)
end('只测出口中排会少读 13.28 K。为什么同一块板的上排更热？')
notes(['每一列对应一个测站。先看出口附近的 T1，三个实测值分别为 43.38、30.10 和 19.07 ℃。各圆点表示单独读数，颜色辅助辨认高低。','T27 三排零值和 T21 上排均按缺测处理。测点列号按流向递减。图中按估计的站间距布置，测站坐标来自旧图尺寸链，仍需实测复核，T21 上排缺测使我们无法确定温升起点。'],['01_背景/分相模型/six_cases/observations.csv，9090_510 三排数据',six+'README.md，测点与误差'])
add(3,'重力可能通过三条路径改变外壁温度','物理假设   /   流动沿 X，孔列沿 Z，重力沿 −Z。热量从 +Y 侧盖板进入，与重力垂直。')
for(let [j,v] of ['集管静压','集管分相','孔内分层'].entries())label(v,43+401*j,157,385,ink,21)
box(151,238,79,239,gas,ln(ink,2));g(105,275,141)
for(let j=0;j<4;j++){let y=259+62*j;box(230,y,137,18,alloy);box(158,y,13+j*16,18,blue);arrow(235,y+9,349,y+9,navy,3,10)}
label('p 小',239,209,116,mut,16);label('p 大',239,461,116,mut,16)
box(501,238,86,240,gas,ln(ink,2));box(503,379,82,97,liquid)
for(let j=0;j<6;j++){let y=250+40*j;box(587,y,135,24,gas);box(587,y+22-(j*3+2),135,j*3+2,liquid);arrow(602,y+10,709,y+10,ink,2.5,10)}
for(let j=0;j<7;j++)dot(521+(j*23)%50,256+j*30,5+(j%3)*2,j<4?liquid:gas)
label('偏汽',727,239,81,blue,16);label('偏液',727,438,81,blue,16)
let X=896,Y=293;box(X-12,Y-12,259,170,alloy);box(X,Y,235,146,gas);box(X,Y+98,235,48,liquid);box(X-13,Y-12,13,170,accent)
g(1179,288,114);for(let j=0;j<3;j++)arrow(828,307+j*56,879,307+j*56,red,3,11)
label('汽相',934,318,147);label('液相',934,395,147,white);label('单孔横截面',892,219,252,mut,16)
for(let [j,item] of [['压差影响各孔总流量','各孔分到多少制冷剂？'],['取相偏置影响入口干度','其中多少是液体？'],['润湿周长影响换热','有多少液体能润湿受热面？']].entries()){let x=43+j*401;label(item[0],x,509,385,teal,17);caption(item[1],x,558,385)}
end('先算各孔分到多少液体，再算有多少液体能润湿受热面。')
notes(['三幅图共用深蓝液相、浅色汽相的约定。左图蓝条仅表示静压大小，静压差取决于高度和混合密度。','中图是假定的上部偏汽、下部偏液趋势，并未求解集管中的清晰界面。右图按流向观察，橙色是受热侧。液膜输运在这些影响之外还取决于局部汽化和补给。'],[method+'，第 6、7、9 节',W3+'，split_shape、header、evaluate'])
add(4,'流量、汽液分配和壁温需要反复联算','计算框架   /   组件 2 按准稳态计算。48 条并联孔各分 80 段，铝板沿流向和跨孔方向导热。')
const nd=(x,y,n,tex,desc)=>{label(n,x,y,302,ink,19);eq(tex,x-3,y+47,308,54,22,teal);caption(desc,x-22,y+110,346)}
nd(86,167,'集管与支路平衡','\\dot m_j,\\,p_{j,i}','各孔流量、各段压力')
nd(485,167,'入口汽液分配','x_{f,j},\\,h_{j,0}','分配干度与入口焓')
nd(885,167,'沿程能量与相态','h_i,\\,x_i,\\,\\alpha_i','比焓、干度与汽相体积分数')
nd(885,413,'液膜收支','\\dot m_l,\\,\\dot m_f','总液量与贴壁膜流量')
nd(485,413,'受热面换热','\\eta_w,\\,H_{\\mathrm{eff}}','润湿权重与有效换热系数')
nd(86,413,'铝板导热','T_{w,i},\\,Q_i','外壁温度与流体吸热功率')
for(let x of [390,790]){arrow(x,240,x+89,240,teal,4,14);arrow(x+89,480,x,480,teal,4,14)}
arrow(1035,321,1035,409,teal,4,14)
seg(229,405,229,364,red,3);seg(229,364,926,364,red,3);arrow(926,364,926,323,red,3,11)
mid('更新各段吸热量，重算焓与压降',326,320,545,38,16,red,true)
seg(1015,165,1015,149,navy,3);seg(1015,149,230,149,navy,3);arrow(230,149,230,167,navy,3,9)
end('两个回路共用每段的压力和比焓。它们决定制冷剂的温度、密度和输运物性。')
notes(['板入口给定总流量、绝压、干度和外部热功率。先猜各孔流量、截面压力和单元吸热量。按顺时针方向读图，j 表示孔，i 表示轴向单元。','上方回路用当地相态更新摩擦和加速压降，按公共压力差重分流量。红色回路把板侧计算的吸热量反馈到流体焓平衡。程序实际同时更新三类未知量。','每段流量、位置和温度均来自网络计算，壁温用二维插值取样。输入来自瞬态实验的统计量，未包含固体瞬态蓄热。'],[W3+'，evaluate、solve、solve_plate','02_方法/分相模型/score_six.py，sample'])

add(5,'用每段的压力和比焓，更新流动与换热所需的物性','R134a 物性   /   用 CoolProp 建立物性表。两相区由绝压 p 查饱和值，再由比焓 h 确定干度。')
cap('代表入口的查表示例',54,159,570)
cap('每次迭代更新的物理量',655,159,567)
label('绝压 480 kPa',71,232,204,blue,18);arrow(284,251,342,251,teal,4,12);label('饱和温度 14.46 ℃',352,232,248,ink,18)
eq("T_f=T_{\\mathrm{sat}}(p)",79,285,489,63,21)
label('饱和液',64,365,147,blue,16);label('饱和汽',433,365,157,red,16)
seg(125,431,507,431,lt,10);seg(125,431,178,431,teal,10)
for(let [x,c] of [[125,blue],[178,teal],[507,red]])dot(x,431,8,c)
mid('219.73',62,449,122,38,16,blue,true);mid('406.78',446,449,129,38,16,red,true)
seg(178,417,210,387,teal,2);txt('h = 245.73',216,363,197,41,17,teal,true)
caption('比焓（kJ/kg）',207,448,214)
eq("x=\\frac{h-h_l(p)}{h_v(p)-h_l(p)}=0.139",49,500,557,104,21)
for(let [i,l,r,q] of [[0,'饱和温度、汽化潜热','壁面温差与汽化量','T_{\\mathrm{sat}},\\,h_{lv}'],[1,'两相密度、表面张力','集管静压与分相','\\rho_l,\\,\\rho_v,\\,\\sigma'],[2,'黏度、导热系数、普朗特数','摩擦压降与换热','\\mu,\\,k,\\,Pr']]){
let y=232+i*126
mid(l,610,y,337,39,16,mut);eq(q,613,y+41,329,52,20,blue);arrow(953,y+45,1005,y+45,teal,3.5,12);mid(r,1010,y+21,228,46,16.5,ink,true)}
end('吸热改变比焓，压降改变饱和物性。每次更新流量和热量后，各段都要重新查表。')
notes(['先给出单板入口的一个数值例子。R134a 在 480 kPa 绝压下，饱和液焓 219.735、饱和汽焓 406.781 kJ/kg。汽化潜热约 187.05 kJ/kg，入口干度取 0.139，得到比焓 245.734 kJ/kg。','流体温度 Tf 在两相区取饱和温度。l、v 分别指饱和液和饱和汽。密度和表面张力进入分相关系，黏度还决定雷诺数。单相区按 p、h 查实际物性，保留过热或过冷焓。','本页物性为代表点示例。关联式和分配假设会影响结果，物性表本身不决定各孔的流量。'],[km+'，sat_table、props、vap_table、state',W3+'，local、split_shape、evaluate'])
add(6,'各孔流量不同，完整路径的压降相等','守恒关系   /   分配集管、通道和汇流集管串成一条路径。上下支路共用入口和出口压力。')
cap('两条代表路径',55,161);cap('总流量与压降约束',647,161,548)
for(let X of [153,519]){seg(X,284,X,476,alloy,15);dot(X,382,10,ink)}
for(let [j,y] of [284,348,416,476].entries()){let c=j===0?red:j===3?teal:'#BCD0D8';seg(153,y,519,y,c,6);arrow(372,y,450,y,c,5,14);if(j===0||j===3){seg(153,y,153,j?395:369,c,6);seg(519,y,519,j?395:369,c,6);dot(153,y,7,c);dot(519,y,7,c)}}
arrow(56,382,141,382,ink,4,12);arrow(532,382,604,382,ink,4,12);g(74,230,79)
mark("p_D",92,346,75);mark("p_C",567,346,75)
mark("p_{j,0}",166,243,92,red);mark("p_{j,N}",508,243,108,red);mark("\\dot m_j",330,242,90,red)
mark("\\Delta p_{D,j}",88,437,110,teal,17);mark("\\Delta p_{\\mathrm{ch},j}",330,512,145,teal,18);mark("\\Delta p_{C,j}",574,437,109,teal,17)
caption('D 为分配集管，ch 为通道，C 为汇流集管',48,555,559)
eq("\\sum_{j=1}^{48}\\dot m_j=\\dot M",644,202,571,117,23)
def('j 为孔号，单孔质量流量之和等于单板总流量',645,321,598)
eq("\\Delta p_{D,j}+\\Delta p_{\\mathrm{ch},j}+\\Delta p_{C,j}=p_D-p_C",621,364,626,78,21)
def('下标 0 和 N 为支路两端。压差按流动方向取值。',642,438,603)
eq("\\Delta p_{\\mathrm{ch},j}=\\Delta p_{\\mathrm{fr}}+\\Delta p_{\\mathrm{acc}}+\\Delta p_{\\mathrm{loc}}",621,480,626,74,21)
def('右侧依次为摩擦、加速和孔口局部损失。',643,558,588)
end('静压计入竖直集管。流体汽化后密度改变，通道压降也会改变，需重新分配流量。')
notes(['pD 和 pC 是公共节点压力，Pa。图中红线标记上部路径的孔口节点，绿色标记另一条路径的三段压差。图中支路两端取在孔口损失之外。','求解器用两相摩擦压力梯度、动量通量变化及孔口局部损失计算通道压降。公共接管压损另计。集管含静压、摩擦、动量变化及局部项，各段必须带方向。','质量流量用 kg/s。对每孔算出汇流公共节点压力，用各孔压力偏差修正流量并保持总量。'],[W3+'，evaluate、header',km+'，km 中 grad',method+'，第 4、7 节'])
add(7,'同一截面，汽相质量流量占 70.2%，体积占 95.3%','状态计算   /   代表工况第 41 孔，距入口 348.4 mm，分相系数 0.75，成膜指数 β = 1。')
cap('单元吸热与剩余液量',55,154);cap('两相区的干度与汽相体积分数',651,154,580)
panel(157,272,330,116);box(157,259,330,13,alloy);box(157,333,330,55,blue);heat(218,258,187,2,43)
mark("Q_i",315,229,82,red);arrow(59,328,152,328,teal,4,13);arrow(491,328,589,328,teal,4,13)
mark("h_i",102,294);mark("h_{i+1}",544,294,108)
arrow(207,307,421,307,blue,4,12);arrow(207,360,331,360,white,4,12)
mark("u_v",380,284,65,blue,16);mark("u_l",381,359,65,white,16)
eq("h_{i+1}=h_i+\\frac{Q_i}{\\dot m_j}",70,397,502,89,22)
def('Qᵢ 是本段吸热功率，h 是比焓，ṁⱼ 是单孔流量。',55,484,578,mut,15.5)
eq("\\dot m_l=\\dot m_j[1-\\mathrm{clip}(x,0,1)]",51,531,554,74,20)
eq("x=\\frac{\\dot m_v}{\\dot m_j}=\\frac{101.1}{144.0}\\approx 0.702",648,206,576,91,22)
def('本孔汽相与总流量均用 mg/s。下标 l、v 指液、汽。',648,301,582)
eq("\\alpha=\\frac{x\\rho_l}{x\\rho_l+(1-x)S\\rho_v}",643,349,586,90,22)
eq("S=\\frac{u_v}{u_l}=\\sqrt{1+x(\\rho_l/\\rho_v-1)}",640,447,596,88,20)
def('ρ 为密度，u 为相速度，S 为汽液滑移比。',648,550,584)
end('用干度 x 算剩余液量时，将 x 限在 0 至 1。汽相体积分数 α 用于计算密度和分层。')
notes(['相区和速度不按比例绘制。控制体以本孔质量流量和吸热功率更新焓。h 用 J/kg，Q 用 W。单元中心由两端平均焓、平均压力求相态。当地压力变化也会导致闪蒸。','Chisholm 滑移关系给出汽速与液速之比。质量流量分数与体积分数的分母不同。第 41 孔 x=0.70203，α=0.95346，二者都是预测值。','单相区保留真实焓，按当地压力求过冷或过热物性。用干度计算相流量时限制在 0 到 1，混合密度见备查 1。'],[km+'，state',W3+'，ratio、local、evaluate',probeSrc])
add(8,'集管上部偏汽的程度如何估计？','工程假设   /   用浮升速度与入口体积通量的相对大小，估算各孔入口汽相体积分数。')
cap('竖直集管与取相位置',54,155,523);cap('从速度尺度到高度偏置',578,155,607)
box(169,230,164,301,gas,ln(mut,2));box(171,419,160,110,'#A4D8E9')
for(let j=0;j<5;j++){let y=250+61*j;box(333,y,143,26,gas);box(333,y+24-4*j,143,2+4*j,liquid);arrow(353,y+10,463,y+10,ink,3,11)}
arrow(62,370,209,370,teal,5,13);mark("J",104,338,63,teal);g(74,422,78)
for(let j=0;j<6;j++)dot(216+(j%2)*50,475-j*38,11-j*.9,white,ln(blue,2))
arrow(294,384,294,257,blue,4,14);mark("v_d",216,264,68,blue)
dim(141,230,141,529);mark("H",107,254,59);dim(497,385,497,530);mark("z_j",531,457,56)
label('偏汽',368,208,122,blue,16);label('偏液',368,533,122,blue,16);mark("\\alpha_j^*",416,356,90,ink,16)
caption('H 为集管高度，孔中心高度从底部量起。',48,566,501)
eq("v_d=1.41\\left[\\frac{\\sigma g(\\rho_l-\\rho_v)}{\\rho_l^2}\\right]^{1/4}",577,200,649,106,21)
def('用表面张力 σ、重力加速度 g 和两相密度估算浮升速度。',584,310,641,mut,15.5)
eq("\\gamma=C_{\\mathrm{seg}}\\frac{v_d}{J+v_d}",580,352,645,80,22)

def('J 为入口体积通量，C 为分相系数，γ 为偏置强度。',598,438,627)
eq("\\alpha_j^*=\\alpha_0\\left[1+\\gamma\\left(\\frac{2z_j}{H}-1\\right)\\right]",574,477,658,86,21)
def('α₀ 为入口汽相体积分数，星号表示限幅前估计。',598,568,627)
end('按高度估算后，反求各孔干度并校正汽相总量。线性分布仍需逐孔测量检验。')
notes(['漂移速度是借用的浮升速度尺度，单位 m/s。速度比到 γ，再到高度分布，是本项目的工程假设。侧向流出图示预期方向，不代表测得液位。','先把各孔汽相体积分数限在 0.02 到 0.98，再反解滑移关系并校正质量流量。入口体积通量和校正式见备查 1。','Cseg 固定时，J 越大，γ 越小。本次四组 W 计算的 γ 为 0.193 至 0.322。当前关系只针对图示姿态。'],[W3+'，split_shape、split',method+'，第 6 节',six+'checks.csv，W'])

add(9,'在代表工况下，集管分相对出口温差影响最大','数值对照   /   原换热模型，28.55 kg/h、480 kPa、入口干度 0.139、1056.8 W。分相开启时系数取 1。')
head('各组启用的机制',56,162,470);head('出口上下温差（K）',606,162,570);
for(let [j,v] of ['组别','静压','分相','分层'].entries())mid(v,47+124*j,221,114,47,17,mut,true);
for(let [i,v] of ['000','100','110','101','111'].entries()){let y=286+61*i;mid('G'+i,47,y,114,47,18,(i===2||i===4)?red:ink,true);for(let j=0;j<3;j++)mid(v[j]==='1'?'开启':'关闭',171+124*j,y,114,47,16,v[j]==='1'?teal:'#708695',v[j]==='1')}
chart('bar',576,278,655,337,[bar('出口上下温差（K）',[...d.gaps].reverse(),blue,[[2,red],[0,red]])],mec+'groups.csv，旧 T27 对应新 T1',{cat:['G4','G3','G2','G1','G0'],y:range(-10,50,10),direction:'bar',labels:'0.00'});
end('G3 到 G4，上半板分得的液量从 49.56% 降至 38.63%，预测温差增加 35.19 K。')
notes([rep,'G0 关闭三项。G1 仅开启静压，G2 在此基础上开启集管分相，G3 则加入孔内分层，G4 三者均开启。G3 与 G4 的差值隔离出本组假设下的分相效应。','G1 减 G0 为 0.45 K，G3 减 G1 为 0.13 K。G4 上部 24 孔占总流量 44.01%、占全板汽量 77.30%。35.19 K 是数值对照的差值。实际重力贡献仍需配对试验。'],[mec+'groups.csv 和 contrasts.csv，原分相系数为 1，旧 T27 对应现 T1'])

add(10,'局部壁温由通道换热和铝板导热共同决定','能量守恒   /   盖板将热量传给制冷剂，也将热量传向邻孔。每一段的吸热量都参与求解。')
cap('单孔横截面与相邻铝肋',54,155,575);cap('外壁到流体的串联热阻',657,155,590)
box(175,232,342,346,alloy,ln(mut,1.5));for(let [y,h] of [[232,41],[299,211],[536,42]])box(202,y,292,h,gas)
box(202,299,10,211,liquid);box(202,480,292,30,liquid)
box(175,299,5,211,accent);for(let j=0;j<3;j++)arrow(76,338+j*65,169,338+j*65,red,4,12)
mark("Q_i^{\\mathrm{ext}}",111,278,113,red);mark("T_{w,i}",108,375,95,red);dot(177,377,5,red)
arrow(199,404,323,404,red,4,12);mark("Q_i",261,374,77,red)
mark("T_{f,i}",386,402,102,ink,21)
arrow(189,337,189,247,ink,3,10);arrow(189,472,189,562,ink,3,10)
seg(176,224,176,209,mut,2);seg(202,224,202,209,mut,2);dim(175,218,203,218);mark("t_c",241,217,63,mut,17)
dim(212,461,492,461);mark("w",338,438,56);dim(538,300,538,509);mark("a",571,405,53)
label('铝肋',392,266,101,ink,15);g(578,484,88)
caption('橙色为受热外壁，蓝色为液体，深色箭头为板内导热。',36,578,606)
eq("R_i=\\frac{1}{H_{\\mathrm{eff},i}A_{\\mathrm{eff},i}}+\\frac{t_c}{k_s A_{p,i}}",630,199,599,100,22)
def('H 为有效换热系数，k 为铝导热系数，t 为盖板厚度。',634,303,613,mut,15.5)
def('下标 p 指盖板投影，eff 指计入肋效率的有效面积。',634,342,614,mut,15.5)
eq("A_{\\mathrm{eff},i}=(a+n_j\\eta_r w)\\Delta s_i",631,383,599,69,21)
def('a 为孔高，w 为孔宽，n 为肋数，ηᵣ 为肋效率。',634,456,614,mut,15.5)
eq("Q_i=(T_{w,i}-T_{f,i})/R_i",634,496,601,62,22)
def('取外壁与流体温差，计算长度 Δs 内的吸热功率。',635,562,611,mut,15.5)
end('要算出热阻，还需确定受热面是否润湿。仅知道孔内总液量还不够。')
notes(['示意图沿 X 方向看，重力向下，左侧为受热盖板。孔宽 1.60 mm、孔高 0.95 mm、盖板厚度 0.20 mm。液相形状只用于标识受热侧。','外壁温度 Tw、流体温度 Tf。外部输入 Qext 与流体吸热 Q 均用 W，R 为 K/W。有效面积包括盖板内表面和折算的侧肋表面，边孔一侧肋，内部孔两侧肋。','热阻和板内节点导热同步求解，详见备查 3。下一步要说明受热面能否保持润湿，这决定了热阻中的有效换热系数。'],[W3+'，grid、solve_plate',method+'，第 11 节'])
add(11,'同样有液体，受热面能分到多少？','入口成膜假设   /   先算每孔的液相流量，再用成膜比例 f 把液体分给受热侧液膜和其余区域。')
cap('代表工况下的两个孔，β = 1',52,154,553)
for(let [j,n,percent,m,f] of [[0,41,'35.3','106.40','37.57'],[1,8,'75.3','172.20','129.72']]){
let x=110+268*j,y=279
label(n+' 号孔  '+(j?'偏液':'偏汽'),x-34,207,240,ink,17)
box(x-10,y-11,188,147,alloy);box(x,y,166,125,gas);box(x-13,y-11,10,147,accent)
for(let a=0;a<3;a++)arrow(x-53,y+12+a*49,x-15,y+12+a*49,red,3,10)
let b=j?32:10
box(x,y,b,125,teal);box(x+b,y+125-(j?15:24),166-b,j?15:24,liquid)
for(let k=0;k<4;k++)dot(x+57+k*25,y+64+(k%2)*19,4,liquid)
label('f = '+percent+'%',x-42,429,250,teal,19)
label('总液量 '+m+' mg/s',x-43,479,256,mut,16)
label('膜量 '+f+' mg/s',x-40,524,251,ink,17)
}
for(let [j,c,t] of [[0,accent,'受热壁'],[1,teal,'贴壁液膜'],[2,liquid,'其余液体']]){box(61+172*j,587,22,19,c);def(t,91+j*172,577,145,mut,15)}
cap('β 为正时，分配干度越高，成膜比例越低',638,154,593)
eq("\\frac{f_j}{1-f_j}=C_f\\left(\\frac{1-x_{f,j}}{x_{f,j}}\\right)^{\\beta}",619,205,620,98,22)
def('x 的下标 f,j 指分配干度，C 为归一化系数。',640,312,600)
eq("\\dot m_{f,j,0}=f_j\\dot m_{l,j,0}",622,362,614,71,23)
def('下标 0 表示入口，f 和 l 分别指膜流量和总液量。',642,436,577)
eq("\\sum_j f_j\\dot m_{l,j,0}=0.60\\sum_j\\dot m_{l,j,0}",618,479,621,90,20)
def('用全板液量加权的成膜比例 60% 反求归一化系数。',641,573,591,mut,15.5)
end('入口液体偏少的孔，分给受热面的比例也可能偏低。沿程还要计算补液和汽化。')
notes(['左侧是两孔计算示例，图中深绿色表示将要贴着受热侧流动的液体，颜色不表示精确膜厚。原模型只靠截面干度衰减换热。液膜版额外计算各孔贴壁份额。','小写 f 是无量纲成膜比例。质量流量的下标 f、l 指液膜和总液相，0 指孔入口。给定分相系数 0.75，成膜指数为 1。第 41 孔入口干度约 0.261，8 号约 0.059。两孔膜量用未舍入值计算。','全板入口膜量占比 60% 属于工程设定，Cf 通过各孔按液量加权的约束反求。当 β 为 0 时各孔成膜比例相同。没有独立膜厚或膜量测量。'],[cou+'inlets.csv，coupled 第 41 和 8 孔',liq+'，inlet_fractions'])
add(12,'受热侧液膜靠沉积补给，因夹带和汽化减少','液膜输运假设   /   沿流向 s 跟踪贴壁液体的质量流量。两端总液量之差给出本段净汽化需求。')
cap('受热面附近的液体交换',54,155);cap('单位长度上的液膜收支',654,155,568)
box(95,264,462,23,alloy);heat(109,260,430,4,44);panel(95,287,462,210)
poly([[95,287],[557,287],[557,295],[455,301],[342,306],[250,322],[95,331]],liquid)
poly([[95,458],[231,451],[320,471],[441,455],[557,463],[557,497],[95,497]],liquid)
arrow(100,307,169,307,white,4,12);arrow(444,293,540,293,ink,3,10)
arrow(186,427,186,323,teal,5,14);arrow(318,312,318,423,navy,5,14);arrow(456,302,456,423,red,5,14)
for(let j=0;j<5;j++)dot(142+j*72,435+j%2*10,5,blue)
mark("D",154,373,50,teal);mark("E",282,373,52,ink);mark("V_f",423,373,64,red)
label('沉积',177,348,102,teal,16);label('夹带',316,348,105,navy,16);label('汽化',456,348,103,red,16)
mark("\\dot m_f",79,229,116,teal);seg(86,248,104,294,teal,2)
arrow(96,537,550,537,teal,3,12);mark("s",582,537,50,teal)
caption('膜厚仅作示意。D、E 和 V 的单位为 kg/(s·m)。',44,568,558)
eq("\\frac{d\\dot m_f}{ds}=D-E-V_f",625,197,607,89,24)
eq("D=\\frac{b(\\dot m_l-\\dot m_f)}{\\ell},\\quad E=\\frac{(1-b)\\dot m_f}{\\ell}",622,285,623,94,21)
def('b 为平衡成膜比例，ℓ 为交换长度。',649,391,570)
def('基线假设 b = 0.60，ℓ = 0.25 m。',649,431,568,teal)
eq("0\\leq\\dot m_f\\leq\\dot m_l",647,475,559,62,22)
def('膜量不足时，其余液体承担剩下的汽化需求。',644,551,590)
end('液膜流量降到零时，孔内仍可能有液体。下游若补给充足，受热面也可能重新润湿。')
notes(['沿流向 s 的单位为 m。沉积 D、夹带 E、膜承担的净汽化量 Vf 均以 kg/(s·m) 表示。净补给是 b 倍总液量与当前膜量之差除以交换长度。','汽化需求由相邻截面的总液量差计算，包含降压闪蒸。膜不足时余量转由其他液体承担。冷凝优先补膜。程序以两个半步积分，取第一个半步后的膜量算换热。','入口 60% 约束与无汽化条件下的平衡膜份额 b 是两个独立参数，基线恰好同取 0.60。'],[liq+'，march',method+'，第 9 节'])

add(13,'总液量接近，预测壁温为什么能相差近 10 ℃？','参数敏感性   /   代表工况，第 41 孔距入口 348.4 mm 处。三个情景的总液相流量均约为 43 mg/s。')
eq("c=\\min\\left(1,\\frac{\\dot m_f}{r_*\\dot m_j}\\right),\\quad\\eta_w=(1-d_s)c",40,149,594,99,21)
eq("H_{\\mathrm{eff}}=H_v+\\eta_w(H_{\\mathrm{wet}}-H_v)",623,153,608,90,23)
def('c 为膜量覆盖权重，充分覆盖阈值 r* 暂取 0.10。',56,256,587,mut,15.5)
def('分层折减 dₛ 与 c 共同决定有效润湿权重。',56,296,580,mut,15.5)
def('H 为换热系数，下标 v、wet 分别指汽相和湿区。',647,256,585,mut,15.5)
def('从左到右，润湿权重为 46.0%、19.1%、4.0%。',647,296,585,mut,15.5)
for(let [j,keyName,ttl,lim,step,form] of [[0,'film_mg_s','加热侧膜流量（mg/s）',15,5,'0.00'],[1,'htc_W_m2K','有效换热系数（W/(m²·K)）',2000,500,'0'],[2,'wall_C','外壁温度（℃）',40,10,'0.00']]){
let x=45+j*399;label(ttl,x,357,385,ink,16.5)
chart('bar',x,408,382,208,[bar(ttl,d.probe.map(r=>r[keyName]),mut,[[1,blue],[2,j===2?red:teal]])],probeSrc+keyName,{cat:['β = 0','β = 1','β = 2'],labels:form,y:range(0,lim,step),gap:72})}
end('成膜假设会改变预测温差。接下来用相同测点检验两版模型能否复现实测的温度起伏。')
notes(['先看第一幅。膜流量从 11.60 降到 1.01 mg/s，同一单元的总液量却只有不到 1.1 mg/s 的变化。对应润湿权重分别为 45.95%、19.06% 和 4.01%。','以 β=1 为例，每秒通过约 144 mg 制冷剂，其中液体约 43 mg，贴壁液膜约 4.82 mg。膜量因子约 0.335，分层再削弱约 43%，有效润湿权重约 0.191。','第二幅给出两相区换热系数。液膜模型替代旧版干度衰减。第三幅温度来自铝板导热联算，位置是第 41 孔单元中心，与 T14 上排实测位置略有差别。三个情景均为预测。'],[probeSrc,W3+'，evaluate、solve_plate',liq+'，coverage'])
const data4=JSON.parse(await fs.readFile('four.json')),fSrc='汇报/.review/pairs.csv 中 440、510 四组各 11 个有效外壁测点。'
add(14,'四组壁温方差都更接近实测，中段温差仍偏小','实验对标   /   440、510 档，每组取相同的 11 个测点。两版共用各组估算边界，液膜版 β = 1。')
cap('各组测点壁温方差（K²）',54,155,701)
cap('T14 中段上下温差（K）',799,155,431)
chart('bar',41,214,713,322,[bar('实测',data4.map(v=>v.var[0]),ink),bar('原模型',data4.map(v=>v.var[1]),'#A0B3BF'),bar('液膜版',data4.map(v=>v.var[2]),teal)],fSrc+' 每组分别计算离均差平方和除以 11，单位 K²。',{cat:cases,legend:true,labels:'0.0',gap:57,y:range(0,90,15)})
chart('bar',777,214,456,322,[bar('实测',normal.map(i=>pairs[i].obs[0]),ink),bar('液膜版',normal.map(i=>pairs[i].film[0]),teal)],fSrc+' T14 上排温度减下排温度，单位 K。',{cat:cases.map(k=>k.replace('_','\n')),legend:true,y:range(0,18,6),gap:58})
eq("s_T^2=\\frac{1}{11}\\sum_{i=1}^{11}(T_i-\\bar T)^2",37,536,353,91,18)
def('每组以自身 11 点均温为基准。',388,562,371,mut,15)
label('实测约 14 K，预测 3.77–4.69 K',757,554,473,red,16.5)
end('四组 44 点的壁温均方根误差从 7.12 降至 3.94 K。温差更接近实测，热点位置也对吗？')
notes(['8595 代表 8.5C、9.5 分钟，9090 代表 9C、9 分钟，后缀为设定压力档。此处限定在 440、510 两档，其他压力档的偏差尚未解释，本页结论仅适用于展示的四组。','每组都排除 T27 三排和 T21 上排。原模型、液膜版和实测分别用自己的 11 点均温作中心，除以 11 得测点总体方差。方差越大，说明空间温度差异越显著。方差接近并不保证热点位置或绝对温度正确。','两版分相系数均为 0.75。原版按干度衰减换热，液膜版用入口成膜、沿程补给和润湿权重计算。W 边界把整窗平均流量和末段功率表值分别平分，尚未与壁温峰值同步。这是已参与模型分析的样本。'],[fSrc,pairSrc,six+'points.csv 与 boundaries.csv，W'])
const mapscale=[[12,[35,72,138]],[17,[30,136,170]],[21,[87,190,196]],[25,[177,224,198]],[30,[251,226,138]],[35,[249,157,68]],[40,[221,77,41]],[45,[176,27,44]],[50,[115,10,48]]]
function wallcolor(v){let k=1;while(k<mapscale.length-1&&v>mapscale[k][0])k++
let [lo,c]=mapscale[k-1],[hi,b]=mapscale[k];return c.map((e,j)=>Math.round(e+(b[j]-e)*Math.min(1,Math.max(0,(v-lo)/(hi-lo)))))}
function colorHex(v){return '#'+wallcolor(v).map(z=>z.toString(16).padStart(2,'0')).join('')}
function axisMix(xs,len,total){let j=0;return Array.from({length:len},(_,i)=>{let v=i*total/(len-1);while(j<xs.length-2&&xs[j+1]<v)j++;return [j,Math.max(0,Math.min(1,(v-xs[j])/(xs[j+1]-xs[j]))) ]})}
function sensorField(v,x,y,w,h){
let ux=axisMix(v.x,2*w,671.28),uz=axisMix(v.z,2*h,64.4)
raster((u,z)=>{let [i,f]=ux[Math.round(u*(2*w-1))],[j,g1]=uz[Math.round((1-z)*(2*h-1))];let row=r=>v.wall[r][i]*(1-f)+v.wall[r][i+1]*f;return wallcolor(row(j)*(1-g1)+row(j+1)*g1)},2*w,2*h,x,y,w,h,'液膜版预测外壁温度场 '+v.name)

v.pos.forEach(([Z,X],j)=>{let a=x+w*X/671.28,b=y+h*(1-Z/64.4);dot(a,b,10,white,ln('#233E52',1.5));dot(a,b,7.6,colorHex(v.temp[0][j]))})}
add(15,'四组最热测点均在出口上排，模型也定位到这里','外壁温度对照   /   底图为液膜版预测，圆点填色为实测。上排三个圆点从左到右依次为 T14、T8、T1。')
for(let [i,v] of data4.entries()){
let x=59+i%2*594,y=151+Math.floor(i/2)*193
txt(v.name,x,y,187,48,18.5,ink,true)
txt('11 点均方根误差  '+v.rmse[1].toFixed(2)+' K',x+207,y,349,48,15.5,mut,false,'right')
sensorField(v,x,y+52,555,126)
}
arrow(59,571,159,571,teal,4,13);def('流向',175,552,79,ink,16)
raster(u=>wallcolor(12+38*u),1460,32,287,558,730,16,'外壁温度共用色标，范围 12 到 50 ℃')
for(let n of [12,15,20,25,30,35,40,45,50])mid(n,287+730*(n-12)/38-25,580,50,33,15,ink)
def('℃',1034,546,55,ink,17)
dot(1123,569,11,white,ln(ink,1.6));dot(1123,569,8,colorHex(36));def('实测',1145,550,81,ink,16)
end('四组均能识别出口上排的高温风险，中段上排仍低估 6.80–8.58 K。')
notes(['色标及圆点表示绝对外壁温度。每幅底图由 48 孔 × 80 段温度在截面中心之间插值。纵向放大便于观察。圆点只标已有实测，坐标按现有尺寸链估计，未补造缺测点。','从测点中取最大值，四组实验和模型均为 T1 上排。计算的场内峰值不能直接等同于测点最大值。原模型同样命中四组，因此改进程度还要看上一页误差和方差。','结论限于本次两档四组。实测与模型有共同的上热下冷趋势，尚不能单凭温度图证明重力分相就是唯一根因。'],[six+'fields 下四个 *_W.npz 的 wall、X、Z',six+'points.csv，test=W、valid11=1，位置与壁温',fSrc])
add(16,'改善上部供液，优先试验可更换的入口节流片','工程建议   /   试验集管只对下部 1–24 号孔适当节流，尝试把更多液体分给上部。效果待验证。')
cap('为什么上排更热',54,159,498);cap('同一块试验板，只改变下半部开口',556,159,676)
for(let [i,v] of [['汽液密度不同','浮力使汽泡相对液体上升，集管上部易偏汽'],['上部供液减少','补液若赶不上汽化，受热面润湿减弱'],['换热减弱','相同热负荷下，局部外壁温度升高']].entries()){
let y=227+i*132;txt(v[0],62,y,451,45,20,i===2?red:ink,true);def(v[1],63,y+46,483,mut,16);if(i<2)arrow(82,y+89,82,y+123,teal,3,11)}
for(let j=0;j<2;j++){
let x=593+j*342;label(j?'试验件':'原结构',x-22,209,279,ink,17)
box(x+18,269,70,215,gas,ln(mut,2));arrow(x-32,376,x+37,376,teal,4,14)
for(let k=0;k<8;k++){let y=276+k*26;
box(x+88,y,141,18,k>3?'#9ACFE3':'#D6ECF2');seg(x+88,y,x+229,y,dusk,1.5)
if(j&&k>3){box(x+85,y-1,13,6,accent);box(x+85,y+13,13,6,accent)}
arrow(x+114,y+9,x+202,y+9,navy,2,9)
}
if(j){for(let k=0;k<4;k++)box(x+85,374+k*26,13,11,accent)}
g(x+248,289,81);label(j?'下半部缩小有效开口':'各孔入口保持原尺寸',x-25,496,306,j?red:mut,16)
}
def('试验顺序为原开口、轻度节流、恢复原开口。',550,565,660,ink,16.5)
end('保持流量、入口焓和功率一致，检查上排是否降温、下排是否新增热点、压降是否可接受。')
notes(['实测支持上热下冷。密度差会使汽泡相对液体上浮，进而偏置各孔供液；受热面供液不足的解释来自模型，尚待独立检验。','建议先做可拆卸的分配端样件，在下部第 1 至 24 孔入口使用局部缩口的节流片，保持上部第 25 至 48 孔畅通。右图仅示意孔口变化，未给定开孔尺寸和预期降温幅度。优先比较可更换构件，避免先改挤压模具。','逐档比较单板压降、T14 和 T1 上下温差及全板最高实测壁温，监控下排是否出现新的高温。应同步核对实际单板流量及热量。节流可能只增加汽相流量或引起总压降升高，需核实上部液相供给是否改善。该结构尚未经过计算或试验验证。'],[mec+'groups.csv，G3、G4 分配趋势',liq+'，inlet_fractions、march',fSrc,'可换节流片为本次提出的试验设想。'])
add(17,'备查 1    怎样保证各孔的汽相总量守恒？','分相计算   /   先在集管参考压力下分配干度，再用孔口实际压力和入口焓重算局部相态。')
cap('入口通量与静压',55,158);cap('限幅、反求干度与汽相校正',651,158)
eq("J=\\frac{\\dot M}{A_H}\\left(\\frac{1-x_{\\mathrm{in}}}{\\rho_l}+\\frac{x_{\\mathrm{in}}}{\\rho_v}\\right)",44,211,569,100,21)
def('A 的下标 H 指集管截面，in 指单板入口。',60,319,555)
eq("\\rho_m=\\alpha\\rho_v+(1-\\alpha)\\rho_l",40,377,574,76,22)
eq("dp_g=-\\rho_m g\\,dz",38,454,574,77,22)
def('混合密度由体积分数加权，z 轴向上为正。',60,553,556)
eq("\\alpha_j=\\mathrm{clip}(\\alpha_j^*,0.02,0.98)",638,209,595,68,20)
def('按第 7 页滑移关系反求各孔试分配干度。',654,282,574)
eq("x_{f,j}=\\min(1,\\,k x_j^*)",637,338,595,77,22)
eq("\\sum_j\\dot m_j x_{f,j}=\\dot M x_{\\mathrm{in}}",637,416,595,103,22)
def('统一系数 k 由总汽量约束反求，星号表示试算值。',649,546,600,mut,15.5)
end('基线分相系数固定为 0.75，入口通量随工况而变，四组分相强度 γ 为 0.193–0.322。')
notes(['入口体积通量 J 的单位是 m/s，集管截面为 142.3 mm²。静压采用含方向的高度增量，力的大小用正值。','反求干度时滑移比也随干度变化，计算采用迭代。若个别孔干度超过 1，限至 1，并重求校正系数。','分配干度乘当地参考汽化潜热再加饱和液焓得到入口比焓。随后用支路压力求孔口相态。'],[W3+'，split_shape、split、header',six+'checks.csv，gamma'])
add(18,'备查 2    分层后的润湿周长怎样估计？','工程假设   /   沿流向看矩形孔，左壁受热，重力向下。深蓝线表示各截面假设的润湿边界。')
cap('充分润湿与理想分层截面',54,163,590);cap('分层折减与湿区换热',653,163,584)
for(let j=0;j<2;j++){let x=81+j*284;box(x-10,264,224,151,alloy);box(x,274,204,131,gas);box(x-13,264,10,151,accent)
if(!j){box(x,274,204,131,gas,ln(blue,7))}
else{box(x,363,204,42,'#9BDDF0');seg(x,363,x,405,blue,7);seg(x,405,x+204,405,blue,7);seg(x+204,405,x+204,363,blue,7);seg(x,363,x+204,363,blue,1.5)}
dim(x,245,x+204,245);mark("w",x+102,220,54,ink,16);dim(x+221,274,x+221,405);mark("a",x+244,340,42,mut,17)}
label('完整周长',80,432,244,ink);label('底边和两段侧壁',343,432,250,ink);g(60,443,65)
eq("P=2(w+a)",53,488,249,68,19)
eq("P_s=w+2a(1-\\alpha)",318,488,303,68,19)
caption('液层高度按孔高 a 与液相体积分数的乘积估算。',40,562,595)
eq("Bd=\\frac{(\\rho_l-\\rho_v)gD_h^2}{\\sigma}",639,212,589,93,22)
def('D 为水力直径，邦德数衡量重力与表面张力之比。',655,307,586)
eq("d_s=\\frac{Bd}{1+Bd}\\left(1-\\frac{P_s}{P}\\right)",640,349,593,92,21)
eq("H_{\\mathrm{wet}}=H_0\\sqrt{N_b^2+C_b^2}",637,455,595,72,22)
def('H₀ 为液相对流基准，N、C 为核态和对流增强因子。',651,544,579,mut,15.5)
end('湿区采用 Kim–Mudawar 关联式。分层折减与液膜覆盖权重相乘，只用于两相区。')
notes(['w 为 1.60 mm，a 为 0.95 mm，水力直径 Dh 为 2wa/(w+a)。ρl 和 ρv 为液汽密度，σ 为表面张力。右图把液体看作占据底部的连续层。','用估算湿周折减换热属于工程假设，对侧面供液的代表性需要检验。湿区换热中的 N 和 C 分别为核态与对流增强因子，基准取关联式中液相对流项。','湿区公式中的干度不超过关联式预测的干涸起始干度。启用液膜后，取消原来的干度线性衰减，避免额外重复折减。'],[km+'，km 的 db、nb、cb、wet_only',W3+'，evaluate 的 bond、dry_weight'])

add(19,'备查 3    铝板怎样把热量传给邻孔？','各单元既通过盖板和肋片向制冷剂传热，又沿流向及跨孔方向与相邻单元交换热量。')
cap('外壁节点与四个相邻节点',56,161,525);cap('节点热平衡',624,161,600)
for(let i=0;i<3;i++)for(let j=0;j<3;j++){let x=94+i*145,y=250+j*100;box(x,y,143,98,i===1&&j===1?'#FBE0CC':'#DEEEF4');dot(x+71,y+49,7,i===1&&j===1?red:mut)}
for(let [u,v] of [[1,0],[-1,0],[0,1],[0,-1]])arrow(310+u*15,399+v*13,310+u*127,399+v*83,teal,4,12)
label('i',283,348,54,red,17);label('k',424,349,57,ink,17);caption('横向为流向，纵向为孔列方向',50,563,521)
eq("Q_i^{\\mathrm{ext}}=Q_i+\\sum_{k\\in N_i}K_{ik}(T_i-T_k)",587,200,659,128,22)
def('外部输入等于制冷剂吸热与向邻点净导热之和',606,341,629,ink,16)
def('i 为当前节点，k 属于相邻节点集合 Nᵢ',606,399,625)
def('Qᵢ 为制冷剂吸热功率，上标 ext 表示外部输入',606,442,639)
def('K 为节点间热导（W/K），T 为外壁温度',606,485,615)
def('当邻点温度较高时，热量会流入当前节点',606,540,623)
end('跨孔导热会改变高温区的宽度，局部输入热量与本孔吸热量可以不同。')
notes(['图中箭头表示热流的参考正方向。边缘节点仅与实际相邻节点相连。轴向热导包含盖板与铝肋，跨孔热导由盖板提供。','局部吸热量用上一页换热系数和第 10 页热阻求得。有效换热面积含肋效率，边孔按一侧肋计算，内部孔按两侧计算。','联立 48 乘以 80 个外壁节点。所有节点求和时，板内导热相互抵消，剩余的是外部输入和流体吸热。'],[W3+'，grid、solve_plate',method+'，式（54）至（58）'])
const extra=JSON.parse(await fs.readFile('extra.json'))
add(20,'备查 4    入口成膜分配改变膜流量归零的位置','代表工况计算   /   第 41 孔，分相系数 0.75。用截面膜流量首次为零的位置判断模型中的局部耗尽。')
cap('受热侧膜流量（mg/s）',52,162,610)
chart('scatter',41,224,638,324,extra.curves.map((v,i)=>ser('β = '+i,v.x,v.f,[mut,blue,red][i])),cou+'previous、coupled、strong.npz，balance_F 第 41 孔，截面由 dx_mm 累积。',{x:range(270,470,40),y:range(0,25,5),legend:true})
caption('距入口距离（mm）',52,555,603)
cap('区段收支示例，β = 0',721,162,500)
def('344 至 429 mm 区间，单位为 mg/s。',722,221,494)
for(let [i,v] of [['区段入口','12.23',ink],['沉积减夹带','+5.13',teal],['液膜汽化','−16.38',red],['区段出口','0.98',ink]].entries()){
let y=291+i*73;def(v[0],726,y,248,ink,17);txt(v[1],1000,y-5,172,49,21,v[2],true,'right');if(i<3)seg(723,y+52,1172,y+52,lt,1)}
end('β 依次取 0、1 和 2，计算的首次耗尽位置为 446、404 和 370 mm，尚无实测位置。')
notes(['横坐标为轴向单元边界。不同于备查 5 按测温排高度插值得到的 30 ℃ 位置。第一处零值是离散截面判据。','右侧选 β=0 说明收支。沉积 5.988 减去夹带 0.859 后得到净补给 5.130 mg/s，约抵消汽化量的 31%。同一区段 β=1 和 2 时，耗尽后由其他液体承担部分汽化。','收支闭合仅说明计算满足质量约束。'],[cou+'previous.npz、coupled.npz、strong.npz，balance_F / dx_mm',root+'G4_film075/review/budget.csv，channel=41'])
add(21,'备查 5    出口温差相近，预测升温位置却相差 207 mm','数值对照   /   固定代表工况和分相系数 0.75。用上排外壁首次达到 30 ℃ 的位置比较模型。')
cap('距入口的升温位置（mm）',52,161,660)
chart('bar',42,228,639,356,[bar('上排首次达到 30 ℃',[343.99,385.43,428.24,551.35],blue,[[3,mut],[0,teal]])],six+'review/model_steps.csv，X30_mm。',{cat:['β = 2','β = 1','β = 0','原模型'],labels:'0',direction:'bar',y:range(0,650,100),gap:58})
cap('同一组预测的外壁温度场',746,161,492)
def('原模型     出口上下温差 23.70 K',735,218,484,mut,16.5);field(d.baseField,734,265,463,95,'原模型外壁温度场，左进右出')
def('β = 2       出口上下温差 23.58 K',735,370,493,teal,16.5);field(d.strongField,734,415,463,95,'成膜指数 2 的外壁温度场，使用相同色标')
key(752,539,362)
end('30 ℃ 只用于比较升温位置。β = 2 时，第 41 孔膜流量首次归零在约 370 mm 处。')
notes(['四次计算的输入相同。原模型改为统一入口成膜后，30 ℃ 的首次位置从 551 mm 到 428 mm。随后将 β 提高至 1 和 2，该位置前移至 385 和 344 mm。','207 mm 是两版预测之间的差。上排温度按传感器高度插值，膜量归零按第 41 孔首个零流量截面确定。真实干涸位置尚无独立实验测量。','两幅图使用同一色标，左进右出、上部为高孔号。此处采用统一的代表点，不能用作四组同边界对标结果。'],[six+'review/model_steps.csv，base、previous、coupled、strong',root+'G4_c075/field.npz',cou+'strong.npz，wall_C、balance_F'])
await fs.writeFile('eq.json',JSON.stringify(eqList));await fs.writeFile('eq.md',eqList.map(a=>'$$'+a.tex+'$$').join('\n\n'));
await (await PresentationFile.exportPptx(p)).save('draft.pptx');console.log('exported',count);await fs.writeFile('sources.json',JSON.stringify(chartSources));
