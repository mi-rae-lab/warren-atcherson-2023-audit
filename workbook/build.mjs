// Regenerate from the repository root. Pass a separate output folder.
import fs from 'node:fs/promises';
import assert from 'node:assert/strict';
import path from 'node:path';
import { Workbook, FileBlob, SpreadsheetFile } from '@oai/artifact-tool';

const dir=process.argv[2];
assert(dir);
const file=path.join(dir,'Independent_Verification.xlsx');
const preview=process.env.AUDIT_PREVIEWS;
const names=['Summary','Pairs','Lien','Categories'];
const colors={ink:'#18344A',accent:'#116563',light:'#DDEEEA',line:'#9EC5C0',neutral:'#EDF2F7',input:'#FFF2C9',blue:'#164F8D'};
const book=Workbook.create({defaultFont:'Helvetica Neue'});
book.calculationSettings={...book.calculationSettings,mode:'auto'};
const [s,p,l,c]=names.map(x=>book.worksheets.add(x));
const col='ABCDEFGHIJKLMNOPQRSTUVWXYZ';
const R=(sh,addr)=>sh.getRange(addr);
const font=(color=colors.ink,bold=false,size=10,italic=false)=>({name:'Helvetica Neue',size,color,bold,italic});
const put=(sh,row,vals,start=1)=>vals.forEach((v,i)=>{
  const dest=R(sh,col[start+i]+row);
  if(typeof v==='string'&&v[0]==='=')dest.formulas=[[v]];
  else dest.values=[[v]];
});
const ends={};
function init(sh,title,widths,n,freeze=0){
  sh.showGridLines=false;
  const end=ends[sh.name]=col[widths.length];
  const block=R(sh,'A1:'+end+n);
  block.format.font=font();
  block.format.rowHeight=18;
  block.format.verticalAlignment='center';
  [2,...widths].forEach((w,i)=>R(sh,col[i]+1).format.columnWidth=w);
  R(sh,'A1').format.rowHeight=8;
  R(sh,'A4').format.rowHeight=7;
  put(sh,2,[title]);put(sh,3,[sh.name]);
  const t=R(sh,'B2:'+end+2);
  t.format.font=font(colors.ink,true,14);
  t.format.rowHeight=27;
  t.format.borders={bottom:{color:colors.line,style:'thin'}};
  R(sh,'B3').format.font=font(colors.accent,true);
  if(freeze){sh.freezePanes.freezeRows(freeze);sh.freezePanes.freezeColumns(2);}
}
function band(sh,row,text){
  put(sh,row,['x',text],0);
  R(sh,'A'+row).format.font=font(colors.line);
  const area=R(sh,'B'+row+':'+ends[sh.name]+row);
  area.format.font=font(colors.accent,true);
  area.format.fill=colors.light;
  area.format.borders={preset:'outside',style:'thin',color:colors.line};
  R(sh,'A'+(row+1)).format.rowHeight=6;
}
function note(sh,row,text){
  put(sh,row,[text]);R(sh,'B'+row).format.font=font('#3B5D70',false,10,true);
}
function cite(sh,row,link,title){
  put(sh,row,['=HYPERLINK("'+link+'","'+title+'")']);
  R(sh,'B'+row).format.font={...font(colors.blue),underline:'single'};
}
function header(sh,r,vals){
  put(sh,r,vals);
  const scope=R(sh,'B'+r+':'+col[vals.length]+r);
  scope.format.fill=colors.neutral;
  scope.format.font=font(colors.ink,true);
  scope.format.rowHeight=29;
  scope.format.wrapText=true;
  scope.format.horizontalAlignment='center';
}
function input(sh,addr){
  const a=R(sh,addr);
  a.format.fill=colors.input;
  a.format.font=font(colors.blue);
}
function numeric(sh,addr,pattern='0.00000'){
  const a=R(sh,addr);
  a.format.horizontalAlignment='right';
  a.setNumberFormat(pattern);
}
function flag(sh,addr,expr){
  R(sh,addr).conditionalFormats.addCustom('='+expr,{fill:'#FCE0DA',font:{color:'#912C1F',bold:true}});
}
function rowset(sh,addr,expr){
  R(sh,addr).format.horizontalAlignment='right';flag(sh,addr,expr);
}
function key(sh,addr){
  R(sh,addr).format.font=font(colors.accent,true);
  R(sh,addr).format.fill='#EFF8F6';
}
function guard(test,calc){return '=IF('+test+','+calc+',"n.a.")';}
const csv=async (file)=>{
  const csvText=await fs.readFile('data/'+file+'.csv','utf8');
  const source=await Workbook.fromCSV(csvText,{sheetName:'Source'});
  const [headers,...body]=source.worksheets.getItem('Source').getUsedRange().values;
  return body.filter(r=>r[0]).map(v=>Object.fromEntries(headers.map((k,i)=>[k,v[i]])));
};
const outcomes=['Noise','Quiet','CNC'];
const labels=['AzBio in noise','AzBio in quiet','CNC words'];
const points=(await csv('points')).filter(x=>x.visit==='late');
const raw=await csv('r_lien');
const codes=await csv('r_table2');
assert.equal(raw.length,8);assert.equal(codes.length,13);
const paper='https://doi.org/10.3389/fnhum.2023.1157673';
const supplement='https://pmc-oa-opendata.s3.amazonaws.com/PMC12310961.1/41598_2025_9610_MOESM1_ESM.xlsx';
init(l,'Change scores in the Lien meta-analysis',[26,11,18,18,18,18,17],30);
cite(l,5,supplement,'Lien et al. (2025), Supplement 1');
note(l,6,'Sheet1 row 31 identifies Warren & Atcherson (2023). RawFromFig indicates that the review team read a figure.');
note(l,7,'Columns N to Q cover noise. Columns R to U cover quiet. Cached d is the value stored with the original formula.');
header(l,8,['Speech test','Records','Mean change (pts)','Change SD (pts)','Cached d','Recalculated d','Inputs']);
for(let i=0;i<2;i++){
  const r=i+9;
  const [effect,mean,sd,n]=raw.slice(i*4,i*4+4).map(x=>Number(x.value));
  assert(Math.abs(mean/sd-effect)<1e-12);
  put(l,r,[labels[i],n,mean,sd,effect,guard('H'+r+'="Ready"','D'+r+'/E'+r),
    '=IF(AND(COUNT(C'+r+':F'+r+')=4,C'+r+'='+n+',ABS(D'+r+')<=100,E'+r+'>0),"Ready","Check inputs")']);
}
input(l,'C9:F10');numeric(l,'C9:C10','0');numeric(l,'D9:G10','0.00000000');
rowset(l,'H9:H10','H9<>"Ready"');
band(l,12,'How to read the comparison');
note(l,14,'The original formulas divide mean change by the SD of the changes. Calculations use the stored values before rounding.');
note(l,15,'The workbook labels both tests as sentences. CNC words provide a separate comparison in Summary.');
note(l,16,'The 0.00000001 tolerance checks the arithmetic. It does not account for uncertainty in reading a graph.');
cite(l,18,'https://doi.org/10.1038/s41598-025-09610-x','Lien, Williges & Vickers (2025)');

const sections=[];
let start=8;
init(p,'Paired readings from Figure 2 after acclimation',[23,13,18,18,18,18],47,7);
cite(p,5,paper,'Warren & Atcherson (2023), Figure 2');
note(p,6,'Panels F, D and B. Scores are estimates on the 0 to 100 scale. Each label identifies one plotted record.');
header(p,7,['Speech test','Label','Baseline (%)','After 3–6 weeks (%)','Change (pts)','Inputs']);
for(const [i,name] of outcomes.entries()){
  const rows=points.filter(x=>x.outcome===name).sort((a,b)=>Number(a.id.slice(1))-Number(b.id.slice(1)));
  assert(rows.length>0&&new Set(rows.map(x=>x.id)).size===rows.length);
  const end=start+rows.length-1;
  sections.push([start,end]);
  for(const [j,x] of rows.entries()){
    const r=start+j;
    const check='AND(C'+r+'="'+x.id+'",B'+r+'="'+labels[i]+'",COUNT(D'+r+':E'+r+')=2,MIN(D'+r+':E'+r+')>=0,MAX(D'+r+':E'+r+')<=100)';
    put(p,r,[labels[i],x.id,Number(x.baseline),Number(x.score),guard('G'+r+'="Ready"','E'+r+'-D'+r),'=IF('+check+',"Ready","Check inputs")']);
  }
  if(i%2===0)R(p,'B'+start+':C'+end).format.fill=colors.neutral;
  start=end+1;
}
input(p,'D8:E'+(start-1));numeric(p,'D8:F'+(start-1),'0.00');
rowset(p,'G8:G'+(start-1),'G8<>"Ready"');flag(p,'F8:F'+(start-1),'F8="n.a."');
note(p,start+1,'The change equals the later score minus the baseline score. Positive values favor the experimental program.');

init(c,'Reported critical differences and program preferences',[16,10,10,10,10,10,10,11,11,11,11,17],28,8);
cite(c,5,paper,'Warren & Atcherson (2023), Table 2');
note(c,6,'Early means immediate testing. Late means testing after 3–6 weeks. Any gain counts a positive result on at least one test.');
note(c,7,'Speech codes are 1 for benefit, 0 for no detected difference, −1 for harm and x for untested.');
header(c,8,['Label','CNC early','CNC late','Quiet early','Quiet late','Noise early','Noise late','Prefer early','Prefer late','Any gain early','Any gain late','Inputs']);
const code={'++':2,'+':1,'o':0,'-':-1,'--':-2,'x':'x'};
for(const [i,x] of codes.entries()){
  const r=i+9;
  const vals=['cnc1','cnc2','quiet1','quiet2','noise1','noise2','pref1','pref2'].map(k=>code[x[k]]);
  assert(!vals.includes(undefined));
  const tests=['B'+r+'="'+x.id+'"','COUNT(C'+r+':F'+r+')=4','MAX(C'+r+':F'+r+')<=1','MIN(C'+r+':F'+r+')+1>=0'];
  for(const a of 'GH')tests.push(vals[a==='G'?4:5]==='x'?a+r+'="x"':'COUNT('+a+r+')=1');
  tests.push('COUNT(I'+r+':J'+r+')=2','MAX(I'+r+':J'+r+')<=2','MIN(I'+r+':J'+r+')+2>=0');
  for(const a of 'CDEFGHIJ')if(vals[col.indexOf(a)-2]!=='x')tests.push('OR('+a+r+'=0,'+a+r+'=1,'+a+r+'=-1'+('IJ'.includes(a)?','+a+r+'=2,'+a+r+'=-2':'')+')');
  const gain=(cols)=>guard('M'+r+'="Ready"','IF(OR('+[...cols].map(a=>a+r+'=1').join(',')+'),1,0)');
  put(c,r,[x.id,...vals,gain('CEG'),gain('DFH'),'=IF(AND('+tests.join(',')+'),"Ready","Check inputs")']);
}
numeric(c,'C9:L21','0');input(c,'C9:J21');rowset(c,'M9:M21','M9<>"Ready"');
band(c,23,'Preference scale');
note(c,25,'Positive scores favor the experimental program. Negative scores favor baseline. Zero means no preference.');
note(c,26,'A magnitude of 1 indicates a slight preference and 2 indicates a strong preference.');
note(c,27,'These codes preserve the paper’s classifications. Determining a new critical difference requires additional test details.');

band(l,20,'Could the changes have been recorded to hundredths of a percentage point?');
header(l,22,['Speech test','Sum','Sum of squares using n','Integer gap for n','Sum of squares using n − 1','Integer gap for n − 1','d if converted']);
for(const i of [0,1]){
  const r=i+23,t=i+9,ready='H'+t+'="Ready"';
  const moment=k=>'10000*(C'+t+'*D'+t+'^2+('+k+')*E'+t+'^2)';
  const gap=col=>'ABS('+col+r+'-ROUND('+col+r+',0))';
  put(l,r,[labels[i],guard(ready,'100*C'+t+'*D'+t),guard(ready,moment('C'+t)),guard(ready,gap('D')),
    guard(ready,moment('C'+t+'-1')),guard(ready,gap('F')),guard(ready,'G'+t+'*SQRT((C'+t+'-1)/C'+t+')')]);
}
numeric(l,'C23:C24','#,##0.00');numeric(l,'D23:G24','0.00000');numeric(l,'H23:H24','0.000000');
note(l,26,'If each change is an integer in hundredths, its sum and sum of squares across records must both be integers.');
note(l,27,'Each integer gap is the distance to the nearest integer. A gap above 0.00001 fails this necessary condition.');
note(l,28,'The last column assumes Lien used n and converts the stored effect to the sample SD convention.');
note(l,29,'These checks depend on the precision of the extracted changes. The original list of readings is unavailable.');
flag(l,'E23:E24','AND(COUNT(E23)=1,E23>0.00001)');flag(l,'G23:G24','AND(COUNT(G23)=1,G23>0.00001)');

init(s,'Speech recognition after selective electrode deactivation',[25,14,15,16,15,15,16,18],40);
band(s,5,'Can we reproduce the Lien effect sizes from row 31?');
header(s,7,['Speech test','Records','Stored d','Calculated d','Difference','Tolerance','Arithmetic','Source cell']);
for(const [i,cell] of ['N31','R31'].entries()){
  const a=i+8,b=i+9;
  put(s,a,[labels[i],guard('Lien!H'+b+'="Ready"','Lien!C'+b),guard('Lien!H'+b+'="Ready"','Lien!F'+b),'=Lien!G'+b,
    guard('COUNT(D'+a+':E'+a+')=2','E'+a+'-D'+a),i===0?1e-8:'=$G$8',
    '=IF(COUNT(F'+a+':G'+a+')<2,"Check inputs",IF(ABS(F'+a+')<=G'+a+',"Match","Review"))',cell]);
}
key(s,'E8:E9');numeric(s,'C8:C9','0');numeric(s,'D8:E9','0.000000');numeric(s,'F8:G9','0.0E+00');
rowset(s,'H8:H9','H8<>"Match"');R(s,'I8:I9').format.horizontalAlignment='center';
note(s,10,'The standardized change d equals the mean change divided by its SD. The arithmetic check uses Lien’s own inputs.');
band(s,12,'What do the independently read points in Figure 2 imply?');
header(s,14,['Speech test','Records','Mean gain (pts)','Sample SD (pts)','Paired d','d minus Lien','Same to 3 decimals?','d using divisor n']);
for(const [i,[lo,hi]] of sections.entries()){
  const r=i+15,q=i+8;
  const vals='Pairs!F'+lo+':F'+hi;
  const gate='C'+r+'='+(hi-lo+1);
  put(s,r,[labels[i],'=COUNT('+vals+')',guard(gate,'AVERAGE('+vals+')'),guard(gate,'STDEV('+vals+')'),
    guard('AND(COUNT(D'+r+':E'+r+')=2,E'+r+'>0)','D'+r+'/E'+r),
    i===2?'n.a.':guard('COUNT(F'+r+',E'+q+')=2','F'+r+'-E'+q),
    i===2?'No target':'=IF(COUNT(G'+r+')=0,"Check inputs",IF(ROUND(F'+r+',3)=ROUND(E'+q+',3),"Yes","No"))',
    guard('COUNT(F'+r+')=1','F'+r+'*SQRT(C'+r+'/(C'+r+'-1))')]);
}
key(s,'F15:F17');numeric(s,'C15:C17','0');numeric(s,'D15:E17','0.000');numeric(s,'F15:G17');
numeric(s,'I15:I17');rowset(s,'H15:H17','H15="Check inputs"');flag(s,'F15:F17','F15="n.a."');
note(s,18,'Gains use percentage points. Positive changes favor the experimental program. The sample SD uses n − 1.');
note(s,19,'Three-decimal agreement tests display precision only. The graph cannot establish exact scores or their last digits.');
note(s,20,'Some records may be paired ears from the same listener. The counts refer to plotted records.');
band(s,22,'Do the Table 2 counts agree with the text?');
header(s,24,['Measure','Early report','Early count','Late report','Late count','Early gap','Late gap','Exact counts']);
for(const [i,[label,early,late,formula]] of [
  ['Any gain',4,10,'SUM(Categories!K9:K21)'],
  ['Prefer experimental',10,11,'COUNTIF(Categories!I9:I21,">0")'],
  ['Noise benefit',3,8,'COUNTIF(Categories!G9:G21,1)'],
  ['Quiet harm',1,1,'COUNTIF(Categories!E9:E21,-1)']].entries()){
  const r=i+25;
  const second=formula.replace(/([KIGE])([0-9])/g,(_,a,n)=>col[col.indexOf(a)+1]+n);
  const ok='COUNTIF(Categories!M9:M21,"Ready")=13';
  put(s,r,[label,early,guard(ok,formula),late,guard(ok,second),
    guard('COUNT(C'+r+':D'+r+')=2','D'+r+'-C'+r),guard('COUNT(E'+r+':F'+r+')=2','F'+r+'-E'+r),
    '=IF(COUNT(G'+r+':H'+r+')<2,"Check inputs",IF(AND(G'+r+'=0,H'+r+'=0),"Match","Review"))']);
}
numeric(s,'C25:H28','0');input(s,'C25:C28');input(s,'E25:E28');rowset(s,'I25:I28','I25<>"Match"');
cite(s,30,paper,'Warren & Atcherson (2023), sections 3.1 and 3.2');
note(s,31,'The counts use published classifications for each visit. Every gap subtracts the report from the calculated value.');
note(s,32,'Only speech under the experimental program was retested. Repeated testing and time may contribute to gains.');

band(s,34,'What changes when the SD uses n in place of n − 1?');
header(s,36,['Speech test','Lien SD (pts)','Figure SD (pts)','SD gap (pts)','d using n','d minus Lien','Same to 3 decimals?','Nearer to Lien?']);
for(const [i,r] of [37,38].entries()){
  const pRow=15+i,lRow=9+i;
  put(s,r,[labels[i],guard('Lien!H'+lRow+'="Ready"','Lien!E'+lRow),
    guard('COUNT(E'+pRow+')=1','E'+pRow+'*SQRT((C'+pRow+'-1)/C'+pRow+')'),
    guard('COUNT(C'+r+':D'+r+')=2','D'+r+'-C'+r),'=I'+pRow,
    guard('COUNT(F'+r+',E'+(8+i)+')=2','F'+r+'-E'+(8+i)),
    '=IF(COUNT(G'+r+')=0,"Check inputs",IF(ROUND(F'+r+',3)=ROUND(E'+(8+i)+',3),"Yes","No"))',
    '=IF(COUNT(G'+r+',G'+pRow+')<2,"Check inputs",IF(ABS(G'+r+')<ABS(G'+pRow+'),"Yes","No"))']);
}
numeric(s,'C37:G38');rowset(s,'H37:I38','H37="Check inputs"');
note(s,39,'The SD gap subtracts Lien’s SD from the figure estimate. Nearer compares absolute gaps in d under the two divisors.');
note(s,40,'This sensitivity check cannot identify the divisor used in Lien’s original extraction.');
await fs.mkdir(dir,{recursive:true});
book.recalculate();
const exported=await SpreadsheetFile.exportXlsx(book);
await exported.save(file);
const saved=await SpreadsheetFile.importXlsx(await FileBlob.load(file));
const tab=(name)=>saved.worksheets.getItem(name);
for(const [i,range] of ['A1:I40','A1:G47','A1:H30','A1:M27'].entries()){
  const sheetName=names[i];
  assert.equal(saved.worksheets.getItemAt(i).name,sheetName);
  assert.equal(R(tab(sheetName),'B3').values[0][0],sheetName);
  if(preview){
    await fs.mkdir(preview,{recursive:true});
    const view=await saved.render({sheetName,range,scale:1,format:'png'});
    await fs.writeFile(path.join(preview,sheetName+'.png'),new Uint8Array(await view.arrayBuffer()));
  }
}
for(const range of ['Summary!B7:I9','Summary!B14:I17','Summary!B24:I28','Lien!B8:H10','Categories!B8:M10','Pairs!B7:G9']){
  console.log((await saved.inspect({kind:'table',range,include:'values,formulas',tableMaxRows:5,tableMaxCols:12})).ndjson);
}
console.log((await saved.inspect({kind:'match',searchTerm:'#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A|#NUM!|#NULL!|#SPILL!|#CALC!',options:{useRegex:true,maxResults:10}})).ndjson);
const val=(cell)=>R(tab('Summary'),cell).values[0][0];
assert.equal(val('I25'),'Match');assert.equal(val('I26'),'Match');
const known=val('E8'),d=val('F15');
assert(Math.abs(known-1.949150624365773)<1e-10);
for(const [sheet,address,output,bad] of [['Lien','D9','E8',101],['Lien','E9','E8',-1],['Pairs','D8','F15',-1],['Pairs','E8','F15',101]]){
  const dest=R(tab(sheet),address);
  const old=dest.values[0][0];
  for(const x of [null,bad,0,old]){
    if(x===null)dest.clear({applyTo:'contents'});else dest.values=[[x]];
    saved.recalculate();
    const y=val(output);
    console.log(sheet,address,x,output,y);
    if(x===null||x===bad||(sheet==='Lien'&&address==='E9'&&x===0))assert.equal(y,'n.a.');
    else if(x===old)assert.equal(y,output==='E8'?known:d);
    else assert.equal(typeof y,'number');
  }
}

