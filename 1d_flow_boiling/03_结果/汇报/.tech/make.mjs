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
function filmSection(x,y,w,h,j){let thick=[.22,.1,0][j];box(x,y,w,h,gas,ln('#7899AC',2),'单孔内腔');box(x,y-14,w,14,j===2?accent:alloy,none,'受热壁');box(x,y+h,w,14,alloy,none,'背侧铝壁')
for(let i=1;i<5;i++)arrow(x+i*w/5,y-55,x+i*w/5,y-17,red,3.5,11)
if(j!==2)poly([[x,y],[x+w,y],[x+w,y+h*thick*.72],[x+w*.6,y+h*thick],[x+w*.25,y+h*thick*.88],[x,y+h*thick*1.1]],liquid)
else{poly([[x,y],[x+w*.18,y],[x+w*.1,y+6],[x,y+9]],liquid);poly([[x+w*.91,y],[x+w,y],[x+w,y+6]],liquid)}
poly([[x,y+h*.77],[x+w*.27,y+h*.8],[x+w*.58,y+h*.74],[x+w*.83,y+h*.8],[x+w,y+h*.77],[x+w,y+h],[x,y+h]],liquid)
for(let i=0;i<4;i++)dot(x+w*(.15+.19*i),y+h*(.61+(i%2)*.07),4+i%3,liquid);
}

add(1);txt('R134a 直冷口琴管    一维两相流与液膜模型',64,56,660,48,18,teal,true);txt('口琴管冷板的重力影响与局部热点风险',60,110,1180,95,39,ink,true,'left','Title');notes(['快充时，整板吸热量相近的两块冷板，极柱附近的最高温度也可能不同。今天从组件 2 的三排壁温出发，讨论分流和局部润湿能解释哪些现象。','封面为代表工况计算的外壁温度场，通道沿水平方向延伸。实测只覆盖离散位置。'],['《口琴管重力影响研究逻辑链》第 1、6 节','03_结果/分相模型/results/G4.npz，Twall_C，原 G4 代表点。']);
field(d.G4,168,252,1048,300,'代表工况 G4 的计算外壁温度场，上部出口侧最热')
box(62,252,97,300,alloy,none,'口琴管截面');for(let j=0;j<48;j++)box(72,254+j*6.17,77,4,ink,none,'截面孔 '+(48-j));
mid('截面',52,564,115,47,17,mut);txt('代表工况的计算外壁温度场',169,565,490,43,17,mut);key(785,576,370);
add(2,'出口附近，实测上排比下排高 24.31 K','组件 2 的外壁测温结果（℃）。工况 9090_510，制冷剂从 T27 流向 T1。')
let st=['T27','T21','T14','T8','T1'];let loc=[182,467,613,759,1039];
for(let i=0;i<5;i++)mid(st[i],loc[i]-66,164,132,43,19,i===4?red:ink,true);

for(let j=0;j<3;j++){let y=263+j*113;txt(['上排','中排','下排'][j],54,y-20,90,44,18,ink,true);seg(148,y,1100,y,'#DDE8EC',3);for(let i=0;i<5;i++){let v=d.obs[j][i],x=loc[i];dot(x,y,49,v===null?'#EDF2F4':v>40?'#C13A1F':v>=33?'#F5AB65':v>24?'#FEE5B0':v<20?'#A5D7E8':'#CEEBEF');mid(v==null?'缺测':v.toFixed(2),x-52,y-23,104,46,v==null?15:18,v==null?mut:v>40?white:ink,true)}}
seg(1112,263,1130,263,red,3);seg(1130,263,1130,347,red,3);seg(1130,410,1130,489,red,3);seg(1112,489,1130,489,red,3);mid('24.31 K',1072,351,172,52,22,red,true);arrow(178,578,1041,578,teal,3,15);
end('若只测出口中排，读数会比上排低 13.28 K。')
notes(['每一列对应一个测站。先看出口附近的 T1，三个实测值分别为 43.38、30.10 和 19.07 ℃。各圆点表示单独读数，颜色辅助辨认高低。','T27 三排零值和 T21 上排均按缺测处理。图中站间距为示意，T21 上排缺测使我们无法确定温升起点。'],['01_背景/分相模型/six_cases/observations.csv，9090_510 三排数据',six+'README.md，测点与误差'])
add(3,'六组实验在中段已出现约 14 K 的上下温差','每组取同一测站的上排温度减去下排温度，出口附近的温差分布更分散')
head('各测站实测上下温差（K）',55,157,520);
chart('line',46,215,817,383,d.six.map((v,i)=>ser(v.case,undefined,d.diff[i],colors[i],['circle','diamond','triangle','square','circle','diamond'][i],3)),six+'review/station_changes.csv，第 2 至 7 行',{cat:['T14  中段','T8','T1  出口附近'],legend:true,y:range(0,28,7)});
txt('T14 中段',911,232,295,44,18,mut);txt('13.36–14.87 K',910,278,327,60,25,ink,true);
txt('T1 出口附近',911,393,300,44,18,mut);txt('1.57–24.31 K',910,439,325,60,25,red,true);
end('8595_595 的中段上排达到 38.37 ℃，比出口上排高 17.02 K。')
notes(['六组数据在三个完整测站都呈现上排高于中排、中排高于下排。折线仅连接同一工况的测站读数，横轴按站排列。','8595_595 在 T14 上排测得 38.37 ℃，到了 T1 只剩 21.35 ℃。六组没有成对翻转试验，因此还无法量化重力贡献。'],[six+'review/station_changes.csv，T14_gap_K、T8_gap_K、T1_gap_K','01_背景/分相模型/six_cases/observations.csv，8595_595'])

add(4,'模型要从单板边界算出每个测点的壁温','分相模型只计算组件 2。48 条通道各分 80 段，制冷剂沿程流动，铝板沿两个方向导热。')
cap('代表工况输入',55,166,297);cap('单板流路与局部加热',389,166,525);cap('联立求解',978,166,220)
for(let [j,v] of ['流量  28.55 kg/h','入口绝压  480 kPa','入口干度  0.139','入板热量  1056.8 W'].entries())def(v,55,246+76*j,290,ink,17)
plate(394,267,470,236);arrow(314,376,385,376,teal,5,15);arrow(875,376,951,376,teal,5,15)
for(let i=0;i<5;i++)arrow(480+i*72,220,480+i*72,259,red,4,10)
for(let Y of [314,386,451])arrow(520,Y,739,Y,ink,4,13)
g(902,235,78);label('48',435,270,58);label('01',435,462,58);
caption('单孔 1.60 mm × 0.95 mm，流长 671.28 mm',354,524,551)
for(let [j,v] of ['各孔质量流量','各段压力与焓','局部吸热量','外壁温度场'].entries())def(v,977,246+j*76,249,j===3?teal:ink,18)
end('将温度场插值到测点位置，逐点比较上、中、下三排壁温。')
notes([refCase,'两块并联冷板暂按均分流量估算。图中红箭头表示单侧热输入，受热长 612.30 mm，重力沿孔列向下。48 号孔在上，01 号孔在下。','求解器迭代各孔流量、面压力和单元吸热量，由焓压求相态。铝板沿流向及跨孔导热。最后比较的是外壁温度，极柱温度需另计接触热阻。'],[W3+'，Case、grid、evaluate、solve_plate',root+'results/inputs.json，代表工况'])
add(5,'48 条并联通道的流量由压降平衡决定','各条完整路径共用进出口。集管沿高度产生压力差，每个孔能利用的压差也会变化。')
cap('从入口到出口的两条代表路径',54,158);cap('同时满足总流量与压力约束',666,158,558)
for(let X of [143,522]){seg(X,275,X,480,'#A4BDCA',13);dot(X,377,11,ink)}
for(let [j,y] of [275,343,411,480].entries()){let c=j===0?red:j===3?teal:'#A4BDCA';seg(143,y,522,y,c,6);arrow(379,y,463,y,c,5,14);if(j===0||j===3){seg(143,y,143,j?391:363,c,6);seg(522,y,522,j?391:363,c,6);label(j?'下部路径':'上部路径',185,y-52,224,c)}}
arrow(54,377,127,377,ink,4,12);arrow(534,377,601,377,ink,4,12);g(70,225,83)
label('分配集管',60,504,163);label('通道',239,504,190);label('汇流集管',445,504,168)
caption('三段均计入沿程或局部压力变化',56,557,550);
eq("\\sum_{j=1}^{48}\\dot m_j=\\dot M",646,201,578,117,24);
def('j 为孔号，ṁⱼ 为单孔流量，Ṁ 为单板总流量',655,326,589)
eq("\\Delta p_{D,j}+\\Delta p_{\\mathrm{ch},j}+\\Delta p_{C,j}=\\Delta p",622,368,621,81,22)
def('D、ch、C 分别表示分配集管、通道和汇流集管',645,454,599)
def('Δp 为公共节点间压降，各项均沿流向取值',645,504,593)
end('求解器逐孔调整流量，直到各条路径推算出的汇流节点压力一致。')
notes(['将每条通道与它所在的两段集管拼成完整路径。相同的是公共节点之间的总压降，各孔本体压降可以不同。','每次由摩擦、加速和局部损失更新压力，再用公共压力偏差调整流量并保持总量。图中仅画四个支路。','质量流量单位为 kg/s，压力单位为 Pa。单板接管的公共损失另行计入总压降。'],[W3+'，header、evaluate、solve',method+'，第 4、7、12 节'])
add(6,'汽相占了多少质量，又占了多少体积？','第 41 孔距入口 348.4 mm 处的计算示例。汽相密度低，体积占比远高于质量流量占比。')
cap('同一截面的两种相分数',56,161);cap('由局部压力和比焓确定相态',651,161,600)
for(let [i,v] of [d.probe[1].x_eq,d.probe[1].alpha].entries()){
 let y=277+i*149;def(i?'汽相体积分数  α':'汽相质量流量占比  x',60,y-52,422,ink,18)
 box(60,y,497,65,liquid,none,'液相占比');box(60,y,497*v,65,'#D4EAF2',none,'汽相占比');label('汽相  '+(v*100).toFixed(1)+'%',61,y+13,497*v,ink,18)
 if(!i)label('液相 29.8%',414,y+13,139,white,15);else{seg(545,y+68,545,y+89,blue);txt('液相 4.7%',413,y+84,148,41,16,blue,true,'right')}
}
eq("x=\\frac{h-h_l}{h_v-h_l}",628,207,596,97,25)
def('两相区内，h 为比焓，下标 l、v 指当地饱和液和饱和汽',626,311,613,mut,15.5)
eq("\\alpha=\\frac{x\\rho_l}{x\\rho_l+(1-x)S\\rho_v}",610,368,625,108,24)
def('ρ 为相密度，S 为汽速与液速之比',651,481,577)
eq("S=\\sqrt{1+x(\\rho_l/\\rho_v-1)}",631,514,580,82,22)
end('液相质量流量由干度 x 决定。汽相体积分数 α 用于计算密度和截面分层。')
notes(['本例采用代表工况、分相系数 0.75、入口成膜指数 β=1。左图按两个分母分别给出质量流量占比和体积占比。','平衡干度用当地饱和液焓和饱和汽焓归一化。仅把质量占比限制在 0 至 1，温度和物性继续用实际焓压求出。','密度用 kg/m³，比焓用 J/kg。S 是汽速除以液速，按 Chisholm 关系计算。过冷或过热时按单相处理。'],[probeSrc,km+'，state',W3+'，local、ratio'])
add(7,'集管按高度分配汽液，再校正入口汽相总量','模型假设上部孔更容易取到汽相。高度偏置的强弱由重力漂移速度和入口流速共同决定。')
cap('竖直入口集管',54,160,443);cap('先估算各孔取相偏置',575,160,641)
box(155,240,108,289,gas,ln(mut,2));box(156,396,106,132,liquid);
for(let j=0;j<6;j++){let y=251+50*j;box(263,y,176,22,sky);box(263,y+20-3*j,176,2+3*j,liquid);arrow(280,y+9,415,y+9,ink,2,10);dot(173+29*(j%3),270+38*j,5+2*(j%3),j<4?liquid:gas)}
g(62,259,96);arrow(115,527,115,247,mut,3,11);label('z',71,200,83,mut)
def('偏汽',443,243,119,mut);def('偏液',443,494,119,blue);caption('将各孔估算值限制在 0.02 至 0.98',45,549,469);
eq("\\alpha_j^*=\\alpha_0\\left[1+\\gamma\\left(\\frac{2z_j}{H}-1\\right)\\right]",551,213,681,100,22.5)
def('α₀ 为入口空泡份额，zⱼ 为孔中心高度，H 为集管高度',571,316,662)
def('γ 为分相强度，α* 为限幅前的汽相体积分数估计',571,357,662)
cap('由体积分数反求干度，再按汽相守恒校正',575,419,678)
eq("\\sum_{j=1}^{48}\\dot m_j x_{f,j}=\\dot M x_{\\mathrm{in}}",555,457,673,110,23)
def('下标 f, j 指各孔分配干度，in 指单板入口干度',571,569,663)
end('高度偏置是待验证的工程假设。校正保证重新分配时不增加入口汽相流量。')
notes(['先对 α* 限幅到 0.02 至 0.98，再用随干度变化的滑移关系反求各孔试分配干度。γ 的表达式和重力项见备查。','ṁⱼ 和 Ṁ 分别为各孔与全板的质量流量。xᶠ 是参考入口压力下的分配干度，xᵢₙ 是单板入口干度。通过统一比例系数校正，超过 1 的孔限幅后重新求解。','用分配干度计算入口焓。孔口局部压力变化后再求实际干度，二者可能有小幅差异。'],[W3+'，split_shape、split、header',method+'，式（26）至（30）'])
add(8,'开启集管分相后，上半板分到的液量减少','两组均开启集管静压和孔内分层，仅 G4 开启集管分相。1 号孔在底部，48 号孔在顶部。')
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
end('计算与实验边界不同。中段相差 13.72 K，下一步检查加热面的供液。')
notes([warn,'分相系数从 1 降至 0.75，出口温差缩小，但上排首次达到 30 ℃ 的位置反而从 491 mm 推迟至 551 mm。T14 上排仍比实测低 13.72 K。','若仍以整个截面剩余液体判断润湿，就可能忽略加热面局部缺液。'],[root+'G4_c075/diagnosis/by_position.csv，T14、T8、T1 上排',root+'G4_c075/profiles.csv 和 results/curves.csv',six+'review/model_steps.csv，前两行'])

add(10,'制冷剂沿程吸热，孔内还剩多少液体？','将一条孔道分成 80 段。每段用实际吸热量更新比焓，再由当地压力和比焓求干度。')
cap('第 i 段的能量收支',55,164);cap('单段焓升',675,164)
label('壁面传入热量 Qᵢ',123,226,405,red,18)
for(let a=0;a<5;a++)arrow(183+a*72,276,183+a*72,323,red,4,13)
box(132,330,390,144,gas,ln(mut,2));box(132,319,390,13,alloy);box(132,473,390,13,alloy)
poly([[133,384],[231,401],[329,414],[437,429],[521,448],[521,473],[133,473]],liquid);
for(let j=0;j<8;j++)dot(176+39*j,427+j*4,5+j/3,gas);
arrow(52,408,129,408,teal,5,14);arrow(523,408,604,408,teal,5,14)
label('入口',42,355,95);label('出口',518,355,98)
eq("h_i",41,425,91,50,21);eq("h_{i+1}",520,425,100,50,21)
label('汽相',204,340,216,ink,16);caption('蓝色表示液相，浅色表示汽相',49,533,556)
eq("h_{i+1}=h_i+\\frac{Q_i}{\\dot m}",635,216,591,99,25)
def('h 为比焓，Qᵢ 为吸热功率，ṁ 为该孔质量流量',655,321,588)
cap('由干度换算剩余液量',675,398)
eq("L=\\dot m(1-x)",650,445,559,74,25)
def('L 为截面液相质量流量，x 为当地质量干度',655,528,570)
end('压降也会引起闪蒸。焓平衡已计入汽化潜热，计算液膜时无需再扣一次。')
notes(['对每个网格段，制冷剂吸收 Q 瓦的热量，除以该孔流量得到比焓增量，单位为 J/kg。图中汽液界面仅示意液量变化。','压力变化会改变饱和液焓和汽焓。同样的吸热量可对应不同汽化量。先求两端的液相流量，其差值再进入液膜收支。','该段实际吸热量要与铝板导热联立求解，下一页解释怎么求。'],[W3+'，evaluate 中 h0、hf 和 xf',km+'，state',liq+'，march'])
add(11,'外壁温度由通道换热和铝板导热共同决定','加热面输入的热量一部分进入制冷剂，另一部分沿铝板传到邻近区域。')
cap('一个通道单元的传热路径',54,157);cap('外壁到制冷剂的串联热阻',655,157,601)
label('外部加热',185,219,271,red,18)
for(let X of [236,317,398])arrow(X,263,X,309,red,4,12)
box(66,316,496,53,alloy,ln('#7A95A4',1.5));for(let X of [66,188,428,546])box(X,368,16,131,alloy)
box(204,369,224,130,gas);box(204,461,224,38,liquid);box(66,499,496,15,alloy)
seg(204,314,428,314,red,5);arrow(290,341,100,341,ink,4,12);arrow(343,341,532,341,ink,4,12);arrow(317,333,317,409,red,5,14)
label('邻孔',85,400,102,mut,16);label('邻孔',445,400,100,mut,16);label('制冷剂',220,412,191,teal,17)
caption('橙色为传入热量，深蓝色为板内导热',36,547,550)
eq("R=\\frac{1}{H_{\\mathrm{eff}}A_{\\mathrm{eff}}}+\\frac{t_c}{k_s A_p}",613,204,608,109,23)
def('H 和 A 分别为有效换热系数和含肋片贡献的换热面积',637,318,607,mut,15.5)
def('t 为盖板厚度，k 为铝导热系数，A 的下标 p 指投影',637,358,607,mut,15.5)
cap('壁温与流体温度的关系',655,424)

eq("Q=\\frac{T_w-T_f}{R}",623,465,599,91,23)
def('Q 为单元吸热功率，T 的下标 w 和 f 指外壁与流体',637,569,606,mut,15.5)
end('当局部换热减弱时，热阻增大，邻孔分担的热量也随之改变。')
notes(['R 的单位是 K/W。下标 eff 表示有效值，c 表示盖板，s 表示铝材，p 表示投影，w 和 f 分别表示外壁、流体。面积用 m²，板厚用 m。','沿通道和跨孔两个方向装配导热矩阵，同时求解全部外壁节点温度。铝肋按肋效率折算有效换热面积，最外侧两孔各只有一侧肋。','热阻由通道润湿状态决定。下一步把孔内总液量和受热面可用的液量分开。'],[W3+'，grid、wall_source、solve_plate',method+'，式（54）至（58）'])
add(12,'每个孔分到的液体，有多少能在加热面成膜？','模型固定全板入口成膜比例为 60%，用耦合指数 β 改变各孔的成膜比例。')
cap('第 41 孔入口液量分配',55,155);cap('入口成膜假设',660,155)
for(let i=0;i<3;i++){let v=d.inlet41[i],y=252+107*i,f=+v.f0;label('β = '+i,46,y,92,ink,16);box(150,y,409,47,'#DCEBF0');box(150,y,409*f,47,teal);label((100*f).toFixed(1)+'%',155+409*f,y+3,99,ink,15.5)}
lineKey(151,194,169,'贴壁液膜',teal);lineKey(339,194,223,'其余液体','#B1CDD9');
caption('单孔入口总液量约 106 mg/s',44,542,550)
eq("\\frac{f_j}{1-f_j}=A\\left(\\frac{1-x_{f,j}}{x_{f,j}}\\right)^\\beta",598,198,638,121,24)
def('fⱼ 为成膜比例，x 的下标 f,j 指该孔分配干度',626,325,600)
def('A 由全板 60% 的约束反求，β 控制液汽比的影响',626,366,600)
eq("F_{j,0}=f_j L_{j,0}",618,425,598,76,24)
def('F 为贴壁液膜流量，L 为孔内总液相流量',626,511,596)
def('j 为孔号，下标 0 表示孔入口',626,552,596)
end('β 从 0 增至 2，第 41 孔的入口膜流量从 63.77 降至 18.07 mg/s。')
notes(['这里的液膜用质量流量表示，单位 mg/s。入口分配干度 x 的下标 f,j 指集管参考压力下第 j 孔取到的干度。入口 L 则用当地孔口压力重新求出。','按所有孔的液量加权，入口膜流量之和始终等于总液量的 60%。β=0 时每孔成膜比例都为 60%，β 增大后液汽比低的上部孔成膜比例下降。','分相系数决定孔与孔之间取得多少液体，β 决定每孔已有液体怎样分给加热面。这两项都还需要局部数据验证。'],[cou+'inlets.csv，channel=41，previous、coupled、strong',liq+'，inlet_fractions',cou+'review/scan11.csv，film_share'])
add(13,'当补液赶不上汽化，壁面液膜如何耗尽？','F 表示沿受热壁流动的液体质量流量。液滴沉积补充液膜，夹带和汽化消耗液膜。')
cap('受热面附近的液体交换',55,153);cap('沿程液膜收支',656,153)
filmSection(65,313,489,201,1);label('受热壁',124,205,357,red,17)
for(let [X,t,col,rev] of [[145,'沉积',teal,true],[308,'夹带',ink,false],[465,'汽化',red,false]]){arrow(X,rev?416:344,X,rev?344:410,col,4,12);label(t,X-88,354,80,col,16)}
caption('沿程坐标 s 从入口指向出口',49,540,538)
eq("\\frac{dF}{ds}=\\frac{bL-F}{\\ell}-V_F",605,203,621,111,25)
def('右侧两项依次为单位长度的净补给与液膜汽化量',633,324,590)
def('L 为总液相流量，b 为平衡膜份额，ℓ 为交换长度',633,370,590)
def('本组取 b = 0.60、ℓ = 0.25 m',633,416,590,teal)
eq("0\\le F\\le L",644,471,529,70,24)
def('膜流量降至零后，汽化所需液体由其余液体提供',633,549,590)
end('第 41 孔距入口 344 至 429 mm 这一段，净补给仅能抵消约 31% 的汽化消耗。')
notes(['这里的 L 是截面总液相流量，单位 kg/s。净补给和汽化量都按单位长度计，单位 kg/(s·m)，受热面位于图的上方。','膜量接近平衡值 bL 时净补给趋于零。程序分两个半步积分，取中点膜量算换热。蒸发量由相邻截面液量差给定，膜耗尽后可继续补液。','31% 取自统一入口成膜情景。该段 5.13 mg/s 的净补给对应 16.38 mg/s 汽化消耗，分项核算见备查。'],[liq+'，march',root+'G4_film075/review/budget.csv，channel=41'])

add(14,'总液量接近，为什么外壁温度相差近 10 ℃？','同一代表工况的第 41 孔，距入口 348.4 mm。三种成膜假设下，孔内总液量均为 43 mg/s 左右。')
eq("\\eta=(1-d_s)\\min\\left(1,\\frac{F}{0.10\\,\\dot m}\\right)",44,142,555,101,22)
eq("H_{\\mathrm{eff}}=H_v+\\eta(H_{\\mathrm{wet}}-H_v)",622,147,604,92,23)
def('η 为有效润湿权重，dₛ 为分层削弱系数',65,253,563,mut,15.5)
def('F 为膜流量，ṁ 为该孔总流量，0.10 为覆盖阈值',65,291,564,mut,15.5)
def('H 为换热系数，v 和 wet 分别表示汽相与湿区',653,253,585,mut,15.5)
def('膜流量降为零时，局部换热退化至汽相水平',653,291,585,mut,15.5)
for(let [j,keyName,ttl,lim,step,form] of [[0,'film_mg_s','加热侧膜流量（mg/s）',15,5,'0.00'],[1,'htc_W_m2K','有效换热系数（W/(m²·K)）',2000,500,'0'],[2,'wall_C','外壁温度（℃）',40,10,'0.00']]){
let x=45+j*399;label(ttl,x,357,385,ink,16.5)
chart('bar',x,408,382,208,[bar(ttl,d.probe.map(r=>r[keyName]),mut,[[1,blue],[2,j===2?red:teal]])],probeSrc+keyName,{cat:['β = 0','β = 1','β = 2'],labels:form,y:range(0,lim,step),gap:72})}
end('仅改变入口成膜指数 β，预测壁温就从 20.84 升到 30.81 ℃，说明模型对润湿假设敏感。')
notes(['先看第一幅。膜流量从 11.60 降到 1.01 mg/s，同一单元的总液量却只有不到 1.1 mg/s 的变化。对应润湿权重分别为 45.95%、19.06% 和 4.01%。','以 β=1 为例，每秒通过约 144 mg 制冷剂，其中液体约 43 mg，贴壁液膜约 4.82 mg。膜量因子约 0.335，分层再削弱约 43%，有效润湿权重约 0.191。','第二幅给出两相区换热系数。液膜模型替代旧版干度衰减。第三幅温度来自铝板导热联算，位置是第 41 孔单元中心，与 T14 上排实测位置略有差别。三个情景均为预测。'],[probeSrc,W3+'，evaluate、solve_plate',liq+'，coverage'])
add(15,'出口温差只差 0.12 K，升温位置却相差 207 mm','同一代表工况下，两版模型的集管分相系数均为 0.75。升温位置取上排外壁首次达到 30 ℃ 处。')
head('上排外壁温度（℃）',54,159,578);head('计算外壁温度场',751,159,461)
chart('scatter',46,218,650,332,[ser('原换热模型',d.x,d.c075,mut),ser('液膜耦合 β = 2',d.x,d.b2,teal),ser('30 ℃ 参照线',[0,700],[30,30],red,'none',2,'dashed'),ser('首次达到 30 ℃',[343.9884,551.3538],[30,30],red,'circle',0)],'03_结果/分相模型/G4_c075/profiles.csv、G4_coupled075/profiles.csv，strong 上排。six_cases/review/model_steps.csv，X30_mm。',{x:range(0,700,100),y:range(10,50,10)});
mid('344 mm',270,308,135,43,16,teal,true);mid('551 mm',500,394,144,42,16,mut,true);mid('距入口距离（mm）',121,550,524,48,16,mut);
for(let [i,a] of [d.baseField,d.strongField].entries()){let y=213+157*i;lineKey(745,y,495,i?'液膜耦合 β = 2，出口温差 23.58 K':'原换热模型，出口温差 23.70 K',i?teal:mut);field(a,742,y+45,471,99,i?'液膜耦合 β=2 外壁温度':'调整分相系数后原换热模型外壁温度')}
key(761,543,377);end('引入液膜收支使温升位置前移 123 mm，再将 β 从 0 调到 2 又前移 84 mm。')
notes(['看左图橙色交点。采用原换热模型时，上排外壁首次达到 30 ℃ 的位置为 551.35 mm。加入液膜耦合并取 β 为 2 后，位置提前至 343.99 mm。','两版在 T14 的上下温差分别为 0.09 和 10.84 K。使用中段测点才能区分这两种预测。30 ℃ 只用于一致地比较温升位置，产品限值另定。','本页的强耦合用于辨别机理，下页六工况沿用固定基线 β 为 1。'],[six+'review/model_steps.csv，base 和 strong',root+'G4_c075/field.npz、G4_coupled075/strong.npz，wall_C'])


add(16,'六组对标中，四组中段偏冷，两组误差明显增大','固定分相系数 0.75 和 β = 1，各组采用各自的估算边界。每组比较 11 个有效测点。')
head('各工况壁温均方根误差（K）',54,154,703);head('分组均方根误差',847,154,370)
let rank=[...d.six].sort((a,b)=>a.RMSE11-b.RMSE11)
chart('bar',46,210,737,387,[bar('均方根误差（K）',rank.map(a=>+a.RMSE11),teal,[[4,accent],[5,red]])],six+'baseline.csv，W 边界，RMSE11。',{cat:rank.map(a=>a.case),labels:'0.00',direction:'bar',y:range(0,60,10),gap:56});
def('440 和 510 档，44 个有效点',848,221,380,mut,16);txt('3.94 K',845,265,370,59,28,teal,true);def('T14 上排低估 6.80 至 8.58 K',848,340,385,ink,16)
def('595 档，22 个有效点',848,429,373,mut,16);txt('34.55 K',845,475,370,59,28,red,true)
end('模型与“总选出口上排”都命中五组，且都漏掉了 8595_595 的中段热点。')
notes(['W 边界把整窗总流量的一半分给被测板，功率采用末段表值的一半。实际分流和功率口径还要核实，且边界未与峰值时刻同步。','固定模型六次都选 T1 上排，即使总选出口上排也会得到同样的命中数。最高有效测点只代表 11 个有效点中的最大值。','选择 β=1 是为了沿用统一基线，β=2 用于机制敏感性分析。66 点合并均方根误差为 20.20 K。两组 595 档偏差很大，下面分开讨论。'],[six+'baseline.csv，test=W，peak_obs、peak_pred、RMSE11',six+'review/groups.csv，all6',six+'README.md，各组独立边界'])
add(17,'两组 595 档的偏差需要分别排查','8595_595 的上排温度沿程变化方向相反，9090_595 的估算吸热量与出口温度不符')
head('8595_595 上排壁温（℃）',55,162,550);head('9090_595 单板吸热量核算（W）',682,162,555)
const c595=d.upper[2];
chart('line',42,225,561,303,[ser('实测',undefined,c595.map(v=>+v.observed_C),blk,'circle',0),ser('预测',undefined,c595.map(v=>+v.pred_C),teal,'diamond',4)],six+'points.csv，8595_595，W，T14-4、T8-4、T1-4。',{cat:['T14','T8','T1'],y:range(10,60,10),legend:true});
chart('bar',658,225,559,303,[bar('吸热量（W）',[638.979194,687.7952013,936],blue,[[1,teal],[2,red]])],six+'thermo595/balance.csv，9090_595，W，Qsat_W、Q_at_maxTout_W、Q_W。',{cat:['达到饱和汽','出口达 33 ℃','原估算值'],labels:'0',y:range(0,1200,300)});
mid('从 T14 到 T1，实测降 17.02 K，预测升 19.50 K',35,541,588,66,16,ink,true);
mid('吸收 936 W 时出口约 92 ℃，记录上限为 33 ℃',646,541,606,66,16,ink,true);
end('前者先查入口相态和热源，后者先核实单板流量和实际吸热量。')
notes(['左图三排实测都沿程下降。8595_595 入口温度 19.0 ℃ 低于对应饱和温度 22.79 ℃，但边界采用入口干度 0.060，需核实温压位置与节流前焓。','右图在流量 15.50 kg/h、给定入口焓和平均出口压力下核算，混合出口达到记录上限 33 ℃ 约需 688 W。若 936 W 全部进入制冷剂，计算为 91.95 ℃。','这些是准稳态试算，功率表中 Q/2 与反算存在约两倍歧义。需先核实两板分流、入板热量、蓄热和采样时段，不能统一修改换热系数。'],[six+'thermo595/README.md，第 1 节',six+'thermo595/balance.csv，9090_595，W',six+'points.csv，8595_595，W'])
add(18,'翻转冷板后，热点会跟着空间上方移动吗？','保持孔号、测点和流向不变，将冷板与加热组件绕流向轴整体翻转，再回正复测')
for(let [j,h] of ['原姿态','翻转 180°','回正'].entries())mid(h,253+j*326,151,277,45,19,ink,true)
for(let r=0;r<2;r++){let y=219+r*180;txt(r?'假设二':'假设一',55,y+4,181,38,16,mut);txt(r?'固定在原孔侧':'跟随空间上方',54,y+47,204,50,19,ink,true);
for(let j=0;j<3;j++){let x=265+j*326,rev=j===1;plate(x,y,260,117,12,rev);let yy=y+((rev&&r)?85:10);box(x+147,yy,89,22,'#DC592A',none,'待检验的热点位置');mid(rev?'01':'48',x+28,y+4,59,33,15,ink,true);mid(rev?'48':'01',x+28,y+79,59,33,15,ink,true);g(x+276,y+20,69)}}
txt('橙色表示假设热点。若回正后温差无法复现，先排查边界漂移。',265,527,934,42,15,mut);
end('先恢复 T21 上排测温，同步记录单板流量、入口焓、入板功率和差压。')
notes(['同一块板按原姿态、翻转、回正成组复测。重力相对板坐标依次沿负 Z、正 Z、负 Z。图中仅画部分通道，橙色为假设情景。','若热点换到另一组孔且回正可复现，优先核查重力分相，同时排除外部管路与分流变化。若热点保持在原孔侧，优先排查接触和热源。','随后保持姿态做低、基准、高三档流量回扫。选择边界能匹配的工况开展局部三维计算，提取逐孔汽液流量与近壁液体分布，再冻结参数用新批次独立复核。'],[ref+'第 12.1 至 12.5 节',six+'README.md，测点与误差'])





add(19,'备查 1    五组数值对照如何区分三种重力作用？','五组均采用原换热模型，分相开启时系数取 1。G0 为零重力参照。')
head('各组启用的机制',56,162,470);head('出口上下温差（K）',606,162,570);
for(let [j,v] of ['组别','静压','分相','分层'].entries())mid(v,47+124*j,221,114,47,17,mut,true);
for(let [i,v] of ['000','100','110','101','111'].entries()){let y=286+61*i;mid('G'+i,47,y,114,47,18,(i===2||i===4)?red:ink,true);for(let j=0;j<3;j++)mid(v[j]==='1'?'开启':'关闭',171+124*j,y,114,47,16,v[j]==='1'?teal:'#708695',v[j]==='1')}
chart('bar',576,278,655,337,[bar('出口上下温差（K）',[...d.gaps].reverse(),blue,[[2,red],[0,red]])],mec+'groups.csv，旧 T27 对应新 T1',{cat:['G4','G3','G2','G1','G0'],y:range(-10,50,10),direction:'bar',labels:'0.00'});
end('保持静压和孔内分层不变，开启集管分相后，出口温差增加 35.19 K。')
notes([rep,'G1 仅开启静压，G2 在此基础上开启集管分相，G3 则加入孔内分层，G4 三者均开启。G3 与 G4 的差值隔离出本组假设下的分相效应。','35.19 K 是数值对照的差值。实际重力贡献仍需配对试验。'],[mec+'groups.csv 和 contrasts.csv，原分相系数为 1，旧 T27 对应现 T1'])

add(20,'备查 2    重力和入口流速怎样决定分相强度？','竖直集管内，重力既改变静压，也影响汽液相对运动。沿水平孔道的重力投影为零。')
cap('静压随高度变化',56,158,490);cap('用漂移速度估计取相偏置',620,158,600)
box(92,240,99,252,gas,ln(mut,2));g(60,270,110)
for(let i=0;i<5;i++){box(191,255+i*51,92,16,'#D5E6EE');box(100,252+i*51,16+14*i,20,blue)}
label('静压较低',299,235,207,mut,16);label('静压较高',299,441,207,mut,16)
eq("dp_g=-\\rho_m g\\,dz",275,313,286,85,22)
def('ρₘ 为混合密度，z 向上为正',63,521,513);def('g 为重力加速度，p 的下标 g 指静压项',63,563,540)
eq("\\gamma=C_{\\mathrm{seg}}\\frac{v_d}{J+v_d}",594,202,650,95,23)
def('γ 为分相强度，C 为分相系数，J 为入口体积通量',603,301,631)
eq("v_d=1.41\\left[\\frac{\\sigma g(\\rho_l-\\rho_v)}{\\rho_l^2}\\right]^{1/4}",599,365,628,110,22)
def('下标 d 表示漂移速度，σ 为表面张力',603,487,630)
def('ρ 为密度，下标 l、v 分别表示液相、汽相',603,530,635)
end('同一入口状态下，体积通量增大时，模型给出的高度偏置减弱。')
notes(['沿集管对混合密度的静压项分段累加。压力匹配还计入进出口局部损失、动量变化和摩擦。入口体积通量由汽液两相体积流率之和除以集管截面积得到。','当分相开关关闭时 γ 直接置零。代表工况下分相系数为 0.75 时，γ 约为 0.195。该高度关系只用于当前方向，反向姿态需要分别处理重力方向及大小。'],[W3+'，split_shape、header',method+'，式（26）至（36）'])
add(21,'备查 3    湿区换热与孔内分层如何合并？','两相区先计算充分润湿时的换热系数，再用分层和膜量共同确定有效润湿权重。')
cap('湿区沸腾换热',56,152,546);cap('截面分层削弱系数',664,152,552)

eq("H_{\\mathrm{wet}}=H_0\\sqrt{N_b^2+C_b^2}",48,208,543,101,24)
def('H 的下标 0 和 wet 分别指液相对流基准和湿区',55,314,557,mut,15.5)
def('N 和 C 分别为核态、对流沸腾增强因子',55,358,550,mut,15.5)
box(109,437,386,114,gas,ln(mut,2));box(108,424,388,14,alloy);box(109,439,386,26,liquid)
for(let i=0;i<7;i++)dot(139+i*51,454+11*(i%3),6+2*(i%3),gas,ln(teal,1.5))
arrow(211,514,426,514,teal,4,12);label('流动',113,492,99,teal,16)
caption('受热壁面附近的气泡与主流',40,562,539)
eq("d_s=\\frac{Bd}{1+Bd}\\left(1-\\frac{P_s}{P}\\right)",623,203,602,99,22)
eq("P_s=w+2a(1-\\alpha)",640,308,564,68,22)
def('P 为孔周长，下标 s 指估算的润湿周长',650,384,572)
def('w 为孔宽，a 为孔高，α 为汽相体积分数',650,425,578)
eq("Bd=\\frac{(\\rho_l-\\rho_v)gD_h^2}{\\sigma}",631,472,593,94,22)
def('Bd 为邦德数，D 为水力直径，物性符号同上页',647,576,590,mut,15.5)
end('液膜版用有效润湿权重修正湿区换热，避免重复叠加原模型的干度衰减。')
notes(['湿区关联式采用代码中的 Kim–Mudawar 模型。核态沸腾项考虑沸腾数、约化压力和干度，对流项考虑韦伯数、相密度比及两相参数。湿区用的干度不超过起始干度。','分层项由重力和表面张力的相对大小及润湿周长估计。矩形孔 P 等于两倍孔宽与孔高之和。该项与膜量因子相乘只在两相区使用。','第 41 孔示例中，三组的分层削弱系数都约为 0.43，主要差异来自贴壁膜量。'],[km+'，km',W3+'，evaluate 中 dry_weight、wet_area',method+'，式（44）至（53）'])
add(22,'备查 4    铝板怎样把热量传给邻孔？','各单元既通过盖板和肋片向制冷剂传热，又沿流向及跨孔方向与相邻单元交换热量。')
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
notes(['图中箭头表示热流的参考正方向。边缘节点仅与实际相邻节点相连。轴向热导包含盖板与铝肋，跨孔热导由盖板提供。','局部吸热量用上一页换热系数和第 11 页热阻求得。有效换热面积含肋效率，边孔按一侧肋计算，内部孔按两侧计算。','联立 48 乘以 80 个外壁节点。所有节点求和时，板内导热相互抵消，剩余的是外部输入和流体吸热。'],[W3+'，grid、solve_plate',method+'，式（54）至（58）'])
add(23,'备查 5    第 41 孔的液膜收支能否闭合？','统一入口成膜比例的模型中，重点检查距入口 344 至 429 mm 的区段')
head('加热侧液膜流量（mg/s）',55,164,559);head('区段液膜收支（mg/s）',689,164,531)
let filmX=[],filmY=[];for(let i=0;i<d.xf.length;i++)if(d.xf[i]>279&&d.xf[i]<491){filmX.push(d.xf[i]);filmY.push(d.film41[i]*1e6)}
chart('scatter',43,224,589,332,[ser('第 41 孔液膜流量',filmX,filmY,teal),ser('区段起止值',[344.14416667,429.18583333],[12.23359415,.97910709],red,'circle',0)],'03_结果/分相模型/G4_film075/film.npz，balance_F[40]，kg/s 换算为 mg/s。review/budget.csv，第 41 孔。',{x:range(270,510,60),y:range(0,30,5)});mid('344 mm',183,346,143,36,15,red,true);mid('429 mm',382,439,133,36,15,red,true);mid('距入口距离（mm）',116,568,477,40,16,mut)
let budget=[['区段入口','12.23',ink],['净补给','+5.13',teal],['汽化消耗','−16.38',red],['区段出口','0.98',ink]];
for(let i=0;i<4;i++){let y=225+i*87;let [label,num,c]=budget[i];txt(label,689,y,210,55,19,c,true);txt(num,977,y,218,55,24,c,true,'right');if(i<3)seg(689,y+69,1198,y+69,i===2?ink:lt,i===2?2:1)}
end('净补给等于沉积量减去夹带量，约为该段汽化消耗的 31%。')
notes(['先看曲线上的两个橙点，再看右侧收支。净补给等于沉积 5.988 减去夹带 0.859，除以汽化消耗 16.384 得 31.3%。','入口膜量加上净补给再扣除汽化量，区段出口只剩约 0.98 mg/s。这里使用第 41 孔的截面记录，和上排测点高度插值结果略有差别。'],[root+'G4_film075/review/budget.csv，channel=41',root+'G4_film075/film.npz，balance_F、dx_mm'])

add(24,'备查 6    六组计算都收敛，为什么仍需独立验证？','基线按两板均分流量、末段表值的一半估算单板功率。两项输入均未与壁温峰值同步。')
cap('求解器残差的最大值',57,162,507);cap('四组 440 和 510 档的上排偏差（K）',592,162,653)
for(let [j,a] of [['压力残差','0.00164 Pa','0.002 Pa'],['单元吸热量变化','8.63 × 10⁻⁸ W','10⁻⁷ W'],['整板能量差额','2.67 × 10⁻¹¹ W','10⁻⁵ W']].entries()){
let y=226+119*j;def(a[0],58,y,462,ink,17);txt(a[1],57,y+41,242,53,19,teal,true);def('限值 '+a[2],316,y+50,245,mut,15.5)}
const four=[0,1,3,4];chart('bar',576,230,648,312,four.map((k,i)=>bar(d.six[k].case,d.upper[k].map(r=>+r.err_K),[blue,teal,'#71588B','#CE7327'][i])),six+'points.csv，test=W，上排 T14、T8、T1 的 err_K。',{cat:['T14','T8','T1'],legend:true,gap:70,y:range(-10,5,5),x:{line:ln(ink,2),tickLabelPosition:'low'}});
caption('偏差为预测减实测，负值表示模型低估',574,559,656)
end('六组均满足数值判据。下一轮先锁定模型参数，再用新批次检验中段温升和热点位置。')
notes(['左侧列出六组 W 基线各类残差绝对值的最大值。功率口径存在约两倍歧义，残差小只能证明给定边界下的数值收支闭合。','四组 T14 上排偏差依次为 −6.80、−7.39、−6.96 和 −8.58 K。四组 44 点合并均方根误差为 3.94 K。六组都曾参加模型诊断，尚无独立留出数据。','建议对两套接近的参数情景分别冻结预测。β 调到 2.5 或将交换长度调到 0.50 m，四组误差都约为 3.3 K，但中段偏差方向不同，可用新测点区分。'],[six+'checks.csv，六组 test=W 的 dp_res_Pa、dq_res_W、energy_res_W',six+'points.csv 和 README.md，参数取舍',W3+'，solve'])

await fs.writeFile('eq.json',JSON.stringify(eqList));await fs.writeFile('eq.md',eqList.map(a=>'$$'+a.tex+'$$').join('\n\n'));
await (await PresentationFile.exportPptx(p)).save('draft.pptx');console.log('exported',count);await fs.writeFile('sources.json',JSON.stringify(chartSources));
