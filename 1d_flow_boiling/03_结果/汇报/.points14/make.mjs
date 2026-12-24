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

add(1,'出口温差接近，液膜模型预测的升温位置前移 207 mm','模型对照   /   两条曲线采用同一代表工况。实测点取自第 2 页，边界条件不同，仅供趋势参考。')
cap('上排外壁温度（℃）',53,156,585)
cap('外壁温度场',688,156,325)
arrow(1027,178,1110,178,teal,3.5,12);def('流向',1127,158,85,teal)
const C0='#344F66',C2='#007F81',X0=551.3538232,X2=343.98842428
lineKey(55,213,134,'原模型',C0);lineKey(201,213,240,'液膜模型 β = 2',C2)
const plum='#75267E', measured=ser('9090_510 上排实测',[347.14,429.28,621.28],[33.39,37.15,43.38],plum,'diamond',0)
measured.marker.size=14;measured.marker.line=ln(white,1.5)
chart('scatter',43,263,598,304,[ser('原模型',d.x,d.c075,C0,'none',4.5),ser('液膜模型 β = 2',d.x,d.b2,C2,'none',4.5),ser('30 ℃ 参照线',[0,680],[30,30],red,'none',2,'dashed'),ser('上排首次达到 30 ℃',[X2,X0],[30,30],red,'circle',0),measured],root+'G4_c075/profiles.csv、G4_coupled075/profiles.csv 的 strong 上排曲线，six_cases/review/model_steps.csv 的 X30_mm。03_结果/分相模型/six_cases/points.csv，9090_510 上排有效点 T14、T8、T1。',{x:range(0,700,100),y:range(10,50,10)})
sh('diamond',407,220,19,19,plum);txt('9090_510 实测',437,211,213,36,16,plum,true)
mid('344 mm',314,404,142,41,16,C2,true)
mid('551 mm',466,415,142,41,16,C0,true)
arrow(489,400,356,400,red,3.5,12);mid('距入口距离（mm）',64,568,570,40,16,mut)
for(let [i,a] of [d.baseField,d.strongField].entries()){
let y=212+i*172,col=i?C2:C0
lineKey(689,y,265,i?'液膜模型  β = 2':'原模型',col)
txt('出口上下温差  '+(i?'23.58':'23.70')+' K',927,y,291,34,16,col,true,'right')
field(a,689,y+41,530,109,i?'液膜模型上排首次达到 30 ℃ 的位置为 344 mm':'原模型上排首次达到 30 ℃ 的位置为 551 mm')
dot(689+530*(i?X2:X0)/671.28,y+41+109*(1-54.2398/64.4),8,red,ln(white,3))
}
key(712,559,434)
end('红点标出两版模型首次达到 30 ℃ 的位置。实测上排在 T14 已达 33.39 ℃，升温起点仍未知。')
notes(['先看右边。分相系数固定为 0.75，两版在同一组边界下的出口上下温差只相差 0.12 K，下面一幅的高温区却向入口延伸。红点为模型的温度阈值位置。','左图用上排测点所在高度的沿程曲线解释这段差异。沿水平虚线读数，原模型首次达到 30 ℃ 在 551 mm，液膜模型 β=2 时在 344 mm，前移约 207 mm。中间两档 β=0 和 1 分别为 428 和 385 mm。','紫色菱形为 9090_510 实测。上排 T14、T8、T1 分别为 33.39、37.15、43.38 ℃，估计位置为 347.14、429.28、621.28 mm。T27 和 T21 上排缺测，不补值、不连线。代表工况与 9090_510 流量、入口状态和功率不同，仅比较趋势，不据此评价误差。','30 ℃ 用作比较升温位置的统一参照，不能据此确定实际干涸。此页选择 β=2 放大机制差异。下一页回到各组实验估算边界，液膜版固定 β=1，方差对照在备查 5。'],[root+'G4_c075/profiles.csv、field.npz',cou+'profiles.csv、strong.npz',six+'review/model_steps.csv，base、previous、coupled、strong',six+'points.csv、observations.csv，9090_510 上排有效读数'])

await fs.writeFile('eq.json',JSON.stringify(eqList));await fs.writeFile('eq.md',eqList.map(a=>'$$'+a.tex+'$$').join('\n\n'));
await (await PresentationFile.exportPptx(p)).save('draft.pptx');console.log('exported',count);await fs.writeFile('sources.json',JSON.stringify(chartSources));
