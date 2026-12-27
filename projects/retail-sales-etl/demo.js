const FIELD="order_id,order_date,category,quantity,unit_price";
const cats=["Books","Electronics","Home"];
function processCSV(input){
 const lines=input.trim().split(/\r?\n/);
 if(lines.shift().trim()!==FIELD) throw Error("Use the exact CSV header shown in the example.");
 const seen=new Set(), clean=[], rejected=[];
 for(const [i,line] of lines.entries()){
  const a=line.split(",").map(v=>v.trim()), [id,day,category,q,p]=a;
  let reason="";
  if(a.length!==5) reason="Expected five fields";
  else if(!/^O[0-9]+$/.test(id)) reason="Invalid order ID";
  else if(seen.has(id)) reason="Duplicate order ID";
  else if(!/^\d{4}-\d{2}-\d{2}$/.test(day)||!Number.isFinite(Date.parse(day+"T00:00:00Z"))||new Date(day+"T00:00:00Z").toISOString().slice(0,10)!==day||day.startsWith("0000")) reason="Invalid date";
  else if(!cats.includes(category)) reason="Unknown category";
  else if(!/^[1-9][0-9]*$/.test(q)||Number(q)>100000) reason="Invalid quantity";
  else if(!/^\d+(?:\.\d{1,2})?$/.test(p)||Number(p)<=0||Number(p)>1000000) reason="Invalid price";
  if(reason){rejected.push({line:i+2,id:id||"",reason});continue;}
  const [whole,dec=""]=p.split(".");const price=Number(whole)*100+Number(dec.padEnd(2,"0"));
  seen.add(id);clean.push({id,day,category,qty:Number(q),price});
 }
 const report=cats.map(category=>{
 const group=clean.filter(r=>r.category===category);
 return {category,orders:group.length,units:group.reduce((s,r)=>s+r.qty,0),revenue:group.reduce((s,r)=>s+r.qty*r.price,0)};
 }).filter(r=>r.orders);
 return {clean,rejected,report,total:report.reduce((s,r)=>s+r.revenue,0)};
}
if(typeof module!=="undefined")module.exports={processCSV};
if(typeof document!=="undefined"){
 const sample="order_id,order_date,category,quantity,unit_price\nO001,2026-12-01,Electronics,2,1200.00\nO002,2026-12-01,Books,3,250.00\nO003,2026-12-02,Home,1,800.00\nO004,2026-12-02,Electronics,1,1500.00\nO005,2026-12-03,Books,2,300.00\nO006,2026-12-03,Home,4,450.00\nO007,2026-12-04,Electronics,1,900.00\nO008,2026-12-04,Books,5,150.00\nO002,2026-12-01,Books,3,250.00\nO009,2026-12-05,Home,-1,500.00\nO010,2026-13-05,Books,1,200.00\nO011,2026-12-05,Home,2,\n";
 const input=document.querySelector("#raw"), error=document.querySelector("#error");
 const money=n=>new Intl.NumberFormat("en-IN",{style:"currency",currency:"INR",maximumFractionDigits:2}).format(n/100);
 let last=null;
 function rows(id,data){const body=document.querySelector(id);body.replaceChildren();for(const values of data){const tr=document.createElement("tr");for(const v of values){const td=document.createElement("td");td.textContent=v;tr.append(td);}body.append(tr);}}
 function run(){error.textContent="";try{
 const r=processCSV(input.value);last=r;
 document.querySelector("#accepted").textContent=r.clean.length;
 document.querySelector("#rejected").textContent=r.rejected.length;
 document.querySelector("#revenue").textContent=money(r.total);
 rows("#report",r.report.map(x=>[x.category,x.orders,x.units,money(x.revenue)]));
 rows("#errors",r.rejected.map(x=>[x.line,x.id,x.reason]));
 const box=document.querySelector("#bars");box.replaceChildren();
 const max=Math.max(1,...r.report.map(x=>x.revenue));
 for(const x of r.report){const div=document.createElement("div");div.className="barrow";const label=document.createElement("span");label.textContent=x.category;const track=document.createElement("div");track.className="track";const bar=document.createElement("div");bar.className="bar";bar.style.width=(100*x.revenue/max)+"%";track.append(bar);const amt=document.createElement("span");amt.textContent=money(x.revenue);div.append(label,track,amt);box.append(div);}
 document.querySelector("#download").disabled=false;
 }catch(e){last=null;error.textContent=e.message;document.querySelector("#download").disabled=true;}}
 document.querySelector("#run").onclick=run;document.querySelector("#reset").onclick=()=>{input.value=sample;run()};
 document.querySelector("#download").onclick=()=>{if(!last)return;const csv=["category,orders,units,revenue_inr",...last.report.map(x=>[x.category,x.orders,x.units,(x.revenue/100).toFixed(2)].join(","))].join("\n");const a=document.createElement("a");a.href=URL.createObjectURL(new Blob([csv],{type:"text/csv"}));a.download="category_report.csv";a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000)};
 input.value=sample;run();
}
