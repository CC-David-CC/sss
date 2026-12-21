"use strict";
const $=s=>document.querySelector(s), all=s=>Array.from(document.querySelectorAll(s));
const data=JSON.parse($("#data").textContent);
const esc=s=>String(s).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const fmt=(x,d=2)=>x==null?"—":Number(x).toFixed(d), delta=x=>x==null?"—":(x>0?"+":"")+fmt(x), mean=xs=>xs.length?xs.reduce((a,b)=>a+b,0)/xs.length:null;
const arms={D:"None",F:"FP32",H:"FP16",P8:"Q8",P4:"Q4",P2:"Q2"};
const views=all('nav button').map(b=>b.dataset.view);
const defaults={scoreRound:"24",scoreSplit:"New",loopPanel:"New tables",family:'All',milestone:'All',headArm:"D",headRound:"2",headPass:"Final",headView:"Divergence",panel:"Queue",period:"All 256 rounds",tableMode:"Snapshots",sample:"4201",cell:"6",gate:"20",wave:"All",query:"",section:"All",evidenceClass:"All",archivePanel:"fresh",view:"compare",arm:"P4",seed:"All",horizon:"4",status:"Complete",point:"1",slot:"0",split:"Frozen",active:"All",hardware:"All",stage:"All",model:"All",schedule:"All",study:"All",params:"All"};
const options={scoreRound:["4","12","24"],scoreSplit:["New","Fixed"],loopPanel:["New tables","Fixed tables","Longer paths"],family:['All',...new Set(data.research.map(x=>x.family))],milestone:['All',...new Set(data.research.map(x=>x.stage).sort())],headArm:Array.from("ABCDEFGHI"),headRound:["0","1","2"],headPass:["Final","First"],headView:["Divergence","Cross-entropy"],period:["All 256 rounds","Final 32 rounds","Round 256"],tableMode:["Snapshots","Paired effects"],panel:["Queue","Dense learning","Weight formats","Q4 training","Q1 Q2 Q4","Q3 sums","Q4 correction","Lookup keys","Row swaps","Attention heads","Frozen loops","Learned loops","Signed scores","P4 training","Rate and depth","Recurrent sensitivity","Bit sensitivity","Rule evidence","Directions","Depth","Protection"],sample:["4201","4202","4203"],cell:Array.from({length:25},(_,i)=>String(i)),gate:["20","40","60","80"],wave:["All","Replay","CPU","Probe","Paired","Build"],section:["All","Matter","Geometry","Dynamics","Knowledge","Agency"],evidenceClass:["All","Planned","Archive","CPU","P4","RTX"],archivePanel:["fresh","exact","lost","final","Matrix","Lookup"],arm:Object.keys(arms),seed:["All","4201","4202","4203"],horizon:["1","2","3","4"],status:["Complete","Partial","All"],point:["1","2","3","4"],slot:Array.from({length:32},(_,i)=>String(i)),split:["Frozen","Fresh","Familiar"],stage:["All","Synthetic continuation","30M continuation"],hardware:["All","CPU","GPU"],model:["All","Tiny ASCII","30M dense"],active:["All","13408","30482944"],params:["All","13408","30482944"],schedule:["All","quarter"],study:["All","Residual precision"]};
const params=new URLSearchParams(location.hash.slice(1));
let f={...defaults};
f.query=(params.get("query")||"").slice(0,96);
for(const k in f)if(k!=="query"&&(k==="view"?views:options[k]).includes(params.get(k)))f[k]=params.get(k);
if(params.has("category")){
 f.view="map"; f.query=params.get("category").slice(0,96);
 if(options.milestone.includes(params.get("stage")))f.milestone=params.get("stage");
}
let displayed=[],example=null;
const select=(k,label)=>'<label>'+esc(label)+'<select id="'+k+'">'+options[k].map(v=>'<option value="'+v+'" '+(f[k]===v?"selected":"")+'>'+esc(k==="arm"?arms[v]:v)+'</option>').join("")+"</select></label>";
const table=(heads,rows,cl="")=>'<div class="wide"><table class="'+cl+'"><thead><tr>'+heads.map(x=>'<th scope="col">'+esc(x)+'</th>').join("")+'</tr></thead><tbody>'+rows.map(row=>'<tr>'+row.map(x=>'<td>'+x+'</td>').join("")+'</tr>').join("")+'</tbody></table></div>';
const tile=(name,val,foot)=>'<div class="metric"><small>'+esc(name)+'</small><strong>'+esc(val)+'</strong><small>'+esc(foot)+'</small></div>';
const line=(name,val)=>'<div class="line"><span>'+esc(name)+'</span><b>'+esc(val)+'</b></div>';
const badge=(title,heading,body)=>'<div class="tag">'+esc(title)+'</div><h1>'+esc(heading)+'</h1><p>'+esc(body)+'</p>';
const trigger=(attr,value,label)=>'<button data-'+attr+'="'+esc(value)+'">'+esc(label)+'</button>';
const art=(heading,body)=>'<article><h2>'+esc(heading)+'</h2>'+body+'</article>';
const safeCSV=v=>{let x=String(v??"");if(typeof v==="string"&&/^[\s]*[=+@-]/.test(x))x="'"+x;return '"'+x.replace(/"/g,'""')+'"'};
function exportData(csv){
 const payload={build:data.build,snapshot:data.snapshot,filters:f,plan:data.plan_id,rows:displayed};
 const text=csv?[Object.keys(displayed[0]||{status:null}),...displayed.map(x=>Object.values(x))].map(row=>row.map(safeCSV).join(",")).join("\r\n"):JSON.stringify(payload,null,2);
 const a=document.createElement("a");a.download="sss-"+f.view+(csv?".csv":".json");
 a.href=URL.createObjectURL(new Blob([text],{type:csv?"text/csv":"application/json"}));a.click();setTimeout(()=>URL.revokeObjectURL(a.href),5000)
}
function plot(series,labels,range,places=1){
 if(series.some(s=>s.ys.length!==labels.length||s.ids.length!==labels.length||!s.ys.every(Number.isFinite)) || (range&&(!range.every(Number.isFinite)||range[1]<=range[0])))throw new Error("Invalid chart values or scale");
 const values=series.flatMap(s=>s.ys),lo=range?range[0]:Math.min(0,...values),hi=range?range[1]:Math.max(.0000001,...values);
 const x=i=>76+i*530/Math.max(1,labels.length-1),y=v=>205-(v-lo)*165/(hi-lo);
 let graph='<svg class="plot" viewBox="0 0 650 255" role="group" aria-label="Chart with inspectable measurements">';
 for(let i=0;i<=4;i++){let v=lo+(hi-lo)*i/4;graph+='<path stroke="#d7e1e4" d="M72 '+y(v)+' H618"/><text text-anchor="end" x="65" y="'+(y(v)+4)+'">'+fmt(v,places)+'</text>'}
 labels.forEach((v,i)=>graph+='<text x="'+x(i)+'" y="231" text-anchor="middle">'+esc(v)+'</text>');
 series.forEach((s,j)=>{
 const pts=s.ys.map((v,i)=>[x(i),y(v)]);
 graph+='<polyline fill="none" stroke-width="2.7" stroke="'+s.color+'" points="'+pts.map(p=>p.join(",")).join(" ")+'"/>';
 pts.forEach(([a,b],i)=>{const desc=s.name+" "+labels[i]+" "+fmt(s.ys[i],places);
 graph+='<circle role="button" tabindex="0" aria-label="'+esc(desc)+'" data-measure="'+s.ids[i]+'" cx="'+a+'" cy="'+b+'" r="4.6" stroke="white" stroke-width="1.6" fill="'+s.color+'"><title>'+esc(desc)+'</title></circle>'})});
 return '<div class="small">'+series.map(s=>'<span class="swatch" style="background:'+s.color+'"></span>'+esc(s.name)).join(" &nbsp; ")+'</div>'+graph+"</svg>";
}
function rowData(r){
 let c=r.config, pair=data.pairs.find(p=>p.id===r.id), a=r.rounds.slice(0,+f.horizon), last=a.at(-1);
 const d=data.runs.find(x=>x.config.seed===c.seed&&x.config.arm==="D"), elig=pair.eligible&&a.length===+f.horizon;
 const deltaFresh=elig?100*mean(a.map((v,i)=>(v.fresh-d.rounds[i].fresh)/v.fresh_total)):null;
 return {arm:c.arm,seed:c.seed,status:r.status,round:last?.round??0,eligible:elig,reason:pair.reason,parent:r.original.frozen,converted:r.conversion.frozen,frozen:last?.frozen??null,frozen_n:24,fresh:a.reduce((s,x)=>s+x.fresh,0),fresh_n:a.length*16,fresh_delta_pp:deltaFresh,familiar:last?.familiar??null,always:last?.always??null,lost:last?.lost??null,retained:last?.retained??null,gained:last?.gained??null,carry_bytes:last?last.storage.carry_codes+last.storage.carry_scales:null,checkpoint_bytes:last?.checkpoint_bytes??null,config:r.id,parent_sha:c.parent,source:c.code,receipt:last?.receipt??null}
}
function chosen(){
 if(f.stage==="30M continuation"||f.hardware==="GPU"||f.active==="30482944"||f.params==="30482944"||f.model==="30M dense")return [];
 return data.runs.filter(r=>(f.seed==="All"||r.config.seed==f.seed)&&(f.status==="All"||r.status===f.status.toLowerCase()));
}
function evidence(key){
 if(key.startsWith("scratch/"))return scratchDetails(key);
 if(key.startsWith("signed/"))return signedPoint(key);
 if(key.startsWith("pointer/"))return pointerPoint(key);
 if(key.startsWith("dense/"))return denseEvidence(key);
 if(key.startsWith("rate/"))return pilotEvidence(key.slice(5),data.pilots.rates.runs);
 if(key.startsWith("jvp/"))return sensitivityEvidence(key);
 if(key.startsWith("p4/"))return pilotEvidence(key.slice(3));
 const [id,n]=key.split("/"),r=data.runs.find(x=>x.id===id);
 if(!r)return;
 let b=n==="parent"?r.original:n==="conversion"?r.conversion:r.rounds[+n-1];
 if(!b)return;
 $("#evidence").innerHTML=art("Measurement · "+arms[r.config.arm]+" · seed "+r.config.seed+" · "+(isNaN(n)?n:"round "+n),
 '<p>Parent SHA-256 <code>'+esc(r.config.parent)+'</code></p><p>Configuration <code>'+r.id+'</code></p>'+
 (b.file?'<a href="'+b.file+'">Open raw measurement and layer trace</a>':'<p>Before the first update</p>')+'<pre>'+esc(JSON.stringify({configuration:r.config,raw:b},null,2))+'</pre>');
 $("#evidence").scrollIntoView({block:"nearest"});
}
function curve(r){
 const split=f.split.toLowerCase(),den=split==="frozen"?24:16;
 const d=data.runs.find(v=>v.config.seed===r.config.seed&&v.config.arm==="D");
 const paired=data.pairs.find(v=>v.id===r.id)?.eligible;
 const lines=(paired&&r!==d?[d,r]:[r]).map(x=>{
 let points=x.rounds.slice(0,Math.min(r.rounds.length,+f.horizon));
 return {name:arms[x.config.arm],color:x===d?"#315bac":"#007267",ys:[x.original[split],x.conversion[split],...points.map(z=>z[split])],ids:["parent","conversion",...points.map(z=>z.round)].map(i=>x.id+"/"+i)}
 });
 const labels=["Parent","Q4",...lines[0].ys.slice(2).map((_,i)=>"R"+(i+1))];
 return art(f.split+" recovery · seed "+r.config.seed,'<p class="small">Whole answers correct out of '+den+'. Parent and Q4 share the same questions. '+(split==="fresh"?"Each subsequent round uses a new panel.":"The panel stays fixed.")+"</p>"+plot(lines,labels,[0,den],0)+'<details><summary>Point values</summary>'+table(["Carry",...labels],lines.map(s=>[s.name,...s.ys]))+'</details>');
}
function compare(runs){
 const rows=runs.map(rowData);
 displayed=rows;
 if(!rows.length)return art("No measurements match","<p>Reset filters for the CPU fixtures. The 30M study is pending.</p>");
 const armRows=rows.filter(x=>x.arm===f.arm&&x.eligible);
 const selected=runs.find(x=>x.config.arm===f.arm&&x.rounds.length);
 let summary=Object.keys(arms).map(k=>{
   let xs=rows.filter(r=>r.arm===k), ps=xs.filter(r=>r.eligible);
   const number=ps.length;
   return [trigger("arm",k,arms[k]),number?ps.map(x=>x.seed).join(", "):"Pending",number?fmt(mean(ps.map(x=>x.frozen)),1):"—",number?fmt(mean(ps.map(x=>100*x.fresh/x.fresh_n)),2):"—",number?delta(mean(ps.map(x=>x.fresh_delta_pp))):"—",number?fmt(mean(ps.map(x=>x.always)),1):"—",number?ps[0].carry_bytes.toLocaleString("en-US"):"—"]
 });
 const matched=armRows.length=== (f.seed==="All"?3:1);
 let html='<div class="metrics">'+tile("Selected correction",arms[f.arm],armRows.length+" matched seeds")+tile("Fresh change vs direct",matched?delta(mean(armRows.map(r=>r.fresh_delta_pp)))+" pp":"Incomplete","Equal weight per matched seed")+tile("Correction state",armRows.length?(armRows[0].carry_bytes/1024).toFixed(2)+" KiB":"Pending","Payload and group scales")+'</div>';
 if(rows.some(x=>!x.eligible)||!matched)html+='<div class="warn">Only matched completed pairs enter comparisons. '+esc([...new Set(rows.map(x=>x.reason).filter(Boolean))].join(" · ")||"Missing same-seed observation. Finish this arm before comparing it.")+'</div>';
 if(selected){
 let last=selected.rounds[Math.min(+f.horizon,selected.rounds.length)-1],s=last.storage;
 html+='<div class="grid">'+curve(selected)+art("Where memory goes",'<small>Tensor payload in bytes · seed '+selected.config.seed+' · round '+last.round+'</small>'+[["Q4 codes",s.weight_codes],["Weight scales",s.weight_scales],["Dense values and buffer",s.dense_and_buffer],["Correction codes",s.carry_codes],["Correction scales",s.carry_scales],["AdamW moments",s.moments],["Serialized checkpoint",last.checkpoint_bytes]].map(([k,n])=>line(k,n.toLocaleString("en-US"))).join("")+'<small>Checkpoint includes metadata. No measured accelerator peak.</small>')+'</div>';
 }
 html+=art("Precision comparison",'<p>Choose a carry format. Frozen and always-correct counts are means out of 24. Fresh accuracy averages '+(16*Number(f.horizon))+' questions per seed. Each difference uses its own matched direct run.</p>'+table(["Carry","Matched seeds","Frozen","Fresh %","Delta pp","Always","Carry bytes"],summary));
 html+=art("Per-seed measurements",'<p>Compare the parent with Q4 to isolate conversion. Lost and retained refer to the previous frozen panel. Select a round for raw measurements.</p>'+table(["Carry","Seed","Round","Parent","Q4","Frozen","Fresh","Delta pp","Familiar","Lost","Retained","Gained"],
 rows.map(r=>[arms[r.arm],r.seed,r.round?trigger("measure",r.config+"/"+r.round,r.round):"Pending",r.parent,r.converted,r.frozen??"—",r.fresh+"/"+r.fresh_n,delta(r.fresh_delta_pp),r.familiar??"—",r.lost??"—",r.retained??"—",r.gained??"—"])));
 if(selected){
 const r=selected.rounds[Math.min(+f.horizon,selected.rounds.length)-1];
 html+=art("Frozen errors · "+arms[f.arm]+" · seed "+selected.config.seed,'<p>Inspect all '+r.failures.length+' missed item identities. No private prompts are embedded.</p><details><summary>Show failures for round '+r.round+'</summary>'+table(["Skill","Item","Previous result"],r.failures.map(x=>[esc(x.skill),'<code>'+x.item.slice(0,20)+'</code>',r.transition.lost.includes(x.item)?"Previously correct":"Missed"]))+'</details>');
 }
 return html;
}
function trace(runs){
 const r=runs.find(x=>x.config.arm===f.arm&&x.rounds.length);
 if(!r){displayed=[];return art("No trace available","Reset filters to view completed CPU steps.")}
 const i=+f.slot,history=r.rounds.slice(0,+f.horizon);
 const row=history[Math.min(history.length,+f.point)-1];
 const g=row.group;
 displayed=g.w.map((v,i)=>({index:i,w:v,d:g.d[i],previous:g.previous[i],target:g.target[i],next:g.next[i],move:g.move[i],carry:g.carry[i],lost:g.lost[i],roundoff:g.roundoff[i],seed:r.config.seed,arm:f.arm,round:row.round,step:row.step-3,config:r.id,parent:r.config.parent,receipt:row.receipt}));
 const fields=["d","move","carry","lost"],colors=["#305caa","#007267","#a04c18","#8350a5"];
 let series=fields.map((key,j)=>({name:["Proposed","Realized","Carry","Discarded"][j],color:colors[j],ys:history.map(x=>x.group[key][i]),ids:history.map(x=>r.id+"/"+x.round)}));
 return '<div class="grid">'+art("One weight across rounds",'<p>First update per round · seed '+r.config.seed+' · '+esc(row.layer)+' · index '+i+'</p>'+plot(series,history.map(a=>"R"+a.round),null,5))+art("Observed group",line("Step",row.step-3)+line("Old scale",fmt(g.scale_before,8))+line("New scale",fmt(g.scale_after,8))+line("Group width",32)+line("Correction",arms[f.arm])+line("Largest absolute roundoff",Math.max(...g.roundoff.map(Math.abs)).toExponential(3))+trigger("measure",r.id+"/"+row.round,"Inspect entire round"))+'</div>'+art("All 32 weights in this group","<p>Signed weight units. The target includes the prior correction. Roundoff is separate from discarded information.</p>"+table(["Index","Before","Proposed","Old carry","Target","After","Realized","Carry","Discarded","Roundoff"],displayed.map(x=>[trigger("slot",x.index,x.index),...Object.values(x).slice(1,9).map(n=>fmt(n,7)),x.roundoff.toExponential(2)]),"compact"));
}
function plan(){
 displayed=data.manifest.jobs.map(x=>({seed:x.seed,arm:x.arm,residual:x.residual.format,status:x.status,bytes:x.slot_tensor_bytes_lower_bound,config:x.config}));
 return '<div class="warn">Pending independent allocation. No 30M runs submitted. No CPU score enters this cohort.</div>'+art("Continuation budget",'<p>18 continuations · 288 rounds · 18,432 updates · 589,824 example presentations. Quarter rate 0.0001375. The parent and its conversion are measured separately.</p><p>Two checkpoint slots across all jobs need at least '+fmt(data.manifest.resources.two_slots_lower_bound_bytes/2**30)+' GiB for tensors. Timing and peak accelerator memory await measurement.</p><a href="plan.json">Validated campaign manifest</a>')+art("Pending comparisons",table(["Arm","Seed","Status","Slot lower bound, MiB"],displayed.map(x=>[x.arm+" · "+x.residual,x.seed,x.status,fmt(x.bytes/2**20)])))
}
function render(){
 const v=f.view;
 history.replaceState(null,"","#"+new URLSearchParams(f));
 $("#version").textContent="Offline / "+data.build;
 $("#stamp").textContent=data.snapshot.slice(0,16);
 all("nav button").forEach(b=>{b.classList.toggle("active",b.dataset.view===v);b.setAttribute("aria-pressed",String(b.dataset.view===v))});
 const extra=extraView(v);
 const isRun=["compare","trace"].includes(v);
 if(!extra)$("#intro").innerHTML=v==="plan"?badge("Proposed GPU campaign","30.48M continuation plan","The matched study starts from each seed’s own round-256 checkpoint."):badge("Synthetic CPU fixture · 13,408 parameters",v==="trace"?"Where did the update go?":"What survives Q4 rounding?",v==="trace"?"A signed trace from an actual optimizer update. Select a weight and a round.":"The same Q4 weights and AdamW rule start every arm. Only the saved rounding correction changes. Two synthetic skills, exploratory results.");
 $("#filters").innerHTML=extra+(isRun?select("arm","Correction")+select("seed","Seed")+select("horizon","Through round")+(v==="trace"?select("point","Trace round")+select("slot","Weight"):select("split","Curve"))+select("status","Run status"):'')+'<div class="actions"><button id="reset">Reset</button><button id="csv">Export CSV</button><button id="manifest">Manifest</button><button id="print">Print</button></div>'+(isRun?'<details><summary>Study and hardware filters</summary><div class="filters">'+Object.entries({study:"Study",model:"Model",stage:"Stage",params:"Parameters",active:"Active parameters",hardware:"Hardware",schedule:"Schedule"}).map(([k,n])=>select(k,n)).join("")+'</div></details>':'');
 $("#screen").innerHTML=(data.excluded.length?'<div class="warn">Quarantined '+data.excluded.length+' · '+esc(data.excluded.map(x=>x.reason).join(" · "))+'</div>':"")+(v==="triage"?triage():v==="map"?researchMap():v==="history"?archive():v==="plan"?plan():v==="trace"?trace(chosen()):compare(chosen()))+'<div id="evidence"></div>';
 $("#csv").disabled=!displayed.length;
}
function change(k,val){if(k==="arm"||k==="slot")val=String(val);f[k]=val;if(+f.point>+f.horizon)f.point=f.horizon;render()}
document.addEventListener("change",e=>{let t=e.target;if(t.matches("select")){const open=$(".filters details")?.open;change(t.id,t.value);if(open&&$(".filters details"))$(".filters details").open=true;$("#"+t.id)?.focus()}});
document.addEventListener("click",e=>{
 const b=e.target.closest("button,[data-measure]");if(!b)return;
 if(b.dataset.goto){f.view="map";f.family=f.milestone=f.section=f.evidenceClass="All";change("query",b.dataset.goto);$("#query").focus();return}
 if(b.dataset.measure)return evidence(b.dataset.measure);
 for(const k of ["view","arm","slot","cell"])if(b.dataset[k])return change(k,b.dataset[k]);
 if(b.id==="reset"){f={...defaults,view:f.view};render()}
 if(["csv","manifest"].includes(b.id))exportData(b.id==="csv");
 if(b.id==="print")window.print()
});
document.addEventListener("keydown",e=>{
 if(e.key==="Enter"&&e.target.dataset.measure)return evidence(e.target.dataset.measure);
 if(e.target.matches("select,input,textarea")||e.altKey||e.metaKey||e.ctrlKey)return;
 if(["ArrowRight","ArrowLeft"].includes(e.key)){e.preventDefault();change("view",views[(views.indexOf(f.view)+(e.key==="ArrowRight"?1:-1)+views.length)%views.length])}
});
render();
