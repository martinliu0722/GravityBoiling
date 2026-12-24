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


add(1);txt('R134a  直冷口琴管',64,56,660,48,18,teal,true);txt('口琴管冷板的重力影响与局部热点风险',60,110,1180,95,39,ink,true,'left','Title');notes(['快充时，整板吸热量相近的两块冷板，极柱附近的最高温度也可能不同。今天从组件 2 的三排壁温出发，讨论分流和局部润湿能解释哪些现象。','封面为代表工况计算的外壁温度场，通道沿水平方向延伸。实测只覆盖离散位置。'],['《口琴管重力影响研究逻辑链》第 1、6 节','03_结果/分相模型/results/G4.npz，Twall_C，原 G4 代表点。']);
field(d.G4,168,252,1048,300,'代表工况 G4 的计算外壁温度场，上部出口侧最热')
box(62,252,97,300,alloy,none,'口琴管截面');for(let j=0;j<48;j++)box(72,254+j*6.17,77,4,ink,none,'截面孔 '+(48-j));
mid('截面',52,564,115,47,17,mut);txt('原 G4 代表工况的外壁温度场',169,565,490,43,17,mut);key(785,576,370);
add(2,'极柱冷板为什么需要关注逐孔供液？','两块冷板并联供液。组件 2 内的 48 条水平通道沿高度排列。')
head('极柱与冷板接触区示意',56,161,405);head('组件 2 的制冷剂流向',477,161,475);
for(let i=0;i<3;i++){let x=61+i*113;box(x,347,97,177,'#E2EAF0',ln('#93AEB9',2),'电芯');box(x+12,330,73,17,'#8EA6B3');box(x+29,301,39,29,'#C8844D');arrow(x+48,375,x+48,302,red,5,14)}
box(54,237,337,63,alloy,ln(mut,2),'冷板');for(let i=0;i<9;i++)box(64+36*i,248,27,40,teal);
mid('极柱向冷板传热',55,535,335,46,18,red,true);
plate(481,236,685,294);for(let r of [284,383,482])arrow(698,r,958,r,ink,4,15);
mid('入口',451,535,130,47);mid('出口',1073,535,130,47);mid('48 条并联微通道',652,535,345,47,18,teal,true);g(1201,267,104);
end('即使单板总流量相同，各孔分到的液量也可能不同。')
notes(['极柱把热量传给铝板，制冷剂沿水平方向吸热汽化。左图只表示传热路径，电芯数量和接触尺寸为示意。','右图放大被测的组件 2。微通道按从下到上编号，最下方为 01 孔，最上方为 48 孔。沿板厚方向并联的另一块板不在计算域内。'],[ref+'第 1、2、5.2 节','01_背景/分相模型/geometry-01.svg、geometry-02.svg，方案 A'])
add(3,'出口附近，实测上排比下排高 24.31 K','9090_510 工况的组件 2 外壁温度（℃），制冷剂从 T27 流向 T1')
let st=['T27','T21','T14','T8','T1'];let loc=[182,467,613,759,1039];
for(let i=0;i<5;i++)mid(st[i],loc[i]-66,164,132,43,19,i===4?red:ink,true);
for(let j=0;j<3;j++){let y=263+j*113;txt(['上排','中排','下排'][j],54,y-20,90,44,18,ink,true);seg(148,y,1100,y,'#DDE8EC',3);for(let i=0;i<5;i++){let v=d.obs[j][i],x=loc[i];dot(x,y,49,v===null?'#EDF2F4':v>40?'#C13A1F':v>=33?'#F5AB65':v>24?'#FEE5B0':v<20?'#A5D7E8':'#CEEBEF');mid(v==null?'缺测':v.toFixed(2),x-52,y-23,104,46,v==null?15:18,v==null?mut:v>40?white:ink,true)}}
seg(1112,263,1130,263,red,3);seg(1130,263,1130,347,red,3);seg(1130,410,1130,489,red,3);seg(1112,489,1130,489,red,3);mid('24.31 K',1072,351,172,52,22,red,true);arrow(178,578,1041,578,teal,3,15);
end('若只测出口中排，读数会比上排低 13.28 K。')
notes(['每一列对应一个测站。先看出口附近的 T1，三个实测值分别为 43.38、30.10 和 19.07 ℃。各圆点表示单独读数，颜色辅助辨认高低。','T27 三排零值和 T21 上排均按缺测处理。图中站间距为示意，T21 上排缺测使我们无法确定温升起点。'],['01_背景/分相模型/six_cases/observations.csv，9090_510 三排数据',six+'README.md，测点与误差'])
add(4,'六组实验在中段已出现约 14 K 的上下温差','每组取同一测站的上排温度减去下排温度，出口附近的温差分布更分散')
head('各测站实测上下温差（K）',55,157,520);
chart('line',46,215,817,383,d.six.map((v,i)=>ser(v.case,undefined,d.diff[i],colors[i],['circle','diamond','triangle','square','circle','diamond'][i],3)),six+'review/station_changes.csv，第 2 至 7 行',{cat:['T14  中段','T8','T1  出口附近'],legend:true,y:range(0,28,7)});
txt('T14 中段',911,232,295,44,18,mut);txt('13.36–14.87 K',910,278,327,60,25,ink,true);
txt('T1 出口附近',911,393,300,44,18,mut);txt('1.57–24.31 K',910,439,325,60,25,red,true);
end('8595_595 的最高有效测点在中段，单测出口会漏掉这处高温。')
notes(['六组数据在三个完整测站都呈现上排高于中排、中排高于下排。折线仅连接同一工况的测站读数，横轴按站排列。','8595_595 在 T14 上排测得 38.37 ℃，到了 T1 只剩 21.35 ℃。六组没有成对翻转试验，因此还无法量化重力贡献。'],[six+'review/station_changes.csv，T14_gap_K、T8_gap_K、T1_gap_K','01_背景/分相模型/six_cases/observations.csv，8595_595'])
add(5,'怎样从单板总流量求出各孔的液相流量？','一维网络逐孔匹配压降，结合入口干度计算各孔液量，再与铝板二维导热耦合')
head('分相模型的单板几何',55,157,544);head('入口集管与并联支路',688,157,518)
plate(58,248,511,282);mid('流长 671.28 mm',82,203,460,39,16,mut);g(594,282);arrow(181,396,440,396,ink,4,16);mid('单孔截面 1.60 mm × 0.95 mm',50,536,535,52,17);
let ys=[255,320,453,518];for(let X of [758,1147]){seg(X,255,X,518,teal,7);for(let y of ys)dot(X,y,9,teal)}
for(let j=0;j<4;j++){let y=ys[j];seg(768,y,1137,y,'#84A4B4',3);arrow(1023,y,1112,y,teal,4,14);box(832,y-23,169,46,white,ln('#8CA6B5',2),'支路');mid(['48 号孔','47 号孔','02 号孔','01 号孔'][j],832,y-23,169,46,16,ink,true)}
arrow(668,386,757,386,teal,5,16);arrow(1149,386,1231,386,teal,5,16);mid('其余 44 条支路',806,366,265,42,16,mut);mid('分配',682,541,149,44,16,mut);mid('汇流',1074,541,147,44,16,mut);end('每孔入口液相流量等于该孔总质量流量乘以入口液相质量分数。')
notes(['入口至出口的每条完整并联路径都要满足相同压差。先联立集管压力和支路阻力求流量，再由每孔的入口汽液组成计算供液。','通道焓平衡给出汽化程度。铝盖和肋片把部分热量传到邻孔，求解局部换热与板内导热后才能得到外壁测点温度。'],[ref+'第 5.2 至 5.7 节','02_方法/分相模型/模型说明/分相模型.md，第 2 至 7、11 至 12 节'])
add(6,'微通道水平布置时，重力还能影响哪里？','重力在孔长方向的分量为零，仍可影响竖直集管中的分配和孔内润湿')
for(let [i,h] of ['集管静压','集管汽液分相','孔内截面分层'].entries())mid(h,49+i*400,168,377,53,21,ink,true)
for(let i=0;i<2;i++){let x=111+400*i;box(x,252,99,252,i?gas:'#D7EAF0',ln(mut,2));for(let j=0;j<5;j++){let y=269+54*j;box(x+98,y,136,14,'#CFDFE6');arrow(x+106,y+7,x+122+(i?j*22+17:j*20+26),y+7,i?liquid:ink,5,12)}g(x-32,284,111);
if(i){box(x+1,380,97,123,liquid);for(let j=0;j<7;j++)dot(x+20+(j%3)*28,414+Math.floor(j/3)*32,11-j*.8,gas);for(let j=0;j<4;j++)dot(x+19+j*18,328+(j%2)*24,5,liquid)}
else for(let j=0;j<5;j++)box(x+10,264+j*54,23+13*j,18,'#307CA3')}
box(893,276,267,198,alloy,ln(mut,2));box(909,292,235,166,gas);box(909,394,235,64,liquid);box(1144,276,16,198,'#E88C57');for(let y of [309,362,415])arrow(1220,y,1164,y,red,4,14);g(863,307);mid('汽相',939,322,173,37,16);mid('液相',939,405,173,37,16,white,true);
for(let [i,t] of ['各支路可用压差改变','上部孔可能分到更少液体','加热面润湿程度改变'].entries())mid(t,42+i*400,529,390,51,17,ink,true)
end('接下来分别启用这三种作用，比较模型预测的出口上下温差。')
notes(['左图用条长示意静压随深度的变化。支路的可用压差由入口和出口集管共同决定。','中图蓝色箭头表示各孔取液的假设趋势。右图从孔端观察，单侧加热面位于右侧。示意图只解释机制，真实相界面有待观测。'],[ref+'第 6.1 至 6.5 节','02_方法/分相模型/phase_split_model.py，静压、分相和横向分层'])
add(7,'代表工况下，集管分相对出口温差影响最大','五组模型共用同一几何和入口条件，G0 为零重力参照')
head('各组启用的机制',56,162,470);head('出口上下温差（K）',606,162,570);
for(let [j,v] of ['组别','静压','分相','分层'].entries())mid(v,47+124*j,221,114,47,17,mut,true);
for(let [i,v] of ['000','100','110','101','111'].entries()){let y=286+61*i;mid('G'+i,47,y,114,47,18,(i===2||i===4)?red:ink,true);for(let j=0;j<3;j++)mid(v[j]==='1'?'开启':'关闭',171+124*j,y,114,47,16,v[j]==='1'?teal:'#708695',v[j]==='1')}
chart('bar',576,278,655,337,[bar('出口上下温差（K）',[...d.gaps].reverse(),blue,[[2,red],[0,red]])],mec+'groups.csv，旧 T27 对应新 T1',{cat:['G4','G3','G2','G1','G0'],y:range(-10,50,10),direction:'bar',labels:'0.00'});
end('保持静压和孔内分层不变，开启集管分相后，出口温差增加 35.19 K。')
notes([rep,'G1 仅开启静压，G2 在此基础上开启集管分相，G3 则加入孔内分层，G4 三者均开启。G3 与 G4 的差值隔离出本组假设下的分相效应。','35.19 K 是数值对照的差值。实际重力贡献仍需配对试验。'],[mec+'groups.csv 和 contrasts.csv，原分相系数为 1，旧 T27 对应现 T1'])
add(8,'开启集管分相后，上半板分到的液量减少','G3 和 G4 只改变集管分相设置，孔号从下到上依次为 1 至 48')
head('各孔入口液相流量（mg/s）',55,159,566);head('计算外壁温度场',679,159,535)
chart('scatter',45,213,564,344,[ser('G3',idx,d.G3liquid,mut),ser('G4',idx,d.G4liquid,teal)],mec+'channels.csv，G3、G4，liquid_feed_g_s 乘 1000',{x:range(0,48,8),y:range(0,350,70)});lineKey(67,572,203,'G3  关闭分相',mut);lineKey(293,572,212,'G4  开启分相',teal);txt('孔号',557,566,77,46,15,mut)
for(let [i,k] of ['G3','G4'].entries()){let y=213+i*163;txt(k+'   上半板液量占比 '+(i?'38.63%':'49.56%'),678,y,529,38,17,i?teal:mut,true);field(d[k],680,y+44,535,104,'外壁温度，'+k+'，左进右出，48 号孔在上方')}
key(696,553,438);end('上半板入口液量占比下降约 10.9 个百分点，出口上部出现高温区。')
notes(['以第 25 至 48 孔入口液相流量之和除以全板入口液量。G3 的占比为 49.5585%，G4 为 38.6344%，按未舍入值相减约为 10.92 个百分点。','两幅温度场使用同一色标。右上角的高温与上部取液减少同时出现，下一步需要看模型在中段是否也符合实验。'],[mec+'channels.csv、groups.csv',root+'results/G3.npz 和 G4.npz，Twall_C'])


add(9,'出口温差接近实测，中段上排为什么仍偏冷？','调整集管分相系数后，代表工况的出口温差为 23.70 K，9090_510 实测为 24.31 K')
head('上排外壁温度（℃）',55,155,615);
lineKey(54,212,217,'原模型  1.00',mut);lineKey(290,212,263,'调整后  0.75',teal);lineKey(536,212,308,'9090_510 实测',blk,true)
chart('scatter',45,265,801,308,[ser('分相系数 1.00',d.x,d.c1,mut,'none',4,'dashed'),ser('分相系数 0.75',d.x,d.c075,teal),ser('9090_510 实测',[347.14,429.28,621.28],d.obs[0].slice(2),blk,'circle',0)],'03_结果/分相模型/results/curves.csv，G4 上排。03_结果/分相模型/G4_c075/profiles.csv，upper。01_背景/分相模型/six_cases/observations.csv，9090_510 上排。',{x:range(0,700,100),y:range(10,60,10)});
mid('T14',402,350,90,38,15,blk,true);mid('距入口距离（mm）',208,573,485,40,16,mut)
head('T14 上排',905,212,292);txt('实测参考',906,275,300,36,16,mut);txt('33.39 ℃',904,312,310,65,28,blk,true);txt('调整后预测',906,410,298,37,16,mut);txt('19.67 ℃',904,445,322,64,28,teal,true);
end('两组边界不同。中段相差 13.72 K，提示还需检查加热面何时开始缺液。')
notes([warn,'分相系数从 1 降至 0.75，出口温差缩小，但上排首次达到 30 ℃ 的位置反而从 491 mm 推迟至 551 mm。T14 上排仍比实测低 13.72 K。','若仍以整个截面剩余液体判断润湿，就可能忽略加热面局部缺液。'],[root+'G4_c075/diagnosis/by_position.csv，T14、T8、T1 上排',root+'G4_c075/profiles.csv 和 results/curves.csv',six+'review/model_steps.csv，前两行'])
add(10,'孔内还有液体，加热面为什么会先缺液？','图中上侧为加热壁。液滴沉积补充液膜，汽化与夹带消耗液膜。')
function filmSection(x,y,w,h,j){let thick=[.22,.1,0][j];box(x,y,w,h,gas,ln('#7899AC',2),'单孔内腔');box(x,y-14,w,14,j===2?accent:alloy,none,'受热壁');box(x,y+h,w,14,alloy,none,'背侧铝壁')
for(let i=1;i<5;i++)arrow(x+i*w/5,y-55,x+i*w/5,y-17,red,3.5,11)
if(j!==2)poly([[x,y],[x+w,y],[x+w,y+h*thick*.72],[x+w*.6,y+h*thick],[x+w*.25,y+h*thick*.88],[x,y+h*thick*1.1]],liquid)
else{poly([[x,y],[x+w*.18,y],[x+w*.1,y+6],[x,y+9]],liquid);poly([[x+w*.91,y],[x+w,y],[x+w,y+6]],liquid)}
poly([[x,y+h*.77],[x+w*.27,y+h*.8],[x+w*.58,y+h*.74],[x+w*.83,y+h*.8],[x+w,y+h*.77],[x+w,y+h],[x,y+h]],liquid)
for(let i=0;i<4;i++)dot(x+w*(.15+.19*i),y+h*(.61+(i%2)*.07),4+i%3,liquid);
}
for(let j=0;j<3;j++){let x=58+j*400;mid(['充分润湿','液膜变薄','局部耗尽'][j],x,164,351,49,20,j===2?red:ink,true);filmSection(x,291,351,224,j);}
arrow(133,408,133,342,teal,4,13);txt('沉积',146,362,87,42,16,teal,true);arrow(304,342,304,412,ink,4,12);txt('夹带',315,356,85,42,16,ink,true);
arrow(559,322,559,396,red,4,14);txt('汽化',574,343,134,50,17,red,true);mid('局部干区',916,301,232,59,18,red,true)
for(let j=0;j<3;j++)mid(['液膜覆盖受热壁','消耗快于补给','孔内仍有液体'][j],58+j*400,546,351,49,17,ink,true);
end('模型分别追踪贴壁液膜和孔内其余液体，用润湿程度计算局部换热。')
notes(['为看清壁面过程，图中把加热壁转至上方，画面上下不表示重力方向。橙色箭头表示热流，蓝色为液态制冷剂。','模型从每孔液量中单列加热侧可用的液膜流量，沉积和夹带在两部分之间交换质量。汽化量来自焓平衡，避免重复扣除潜热。','这里的液膜是工程模型中的等效量，仍需局部观测验证。'],[ref+'第 8.1 至 8.3 节','02_方法/分相模型/liquid_film.py，液膜收支与覆盖系数'])
add(11,'第 41 孔的液膜净补给只能抵消约 31% 的汽化消耗','统一入口成膜比例的模型中，重点检查距入口 344 至 429 mm 的区段')
head('加热侧液膜流量（mg/s）',55,164,559);head('区段液膜收支（mg/s）',689,164,531)
let filmX=[],filmY=[];for(let i=0;i<d.xf.length;i++)if(d.xf[i]>279&&d.xf[i]<491){filmX.push(d.xf[i]);filmY.push(d.film41[i]*1e6)}
chart('scatter',43,224,589,332,[ser('第 41 孔液膜流量',filmX,filmY,teal),ser('区段起止值',[344.14416667,429.18583333],[12.23359415,.97910709],red,'circle',0)],'03_结果/分相模型/G4_film075/film.npz，balance_F[40]，kg/s 换算为 mg/s。review/budget.csv，第 41 孔。',{x:range(270,510,60),y:range(0,30,5)});mid('344 mm',183,346,143,36,15,red,true);mid('429 mm',382,439,133,36,15,red,true);mid('距入口距离（mm）',116,568,477,40,16,mut)
let budget=[['区段入口','12.23',ink],['净补给','+5.13',teal],['汽化消耗','−16.38',red],['区段出口','0.98',ink]];
for(let i=0;i<4;i++){let y=225+i*87;let [label,num,c]=budget[i];txt(label,689,y,210,55,19,c,true);txt(num,977,y,218,55,24,c,true,'right');if(i<3)seg(689,y+69,1198,y+69,i===2?ink:lt,i===2?2:1)}
end('这段流路内，净补给为 5.13 mg/s，液膜流量从 12.23 降至 0.98 mg/s。')
notes(['先看曲线上的两个橙点，再看右侧收支。净补给等于沉积 5.988 减去夹带 0.859，除以汽化消耗 16.384 得 31.3%。','入口膜量加上净补给再扣除汽化量，区段出口只剩约 0.98 mg/s。这里使用第 41 孔的截面记录，和上排测点高度插值结果略有差别。'],[root+'G4_film075/review/budget.csv，channel=41',root+'G4_film075/film.npz，balance_F、dx_mm'])
add(12,'入口成膜比例改变，第 41 孔的液膜更早耗尽','全板入口液量中有 60% 形成加热侧液膜。耦合指数 β 越大，上部孔的成膜比例越低。')
head('各孔入口液量中形成液膜的比例（%）',54,162,633);head('第 41 孔首次耗尽位置（mm）',688,162,554)
const bs=[mut,blue,teal];
chart('scatter',44,219,577,326,d.inlets.map((y,i)=>ser('β = '+i,idx,y,bs[i])),cou+'inlets.csv，previous、coupled、strong 的 f0 乘 100。',{x:range(0,48,8),y:range(0,100,20)});
for(let j=0;j<3;j++)lineKey(68+j*148,559,147,'β = '+j,bs[j]);txt('孔号',550,554,77,41,15,mut);
chart('bar',662,223,558,331,[bar('第 41 孔首次膜量归零位置',d.dep.map(v=>+v.first_zero_mm),mut,[[1,blue],[2,teal]])],cou+'review/depletion.csv，channel=41，first_zero_mm',{cat:['β = 0','β = 1','β = 2'],labels:'0',y:range(0,500,100)});
mid('β = 2 时，孔内仍有 40.57 mg/s 液体',649,556,594,44,16,red,true)
end('β 从 0 增至 2，首次耗尽位置从距入口 446 mm 前移至 370 mm。')
notes(['β 为 0 时各孔入口成膜比例均为 60%。当 β 增大，越富汽的上部通道分给加热面的液膜份额越小，全板加权成膜比例保持不变。','第 41 孔首次耗尽时仍有液体流过。耗尽位置是模型第一次给出膜流量为零的网格截面，不能当作实测干涸位置。'],[cou+'inlets.csv，f0、film_mg_s',cou+'review/depletion.csv，第 41 孔',cou+'review/scan11.csv，全板 film_share'])
add(13,'出口温差只差 0.12 K，升温位置却相差 207 mm','同一代表工况下，两版模型的集管分相系数均为 0.75。升温位置取上排外壁首次达到 30 ℃ 处。')
head('上排外壁温度（℃）',54,159,578);head('计算外壁温度场',751,159,461)
chart('scatter',46,218,650,332,[ser('原换热模型',d.x,d.c075,mut),ser('液膜耦合 β = 2',d.x,d.b2,teal),ser('30 ℃ 参照线',[0,700],[30,30],red,'none',2,'dashed'),ser('首次达到 30 ℃',[343.9884,551.3538],[30,30],red,'circle',0)],'03_结果/分相模型/G4_c075/profiles.csv、G4_coupled075/profiles.csv，strong 上排。six_cases/review/model_steps.csv，X30_mm。',{x:range(0,700,100),y:range(10,50,10)});
mid('344 mm',270,308,135,43,16,teal,true);mid('551 mm',500,394,144,42,16,mut,true);mid('距入口距离（mm）',121,550,524,48,16,mut);
for(let [i,a] of [d.baseField,d.strongField].entries()){let y=213+157*i;lineKey(745,y,495,i?'液膜耦合 β = 2，出口温差 23.58 K':'原换热模型，出口温差 23.70 K',i?teal:mut);field(a,742,y+45,471,99,i?'液膜耦合 β=2 外壁温度':'调整分相系数后原换热模型外壁温度')}
key(761,543,377);end('T14 上下温差分别为 0.09 K 和 10.84 K，中段测温能区分两种预测。')
notes(['看左图橙色交点。采用原换热模型时，上排外壁首次达到 30 ℃ 的位置为 551.35 mm。加入液膜耦合并取 β 为 2 后，位置提前至 343.99 mm。','两版在 T14 的上下温差分别为 0.09 和 10.84 K。使用中段测点才能区分这两种预测。30 ℃ 只用于一致地比较温升位置，产品限值另定。','本页的强耦合用于辨别机理，下页六工况沿用固定基线 β 为 1。'],[six+'review/model_steps.csv，base 和 strong',root+'G4_c075/field.npz、G4_coupled075/strong.npz，wall_C'])


add(14,'六组工况中，五组最高温测点的位置与预测一致','固定分相系数 0.75 和 β = 1，各组采用各自的估算边界。每组比较 11 个有效测点。')
head('各工况壁温均方根误差（K）',54,154,703);head('最高温测点位置',847,154,370)
let rank=[...d.six].sort((a,b)=>a.RMSE11-b.RMSE11)
chart('bar',46,210,737,387,[bar('均方根误差（K）',rank.map(a=>+a.RMSE11),teal,[[4,accent],[5,red]])],six+'baseline.csv，W 边界，RMSE11。',{cat:rank.map(a=>a.case),labels:'0.00',direction:'bar',y:range(0,60,10),gap:56});
txt('六组均预测出口上排最热',847,224,390,47,17,ink,true);txt('8595_595 与预测不符',847,304,390,48,17,red,true);txt('实测最高温在中段上排',847,355,390,44,17,ink);
txt('T14',847,429,193,73,32,red,true);txt('38.37 ℃',985,429,229,73,26,ink,true);
end('9090_595 的最高温测点位置与预测一致，但 11 点均方根误差达 46.84 K。')
notes(['W 边界把整窗总流量的一半分给被测板，功率采用末段表值的一半。实际分流和功率口径还要核实，且边界未与峰值时刻同步。','固定模型六次都选 T1 上排，即使总选出口上排也会得到同样的命中数。最高有效测点只代表 11 个有效点中的最大值。','66 点合并均方根误差为 20.20 K。两组 595 档偏差很大，下面分开讨论。'],[six+'baseline.csv，test=W，peak_obs、peak_pred、RMSE11',six+'review/groups.csv，all6',six+'README.md，各组独立边界'])
add(15,'440 和 510 档的四组预测都低估了中段上排温度','偏差取预测值减去实测值。零线下方表示预测偏冷。')
head('上排各站温度偏差（K）',54,155,700);
const four=[0,1,3,4];chart('bar',39,221,788,383,four.map((k,i)=>bar(d.six[k].case,d.upper[k].map(r=>+r.err_K),[blue,teal,'#71588B','#CE7327'][i])),six+'points.csv，test=W，四组 440 和 510 档上排 T14、T8、T1 的 err_K。',{cat:['T14  中段','T8','T1  出口附近'],legend:true,gap:80,y:range(-10,4,2),x:{line:ln(ink,2),tickLabelPosition:'low'}});
txt('T14 上排低估',879,242,351,47,18,mut);txt('6.80–8.58 K',877,292,363,65,28,red,true);txt('四组全部 44 个有效测点',879,403,373,47,17,mut);txt('RMSE  3.94 K',877,453,369,63,25,ink,true);
end('这四组的出口上排都是最热测点，仍需保留中段测温来检查升温起点。')
notes(['四组的 T14 上排偏差分别为 −6.80、−7.39、−6.96 和 −8.58 K。这一系统性低估在下游有所缓解。','3.94 K 是包括中下排在内的 44 点合并均方根误差。这里按各组边界重算，9090_510 的出口上下温差预测为 17.68 K。','下一轮可增加 T21 到 T14 之间的上排测点，以区分入口成膜和沿程补液两种解释。'],[six+'points.csv，W，valid11=1，上排 3 个测站',six+'review/groups.csv，440_510'])
add(16,'两组 595 档的偏差需要分别排查','8595_595 的上排温度沿程变化方向相反，9090_595 的估算吸热量与出口温度不符')
head('8595_595 上排壁温（℃）',55,162,550);head('9090_595 单板吸热量核算（W）',682,162,555)
const c595=d.upper[2];
chart('line',42,225,561,303,[ser('实测',undefined,c595.map(v=>+v.observed_C),blk,'circle',0),ser('预测',undefined,c595.map(v=>+v.pred_C),teal,'diamond',4)],six+'points.csv，8595_595，W，T14-4、T8-4、T1-4。',{cat:['T14','T8','T1'],y:range(10,60,10),legend:true});
chart('bar',658,225,559,303,[bar('吸热量（W）',[638.979194,687.7952013,936],blue,[[1,teal],[2,red]])],six+'thermo595/balance.csv，9090_595，W，Qsat_W、Q_at_maxTout_W、Q_W。',{cat:['达到饱和汽','出口达 33 ℃','原估算值'],labels:'0',y:range(0,1200,300)});
mid('从 T14 到 T1，实测降 17.02 K，预测升 19.50 K',35,541,588,66,16,ink,true);
mid('吸收 936 W 时出口约 92 ℃，记录上限为 33 ℃',646,541,606,66,16,ink,true);
end('前者先查入口相态和热源，后者先核实单板流量和实际吸热量。')
notes(['左图三排实测都沿程下降。8595_595 入口温度 19.0 ℃ 低于对应饱和温度 22.79 ℃，但边界采用入口干度 0.060，需核实温压位置与节流前焓。','右图在流量 15.50 kg/h、给定入口焓和平均出口压力下核算，混合出口达到记录上限 33 ℃ 约需 688 W。若 936 W 全部进入制冷剂，计算为 91.95 ℃。','这些是准稳态试算，功率表中 Q/2 与反算存在约两倍歧义。需先核实两板分流、入板热量、蓄热和采样时段，不能统一修改换热系数。'],[six+'thermo595/README.md，第 1 节',six+'thermo595/balance.csv，9090_595，W',six+'points.csv，8595_595，W'])
add(17,'从集管取液到上排热点，模型如何解释？','实验确认了上下温差。分相和液膜耗尽是模型提出的两种相互关联、仍待验证的机制。')
mid('入口集管分相',51,159,327,48,19,ink,true);mid('上部孔受热面缺液',404,159,377,48,19,ink,true);mid('外壁高温区向上游扩展',812,159,422,48,19,ink,true)
box(86,250,86,230,gas,ln(mut,2));box(87,359,84,120,liquid);for(let i=0;i<4;i++){let y=267+60*i;box(172,y,144,23,'#D3E7ED');box(172,y+21-i*5,144,2+i*5,liquid);arrow(185,y+8,290,y+8,ink,2,9)}
g(60,287);for(let j=0;j<6;j++)dot(102+j%3*24,397+Math.floor(j/3)*35,6,gas);
arrow(332,365,400,365,mut,3,12);filmSection(425,308,306,150,2);mid('局部干区',465,313,225,47,16,red,true);arrow(749,365,809,365,mut,3,12);
field(d.coupledField,830,259,378,167,'β=1 的外壁温度，模型预测');key(849,455,292);
mid('上部孔取液减少',50,535,323,55,17,teal,true);mid('补液赶不上汽化消耗',385,535,392,55,17,teal,true);mid('换热减弱，铝板向邻孔导热',794,535,441,55,17,teal,true);
end('现阶段可据此选择试验工况和测点，最低供液量还需结合极柱温度与压降验证。')
notes(['左侧示意集管分配干度如何改变逐孔供液。中间侧重加热面可用液体，示意图将加热壁置于上方以便观察。右图为 β 等于 1 的代表点外壁计算温度。','这条解释需要逐孔相流量和近壁润湿证据。铝板导热、热源覆盖和接触差异也能改变外壁温度。','冷板外壁和极柱之间还有接触热阻与瞬态温差，当前模型不能直接确定量产工况。'],[ref+'第 11.2 至 11.5 节',cou+'coupled.npz，wall_C'])
add(18,'翻转冷板后，热点会跟着空间上方移动吗？','保持孔号、测点和流向不变，将冷板与加热组件绕流向轴整体翻转，再回正复测')
for(let [j,h] of ['原姿态','翻转 180°','回正'].entries())mid(h,253+j*326,151,277,45,19,ink,true)
for(let r=0;r<2;r++){let y=219+r*180;txt(r?'假设二':'假设一',55,y+4,181,38,16,mut);txt(r?'固定在原孔侧':'跟随空间上方',54,y+47,204,50,19,ink,true);
for(let j=0;j<3;j++){let x=265+j*326,rev=j===1;plate(x,y,260,117,12,rev);let yy=y+((rev&&r)?85:10);box(x+147,yy,89,22,'#DC592A',none,'待检验的热点位置');mid(rev?'01':'48',x+28,y+4,59,33,15,ink,true);mid(rev?'48':'01',x+28,y+79,59,33,15,ink,true);g(x+276,y+20,69)}}
txt('橙色表示假设热点，01 和 48 为固定孔号。',265,527,934,42,15,mut);
end('恢复 T21 上排测温并同步记录单板边界，再做变流量试验和局部三维计算。')
notes(['同一块板按原姿态、翻转、回正成组复测。重力相对板坐标依次沿负 Z、正 Z、负 Z。图中仅画部分通道，橙色为假设情景。','若热点换到另一组孔且回正可复现，优先核查重力分相，同时排除外部管路与分流变化。若热点保持在原孔侧，优先排查接触和热源。','随后保持姿态做低、基准、高三档流量回扫。选择边界能匹配的工况开展局部三维计算，提取逐孔汽液流量与近壁液体分布，再冻结参数用新批次独立复核。'],[ref+'第 12.1 至 12.5 节',six+'README.md，测点与误差'])




await (await PresentationFile.exportPptx(p)).save('draft.pptx');console.log('exported',count);await fs.writeFile('sources.json',JSON.stringify(chartSources));if(process.env.RENDER==='1'){for(let [i,slide] of p.slides.items.entries()){let img=await p.export({slide,format:'png',scale:1});await fs.writeFile('s'+(i+1)+'.png',new Uint8Array(await img.arrayBuffer()))}}
