function researchMap(){
 const query=f.query.trim().toLowerCase();
 displayed=data.research.filter(r=>
    (f.family==="All"||f.family===r.family) && (f.milestone==="All"||f.milestone===r.stage) &&
    (f.section==="All"||f.section===r.section) &&
    (f.evidenceClass==="All"||f.evidenceClass===r.evidence) &&
    (/^[0-9]+$/.test(query)?r.id===Number(query):
        Object.values(r).join(" ").toLowerCase().includes(query)));
 const total=displayed.length;
 const cards=displayed.map(r=>'<article class="topic"><div class="line"><span class="tag">'+esc(r.family)+" · "+esc(r.stage)+'</span><span class="pill">'+esc(r.evidence)+'</span></div>'+
 '<h2>'+r.id+' · '+esc(r.category)+'</h2><p>'+esc(r.hypothesis)+'</p><b>First experiment</b><p>'+esc(r.experiment)+'</p><b>Explorer evidence</b><p>'+esc(r.explorer)+'</p><b>Acceptance check</b><p>'+esc(r.acceptance)+'</p><details><summary>Local protocol and related studies</summary><p>'+esc(r.test)+' '+esc(r.check)+'</p><p>'+esc(r.studies||"No dedicated study specified")+'</p></details>'+
 '<small>'+esc(r.origin)+'</small><div class="connections">Related '+r.related.split(",").map(x=>trigger("goto",x,x)).join(" ")+'</div></article>');
 return '<p role="status">'+total+' of '+data.research.length+' categories · Nine families. Archive, CPU, P4 and RTX indicate partial evidence only. Select a related number to follow a connection.</p>'+
 (total?'<div class="topics">'+cards.join("")+'</div>':art("No matching categories","Clear the search or reset your filters."));
}
function archive(){
 const h=data.historical;
 const cols=["batch","low32","high32","low48","high48","phase32","phase48","interaction"];
 if(f.archivePanel==="Matrix"){
   displayed=h.matrix;
   return art("Rebuilt precision matrix",'<p>'+h.rounds+' round rows and '+h.skills+' skill rows reproduced '+displayed.length+' published summaries. Windows and seed sets differ. Throughput is in tokens per second and memory is in MiB. A one-round screen is descriptive.</p>'+
    table(Object.keys(displayed[0]),displayed.map(x=>Object.values(x).map(v=>typeof v==="number"&&!Number.isInteger(v)?fmt(v):esc(v)))));
 }
 if(f.archivePanel==="Lookup"){
   displayed=Object.entries(h.lookup).map(([mode,r])=>({mode,...r}));
   return art("Lookup · changing only the key",'<p>Each table has six queries. Constant means the first predicted character stayed the same across the six. Original probabilities and individual table transcripts are unavailable here. These sums remain provisional.</p>'+
    table(["Mode","Tables","Constant","Correct initials","All six"],displayed.map(x=>[esc(x.mode),x.tables,x.constant,x.correct_initial+" / "+(x.tables*6),x.all_six])));
 }
 const metric=f.archivePanel;
 const valid=h.cycles.filter(r=>r.metrics[metric]);
 displayed=valid.map(r=>({seed:r.seed,metric,first:r.first,last:r.last,...Object.fromEntries(cols.map(c=>[c,r.metrics[metric][c]]))}));
 const missing=h.cycles.filter(x=>x.missing.length).map(x=>'<div class="warn">Seed '+x.seed+' excluded. Missing '+esc(x.missing.join(", "))+'.</div>').join("");
 return '<div class="metrics">'+tile("Paired seeds",valid.length+" / "+h.cycles.length,"Rounds 257–272")+tile("Fixed batch effect",fmt(mean(displayed.map(x=>x.batch)),4),"48/16 minus 32/32")+tile("Phase interaction",fmt(mean(displayed.map(x=>x.interaction)),4),"High minus low, 48/16 minus 32/32")+'</div>'+missing+
 art("Paired differences",'<p>Units are answers. Fresh is out of 168. Frozen exact and final are out of 675. Lost counts prior correct answers missed. Low and high compare the starting phase against the fixed rate in the same pattern. The last two phase columns subtract low-first from high-first. Original per-step logs and matching digests remain unknown.</p>'+
 table(["Seed","Batch","Low 32","High 32","Low 48","High 48","Phase 32","Phase 48","Interaction"],displayed.map(r=>[r.seed,...cols.map(c=>fmt(r[c],4))])))+
 art("Underlying counts and requested schedules",'<p>Every schedule requests 1,024 updates and 32,768 presentations. Rates below are reconstructed. The residual continuation uses a different rate.</p>'+
 table(["Mode","Batch","First rate","Next rate",...valid.map(x=>"Seed "+x.seed)],Object.entries(h.schedule).map(([mode,r])=>[esc(mode),r.batch.join("/"),fmt(r.first,8),fmt(r.second,8),...valid.map(x=>fmt(x.metrics[metric].values[mode],4))])));
}
function extraView(v){
 if(v==="triage"){
    $("#intro").innerHTML=badge("30M research · CPU, P4, RTX 3070 and Blackwell","Fast screens","Start with shared diagnostics. Inspect measured depth, direction and lock effects separately from pending studies.");
    if(["Q4 training","Q1 Q2 Q4","Q3 sums"].includes(f.panel))return select("panel","Show")+select("sample","Seed");
    if(f.panel==="Learned loops")return select("panel","Show")+select("sample","Seed")+select("loopPanel","Assessment");
    if(f.panel==="Signed scores")return select("panel","Show")+select("sample","Seed")+select("scoreRound","Round")+select("scoreSplit","Panel");
    if(f.panel==="Frozen loops")return select("panel","Show")+select("sample","Seed");
    if(f.panel==="Attention heads")return select("panel","Show")+select("sample","Seed")+select("headArm","Inspect arm")+select("headRound","Round, 0 is parent")+select("headPass","Pass")+select("headView","Matrix");
    return select("panel","Show")+(f.panel==="Weight formats"?select("period","Window"):f.panel==="Lookup keys"?select("tableMode","Rows"):f.panel==="Queue"?select("wave","Work type")+select("gate","Scope %"):["Row swaps","Directions","Dense learning","P4 training","Rate and depth","Bit sensitivity","Recurrent sensitivity"].includes(f.panel)?select("sample","Seed"):"");
 }
 if(v==="map"){
    $("#intro").innerHTML=badge("SSS research program · nine families","Research map","Each category has a hypothesis, a first controlled experiment and a result that could challenge it. Numbers stay fixed across studies.");
    return '<label>Search by number or text<input type="search" id="query" maxlength="96" value="'+esc(f.query)+'" placeholder="Try 61 or gradient"></label>'+select("family","Family")+select("milestone","Stage")+select("section","Theme")+select("evidenceClass","Evidence");
 }
 if(v==="history"){
    $("#intro").innerHTML=badge("Archived results · 94cff2d","Historical evidence","Inspect matched batch and phase effects, the precision matrix and the lookup diagnostic. No new training is included.");
    return select("archivePanel","Archived measure");
 }
 return "";
}
document.addEventListener("input",e=>{
 if(e.target.id!=="query")return;
 const at=e.target.selectionStart;
 f.query=e.target.value;
 render();
 $("#query").focus(); $("#query").setSelectionRange(at,at);
});

function triage(){
 if(["Q4 training","Q1 Q2 Q4","Q3 sums"].includes(f.panel))return scratchTraining();
 if(f.panel==="Learned loops")return learnedLoops();
 if(f.panel==="Signed scores")return signedScores();
 if(f.panel==="Frozen loops")return frozenLoops();
 if(f.panel==="Attention heads")return attentionPilot();
 if(f.panel==="Q4 correction")return carryPilot();
 if(f.panel==="Row swaps")return rowPilot();
 if(f.panel==="Weight formats")return formatPilot();
 if(f.panel==="Lookup keys")return lookupPilot();
 if(f.panel==="Dense learning")return densePilot();
 if(f.panel==="Rate and depth")return ratePilot();
 if(f.panel==="Recurrent sensitivity")return sensitivityPilot();
 if(f.panel==="P4 training")return depthPilot();
 if(f.panel==="Rule evidence")return rulePilot();
 if(f.panel==="Bit sensitivity")return bitPilot();
 const lab=data.pilots;
 if(f.panel==="Directions"){
   const run=lab.directions.find(r=>r.seed===Number(f.sample));
   const grid=run.grid;
   displayed=grid.map(x=>({seed:run.seed,adam:x.adam,sgd:x.sgd,loss:x.loss,first:x.per_example[0],second:x.per_example[1],predicted_first:x.predicted_delta[0],predicted_second:x.predicted_delta[1],batch:run.batch,initial:run.parent}));
   const vals=grid.map(r=>r.loss),lo=Math.min(...vals),hi=Math.max(...vals),axis=[-.25,0,.25,.5,1];
   const cell=(x,y)=>{
     const i=grid.findIndex(r=>r.adam===x&&r.sgd===y),loss=grid[i].loss;
     const a=(loss-lo)/(hi-lo||1);
     return '<button class="lossCell" aria-label="AdamW '+x+' SGD '+y+' loss '+fmt(loss,3)+'" aria-pressed="'+(i===+f.cell)+'" style="background:hsl('+(175-148*a)+' 58% '+(86-14*Math.abs(.5-a))+'%)" data-cell="'+i+'">'+(loss===lo?"Best ":"")+fmt(loss,3)+'</button>';
   };
   const r=displayed[+f.cell],base=displayed.find(x=>x.adam===0&&x.sgd===0);
   return '<div class="grid">'+art("Training loss on two examples",'<p>One 30M initialization. Rows scale AdamW and columns scale the negative gradient. Select a cell. Lower is better.</p>'+table(["AdamW / SGD",...axis],axis.map(a=>[a,...axis.map(b=>cell(a,b))])))+
   art("Selected proposal",line("AdamW",r.adam)+line("SGD",r.sgd)+line("Loss",fmt(r.loss,5))+line("Measured change",delta(r.loss-base.loss))+line("First example, predicted",delta(r.predicted_first))+line("First example, actual",delta(r.first-base.first))+line("Second example, predicted",delta(r.predicted_second))+line("Second example, actual",delta(r.second-base.second))+'<small>Local linear predictions can fail on large steps. All 25 candidates used training examples only.</small>')+'</div>'+
   art("Same two gradients at lower precision",table(["Format","Pair storage, MiB","Cosine","Difference from FP32"],run.compression.map(x=>[x.bits===32?"FP32":"Q"+x.bits,fmt(x.pair_bytes/2**20,3),fmt(x.cosine,6),fmt(x.cosine-run.compression[0].cosine,6)]))+'<p>Per-group scales included. These are payloads, with decoded workspace excluded. CSV exports the grid.</p>');
 }
 if(f.panel==="Depth"){
  displayed=lab.depth.rows.map(r=>({T:r.t,K:r.k,forward:r.blocks,backward:r.differentiated,saved_bytes:r.saved_nonparameter_storage,cosine:r.agreement?.all.cosine??null,opposite:r.agreement?.all.opposite??null,before:r.objective,after:r.after,forward_seconds:r.forward_s,backward_seconds:r.backward_s}));
  return art("One batch · eight shared blocks",'<p>The original model has 30,482,944 parameters. Saved storage counts nonparameter tensors held by the backward graph. The 64-pass reference gradient is unmeasured.</p>'+table(["T","K","Block calls","With gradient","Saved MiB","Cosine vs full","Opposite signs","Loss before","Loss after"],displayed.map(x=>[x.T,x.K,x.forward,x.backward,fmt(x.saved_bytes/2**20),fmt(x.cosine,3),x.opposite?.toLocaleString("en-US")??"—",fmt(x.before,3),fmt(x.after,3)])));
 }
 if(f.panel==="Protection"){
   displayed=lab.projection.flatMap(r=>r.trace.map(t=>({arm:r.arm,restart:r.restart,...t})));
   return art("Attention output · layer one",'<p>One matrix with 262,144 weights. The other layers remain trainable. A protected code is a storage guarantee. The rest of the network can still change behavior.</p>'+table(["Arm","Step","Changed","Blocked","Scale changes","Lock violations","Movement norm","Split replay"],displayed.map(r=>[esc(r.arm),r.step,r.changed,r.blocked,r.scale_changes,r.protected_violations,fmt(r.movement,4),r.restart?"Exact":"Failed"])));
 }
 displayed=data.research.filter(r=>f.wave==="All"||f.wave===r.wave);
 const names=[...new Set(displayed.map(r=>r.group))];
 const chosen=lab.steps[f.gate];
 return '<div class="metrics">'+tile("Categories",displayed.length,"Of "+data.research.length+" in the register")+tile("Shared experiment groups",names.length,"Reuse data and computation")+tile("Scope requested",f.gate+"%","A planning target, independent of accuracy")+'</div>'+art("Evidence required at this scope",'<p>'+esc(chosen)+'. Coverage of one group never certifies all related categories.</p>')+
 names.map(n=>{
  const rs=displayed.filter(x=>x.group===n);
  return art(n,'<span class="pill">'+esc(rs[0].wave)+'</span><p>'+esc(rs[0].probe)+'</p><div class="links">'+rs.map(r=>trigger("goto",r.id,r.id+" · "+r.category)).join(" ")+'</div>');
 }).join("");
}

function depthPilot(){
 const pilot=data.pilots.p4;
 const runs=pilot.filter(r=>r.seed===Number(f.sample));
 const colors=["#245d99","#ac471a","#007666"];
 const curve=(field,title,limit)=>{
  const series=runs.map((r,i)=>({name:"T"+r.depth.forward+" K"+r.depth.backward,color:colors[i],ys:r.rounds.map(row=>row[field]),ids:r.rounds.map(row=>"p4/"+row.candidate)}));
  return art(title,plot(series,["Round 1","Round 2","Round 3"],[0,Math.max(limit,Math.ceil(Math.max(...series.flatMap(s=>s.ys))))],limit===3?2:0));
 };
 const names=["One pass","Two passes, last backward","Two passes, both backward"];
 const legend=names.map((n,i)=>'<span class="swatch" style="background:'+colors[i]+'"></span>'+n).join(" &nbsp; ");
 displayed=runs.flatMap(r=>r.rounds.map(row=>({seed:r.seed,T:r.depth.forward,K:r.depth.backward,...Object.fromEntries(Object.entries(row).filter(([key])=>key!=="skills"))})));
 const cells=displayed.map(x=>[x.T,x.K,trigger("measure","p4/"+x.candidate,x.round),x.exact,x.fresh,x.retained,x.lost,x.gained,fmt(x.validation_loss,3),fmt(x.training_tps,0),fmt(x.decode_tps,1),fmt(x.peak/2**20,0)]);
 const tests=runs.flatMap((r,i)=>r.transfer.probes.map(q=>[r.depth.forward,r.depth.backward,q.loops,q.keys.constant_tables+" / 6",q.keys.first+" / 36",q.keys.exact+" / 36",Object.values(q.chains).reduce((s,c)=>s+c.exact,0)+" / 18"]));
 const summaries=names.map((name,i)=>{
  const r=pilot.filter(x=>x.depth.forward===runs[i].depth.forward&&x.depth.backward===runs[i].depth.backward);
  return [name,...r.map(x=>x.rounds[2].exact),fmt(mean(r.map(x=>x.rounds[2].exact))),fmt(mean(r.map(x=>x.rounds[2].fresh)))];
 });
 return '<p>'+legend+'</p><div class="grid">'+curve("exact","Frozen exact · out of 675",40)+curve("validation_loss","Validation loss · lower is better",3)+'</div>'+
 art("Round three across all initializations",'<p>Exploratory. The same frozen questions are reused. All runs started from scratch. A poor start cannot prove a learning ceiling.</p>'+table(["Training","4201","4202","4203","Mean / 675","Fresh / 168"],summaries))+
 art("Whole answers and resource use · seed "+f.sample,'<p>Choose a round for all 21 skills. T counts forward loops and K counts loops with gradients. Rates are tokens per second. Peak is allocated MiB.</p>'+table(["T","K","Round","Frozen","Fresh","Retained","Lost","Gained","Val. loss","Train","Decode","Peak"],cells))+
 art("Do extra passes help on new queries?",'<p>Diagnostic only. There are two queries at each of nine sampled distances from 1 through 128 hops. Each table has six distinct target initials. Constant counts how often all initial predictions were identical.</p>'+table(["Train T","Train K","Test T","Constant","First right","Lookup exact","Chain exact"],tests))+
 '<a href="depth-study.json">All measurements, per-skill details and diagnostic probabilities</a>';
}
function pilotEvidence(hash,runs=data.pilots.p4){
 const run=runs.find(r=>r.rounds.some(x=>x.candidate===hash));
 if(!run)return;
 const row=run.rounds.find(x=>x.candidate===hash);
 $("#evidence").innerHTML=art("Seed "+run.seed+" · round "+row.round+" · T"+run.depth.forward+" K"+run.depth.backward+(run.depth.peak_lr?" · peak rate "+run.depth.peak_lr:""),
 '<p>Parent <code>'+esc(run.initial)+'</code></p><p>Candidate <code>'+esc(hash)+'</code></p>'+
 table(["Skill","Frozen","Fresh"],Object.entries(row.skills).map(([k,v])=>[esc(k),v.exact+" / "+v.frozen,v.fresh+" / "+v.total])));
 $("#evidence").scrollIntoView({block:"nearest"});
}

function rulePilot(){
 const names={ambiguous:"Redundant",distinguishing:"Distinguishing",contradiction:"Contradictory"};
 displayed=data.pilots.rules;
 const result=displayed.map(r=>[names[r.condition],r.survivors/r.episodes,r.correct+" / "+r.checks,r.changed,r.abstained,r.suffix_exact,r.posterior_bits===null?"Undefined":fmt(r.posterior_bits/r.checks,3)]);
 const costs=displayed.map(r=>[names[r.condition],r.eager,r.lazy,r.table_bytes,r.survivors?r.program_bytes:"No candidates",r.suffix_bytes]);
 return art("When does one observation change the answer?",
 '<p>This symbolic baseline knows 48 possible formulas. Two examples leave three competing continuations. Change only the third observation, then ask for eight unseen values per formula. These are synthetic reference calculations, separate from neural training.</p>'+
 table(["Third example","Rules left","Forced exact","Revised","Abstained","Trigram exact","Posterior bits / answer"],result))+
 art("What did the reference retain?",
 '<p>Across 48 episodes. Counts cover linear prefix and bend checks, independent of wall time. Bytes measure the serialized state. Each decoder is supplied in advance. A lookup table has no matching entry on any new input.</p>'+
 table(["Third example","Eager checks","Lazy checks","Table bytes","Survivor bytes","Trigram bytes"],costs))+
 art("Interpreting the controls","<p>Redundant evidence leaves all three rules possible. A forced guess breaks ties toward the lowest number. Distinguishing evidence leaves one solution inside the supplied family. A contradiction eliminates every candidate, so prediction cost is undefined. The 384 answers within a condition share examples and rules.</p>");
}

function bitPilot(){
 const records=data.pilots.bits, selected=records.find(r=>r.seed===Number(f.sample));
 const summary=["gradient","random","low"].map(method=>{
  const xs=records.flatMap(r=>r.rows.filter(t=>t.method===method));
  return [method,xs.length,xs.filter(x=>x.measured<0).length,xs.filter(x=>x.validation<0).length,xs.filter(x=>x.predicted*x.measured>0).length,xs.reduce((a,x)=>a+x.changed,0)];
 });
 displayed=selected.rows.map(({by_panel,...t})=>({seed:selected.seed,source:selected.source,converted:selected.converted,...t,...by_panel}));
 const detail=displayed.map(t=>[t.bit,t.method,t.group,t.slot,t.alternatives,fmt(t.predicted*1e6,2),fmt(t.measured*1e6,2),fmt(t.validation*1e6,2),t.gained,t.lost]);
 return art("Do training gradients predict a useful bit change?",
 '<p>Three 30M models trained for three rounds. One Q4 attention matrix per copy. Each intervention starts from the same converted state for that seed. A negative change means lower loss. Sign agreement is measured on the practice examples.</p>'+
 table(["Selection","Edits","Practice improved","Validation improved","Sign agreed","Validation tokens changed"],summary))+
 art("One flip at a time · seed "+f.sample,
 '<p>All changes in millionths of mean answer loss. Bit 0 is the least significant. Alternatives have the same scale, bit position and movement direction. Low selects the smallest absolute predicted effect. Each edit was reverted before the next.</p>'+
 table(["Bit","Selection","Group","Slot","Alternatives","Predicted","Practice","Validation","Gained","Lost"],detail))+
 art("Separate cost of converting one matrix",table(["Panel","Loss change"],Object.entries(selected.conversion_delta).map(([k,v])=>[esc(k),fmt(v,7)]))+
 '<p>Checkpoint <code>'+esc(selected.source)+'</code></p><p>Converted <code>'+esc(selected.converted)+'</code></p>');
}

function sensitivityPilot(){
 const panel=data.pilots.sensitivities.find(r=>r.seed===Number(f.sample));
 const {records,explained,...shared}=panel;
 const methods=[["pca","Principal","#007666"],["isotropic","Random","#ac471a"],["coordinates","Coordinates","#245d99"]];
 const ranks=[1,2,4,8];
 displayed=records.map(r=>({...shared,...r,fit_fraction:r.method==="pca"?explained.slice(0,r.rank).reduce((a,b)=>a+b,0):null}));
 const graph=(title,transform,range,places)=>art(title,plot(methods.map(([key,name,color])=>{
  const subset=displayed.filter(r=>r.method===key);
  return {name,color,ys:subset.map(transform),ids:subset.map(r=>"jvp/"+r.method+"/"+r.rank)};
 }),ranks.map(n=>n+" probe"+(n===1?"":"s")),range,places));
 return '<p>Two passes through a trained 30M model. The last pass alone misses part of the gradient. A higher recovered fraction means a closer match to differentiating both passes. Each point tests one matrix on four practice examples.</p>'+
 '<div class="grid">'+graph("Missing squared error removed, %",r=>100*r.recovered,[0,50],1)+
 graph("Practice loss decrease after one trial step",r=>-r.delta,[0,Math.max(-panel.full_delta,...records.map(r=>-r.delta))*1.05],4)+'</div>'+
 art("Matched steps · seed "+panel.seed,'<p>Loss decrease from the last pass alone was '+fmt(-panel.short_delta,6)+'. Both passes gave '+fmt(-panel.full_delta,6)+'. All trial changes were reverted. The basis fit and controls took '+fmt(panel.fit_seconds)+' seconds. Both reverse measurements together took '+fmt(panel.reverse_seconds)+' seconds.</p>'+
 table(["Directions","Count","Recovered %","Loss decrease","JVP seconds","Basis MiB","Max error"],displayed.map(r=>[esc(r.method),trigger("measure","jvp/"+r.method+"/"+r.rank,r.rank),fmt(100*r.recovered,5),fmt(-r.delta,7),fmt(r.seconds),r.basis_bytes/2**20,r.max_error.toExponential(2)])))+
 '<p>Probes ran on one CPU thread. Both controls are close to zero on the first plot. The table separates overlapping points. No model was trained during this diagnostic.</p><a href="directions-jvp.json">All three seeds and basis spectra</a>';
}

function sensitivityEvidence(key){
 const [,method,rank]=key.split("/");
 const row=displayed.find(r=>r.method===method&&r.rank===Number(rank));
 if(!row)return;
 $("#evidence").innerHTML=art("Seed "+row.seed+" · "+row.method+" · "+row.rank+" directions",
 '<p>Checkpoint <code>'+esc(row.source)+'</code></p><p>Practice panel <code>'+esc(row.items)+'</code></p><p>Matrix '+esc(row.matrix)+' · step length '+fmt(row.radius,7)+' · starting loss '+fmt(row.initial_loss,6)+'</p>'+
 (row.fit_fraction==null?'':'<p>'+fmt(100*row.fit_fraction,3)+'% of variation in the fit examples and '+fmt(100*row.recovered,3)+'% of missing squared error on separate examples.</p>'));
 $("#evidence").scrollIntoView({block:"nearest"});
}

function ratePilot(){
 const {runs,by_seed,mean:overall}=data.pilots.rates;
 const sample=runs.filter(r=>r.seed===Number(f.sample)).sort((a,b)=>a.depth.backward-b.depth.backward||b.depth.peak_lr-a.depth.peak_lr);
 const colors=["#8e421b","#cc7b00","#25548c","#037968"];
 const chart=(field,title,minimum)=>art(title,plot(sample.map((r,i)=>({
  name:"K"+r.depth.backward+" "+(r.depth.peak_lr===0.00055?"original":"quarter"),color:colors[i],
  ys:r.rounds.map(x=>x[field]),ids:r.rounds.map(x=>"rate/"+x.candidate)
 })),["Round 1","Round 2","Round 3"],[0,Math.max(minimum,...displayed.map(x=>x[field]))],1));
 displayed=sample.flatMap(r=>r.rounds.map(({skills,...row})=>({
  seed:r.seed,peak_lr:r.depth.peak_lr,T:r.depth.forward,K:r.depth.backward,...row
 })));
 const effect=({seed,k1_change,k2_change,interaction})=>[seed??"Equal mean",delta(k1_change),delta(k2_change),delta(interaction)];
 const cells=displayed.map(x=>[x.K,x.peak_lr,trigger("measure","rate/"+x.candidate,x.round),x.fresh,x.exact,x.retained,x.lost,x.gained,fmt(x.train_loss,3),fmt(x.validation_loss,3),fmt(x.training_tps,0),fmt(x.peak/2**20,1)]);
 return '<p>Two forward passes through eight blocks. K1 learns through the final pass. K2 learns through both. The peak rate drops from 0.00055 to 0.0001375. All four models start from the same weights within each seed.</p>'+
 '<div class="grid">'+chart("fresh","Fresh answers · out of 168",12)+chart("exact","Frozen answers · out of 675",40)+'</div>'+
 art("Does the lower rate help more with K1?",'<p>Average fresh answers per round at quarter rate minus the original rate. The difference is the K1 change minus the K2 change. Each seed contributes three dependent rounds. Exploratory scratch training on one RTX 3070.</p>'+
 table(["Seed","K1 change","K2 change","Difference"],[...by_seed.map(effect),effect(overall)]))+
 art("All twelve rounds · seed "+f.sample,'<p>Choose a round to see all skills. Item transitions refer to the frozen panel. The export contains the selected seed.</p>'+
 table(["K","Peak rate","Round","Fresh","Frozen","Kept","Lost","Gained","Train loss","Val. loss","Tokens/s","Peak MiB"],cells))+
 '<a href="rate-study.json">All rounds, per-skill measurements and paired effects</a>';
}

function densePilot(){
 const panel=data.pilots.dense;
 const sample=panel.rows.filter(r=>r.seed===Number(f.sample));
 displayed=sample.map(({skills,...rest})=>rest);
 const plotSeries=(key,label,color,scale)=>({
  name:label,color,ys:sample.map(r=>r[key]*scale),ids:sample.map(r=>"dense/"+r.seed+"/"+r.end)
 });
 const labels=sample.map(r=>String(r.end));
 const last=panel.decisions.at(-1);
 const cells=sample.map(r=>[trigger("measure","dense/"+r.seed+"/"+r.end,r.end),fmt(r.exact),fmt(r.fresh),fmt(r.retained),fmt(r.lost),fmt(r.train_loss,4),fmt(r.validation_loss,4),fmt(r.tokens/1e6,1),fmt(r.seconds/60,1)]);
 return '<p>Adaptive curriculum · 30.48M dense · 512 rounds. Each point covers the preceding 32 rounds including the labeled round. Choose any point for all 21 skills. The plateau test uses its own longer windows.</p>'+
 '<div class="grid">'+art("Mean accuracy by round, %",plot([plotSeries("exact","Frozen","#245d99",100/675),plotSeries("fresh","Fresh","#007666",100/168)],labels,[0,100],1))+
 art("Mean transitions per round",plot([plotSeries("lost","Lost","#ac471a",1),plotSeries("gained","Gained","#007666",1)],labels,null,1))+'</div>'+
 art("Three-seed decision at round "+last.round,'<p>Upper bounds for improvement are '+fmt(last.exact.upper_pp)+' percentage points frozen and '+fmt(last.fresh.upper_pp)+' fresh. Both must be below one point at two consecutive checks to trigger investigation. '+(last.investigate?"Investigate the apparent plateau.":"The trigger has not fired.")+'</p>')+
 art("Seed "+f.sample+" · nonoverlapping windows",'<p>Counts and losses are means. Millions of tokens and training minutes are cumulative. Export uses this seed and window size.</p>'+
 table(["Through","Frozen / 675","Fresh / 168","Kept","Lost","Train loss","Val. loss","Tokens, M","Minutes"],cells))+
 '<p><a href="dense-rounds.csv">Round data</a> · <a href="dense-skills.csv">Skills</a> · <a href="dense-curves.svg">Accuracy, speed and loss</a> · <a href="dense-decisions.json">Decision history</a> · <a href="dense-sources.json">Origins</a></p>';
}

function denseEvidence(key){
 const [,seed,end]=key.split("/");
 const panel=data.pilots.dense;
 const r=panel.rows.find(x=>x.seed===Number(seed)&&x.end===Number(end));
 if(!r)return;
 $("#evidence").innerHTML=art("Seed "+seed+" · rounds "+r.first+" to "+end,
 '<p>Each count sums 32 rounds. Frozen questions repeat, and fresh examples vary. Source CSV digest <code>'+esc(panel.source)+'</code></p>'+
 table(["Skill","Frozen","Fresh"],Object.entries(r.skills).map(([s,pair])=>[esc(s),pair[0]+" / "+(32*(s==="needle"?35:32)),pair[1]+" / 256"])));
 $("#evidence").scrollIntoView({block:"nearest"});
}

function lookupPilot(){
 const {models,paired}=data.pilots.lookup;
 const schema=r=>r.tool?"Shown":"Absent";
 const title='<p>Each of 48 tables has six keys with distinct answer initials. Change only the question. Does the first character change, and is it right? The schema condition offers a tool description. No tool runs.</p>';
 const warning='<p class="warn">No round-32 checkpoint for seed 4203. Only 4201 and 4202 enter the paired differences. The archived round-96 diagnostic used different treatments.</p>';
 const link='<a href="same-table.json">All checkpoint hashes, counts and paired intervals</a>';
 if(f.tableMode==="Paired effects"){
  displayed=paired;
  const label={constant:"Constant first character",all_first:"Six initials right",all_exact:"Six whole answers right",distinct:"Distinct initials",changed:"Pairs with different initials",first:"Correct initials",exact:"Whole answers",correct_p:"Correct initial probability",shift:"Target probability advantage"};
  return title+warning+art("Round 128 minus round 32, per table",'<p>Signs show direction of change. The 95% intervals resample 48 tables with replacement, keeping both seeds together. They describe table variation conditional on these two models per round. Probability differences use the 0 to 1 scale.</p>'+
    table(["Schema","Measure","Change","Low","High"],displayed.map(r=>[schema(r),esc(label[r.field]),fmt(r.mean,6),fmt(r.low,6),fmt(r.high,6)])))+link;
 }
 displayed=models;
 return title+warning+art("Changing the answer versus getting it right",'<p>Constant counts tables with one prediction across all six requests. Changed counts the 15 possible key pairs per table where the predicted first character differs. Advantage is the probability of the correct initial minus its average probability on the other five queries.</p>'+
  table(["Seed","Round","Schema","Constant / 48","Changed / 720","Initial / 288","Exact / 288","All six exact / 48","Correct probability","Advantage"],displayed.map(r=>[r.seed,r.round,schema(r),r.constant,r.changed,r.first,r.exact,r.all_exact,fmt(r.correct_p,5),fmt(r.shift,6)])))+link;
}

function formatPilot(){
 const first={"All 256 rounds":1,"Final 32 rounds":225,"Round 256":256}[f.period];
 const names={fp32:"FP32",bf16:"BF16",sym8:"Symmetric 8",sym4:"Symmetric 4",q4_k:"Q4_K",mixed_k:"Mixed K"};
 displayed=data.pilots.formats.filter(r=>r.first===first);
 const original=displayed[0].weight_bytes;
 const cells=displayed.map(r=>[names[r.format],fmt(r.weight_bytes/1e6,2),fmt(100*r.weight_bytes/original,2)+"%",fmt(r.mean_exact),fmt(r.mean_lost),fmt(r.mean_gained),delta(r.mean_delta),r.changed_rounds+" / "+r.models]);
 return '<p>The same three models are replayed through round 256. Each comparison changes the stored weights used for a single evaluation. The next update still starts from the original weights.</p>'+
 art("Parameter payload and frozen answers",table(["Format","MB","FP32 share","Exact / 675","Lost","Gained","Change","Checkpoints changed"],cells)+
 '<p>Lost and gained compare each conversion with FP32 at the same checkpoint. A changed checkpoint has at least one different successful answer. Mixed K uses six bits for attention and embeddings. All formats share the BF16 autocast scorer.</p>')+
 art("Mean change in correct answers by seed",table(["Format","4201","4202","4203"],displayed.map(r=>[names[r.format],delta(r.delta_4201),delta(r.delta_4202),delta(r.delta_4203)]))+
 '<p>These payloads exclude the optimizer and runtime buffers. Timing and training memory require a separate experiment.</p><a href="formats.csv">All 4,608 measurements and 21 skill counts per row</a>');
}

function carryPilot(){
 const p=data.pilots.correction;
 displayed=p.arms;
 const ref=displayed[0],mib=n=>fmt(n/1048576,2);
 const range=(v,top)=>'<meter min="0" max="'+top+'" value="'+v+'" aria-label="Discarded error norm"></meter> '+fmt(v,5);
 return '<p class="warn">One calibration round on RTX 3070, seed 4201. The parent replay gained one answer and lost one versus Blackwell. This separate run cannot establish a preferred correction format.</p>'+
 art("What did a correction buffer buy?",'<p>After the same conversion each arm saw 2,048 practice examples and 64 AdamW updates. Gains and losses use the 168 fresh questions scored immediately after conversion as the reference.</p>'+
 table(["Carry","Extra MiB","Error lost at step 1","Fresh / 168","Gained","Lost","Frozen / 675","Round seconds","Peak MiB"],
 displayed.map(r=>[arms[r.arm],mib(r.carry_codes+r.carry_scales),range(r.lost_norm,ref.lost_norm),r.fresh,r.fresh_gained,r.fresh_lost,r.exact,fmt(r.inclusive_seconds),mib(r.peak)]))+
 '<p>The meter measures the L2 norm of discarded weight corrections over 33 matrices at the first update. Extra memory includes carry scales. Round time covers training, evaluation and checkpoint verification.</p>')+
 art("Which answers changed?",'<p>'+p.correct_in_all+' fresh answers were correct in every arm. '+p.correct_in_any+' were correct in at least one.</p>'+
 table(["Carry","Fresh gained vs direct","Fresh lost vs direct","Frozen lost vs local parent","Training tokens/s","Slot MiB"],displayed.map(r=>[arms[r.arm],r.fresh_gained_vs_D,r.fresh_lost_vs_D,r.lost_since_local_parent,fmt(r.training_tps,0),mib(r.slot_bytes)]))+
 '<p>Peak figures are PyTorch allocations. They exclude desktop graphics and other processes. Memory, throughput and timing apply only to this pilot.</p><a href="correction.json">Measured rows, provenance and resource estimate</a>');
}

function rowPilot(){
 const p=data.pilots.displacement;
 displayed=p.counts.filter(r=>r.seed===Number(f.sample));
 const counts=displayed.map(r=>[r.round,r.width,r.exact,r.wrong,r.outside,r.constant,fmt(r.exact_advantage_pp,3)]);
 const labels={exact:"Exact",wrong:"Copied another row",exact_advantage_pp:"Key advantage",initial_advantage_pp:"Initial probability advantage"};
 return '<p>Ask for all six keys in each table, then swap the top and bottom halves and ask again. Each selected seed has 576 queries per round and value length. No tool schema is shown.</p>'+
 art("Did it copy the requested value?",table(["Round","Characters","Right row","Other row","No full match","Constant initial / 96","Key advantage (pp)"],counts)+
 '<p>Key advantage compares the exact rate with the mean rate under the five wrong key assignments. Always copying a single row gives zero advantage. A full match requires the final delimiter too.</p>')+
 art("What survived the move?",table(["Round","Characters","Right both times","Same initial value","Same row position","Both in table"],displayed.map(r=>[r.round,r.width,r.copied_right_both,r.same_value,r.same_row,r.both_in_table]))+
 '<p>Right both times counts complete answers out of 288 paired questions. The last three counts use only the initial character, which identifies a unique value in the table.</p>')+
 art("All three seeds together",'<p>Mean change in percentage points from round 256 to 512 with 95% intervals over the 48 original tables. Seed variation is outside these intervals.</p>'+
 table(["Characters","Measure","Change","Low","High"],p.intervals.map(r=>[r.width,labels[r.metric],fmt(r.change.mean,3),fmt(r.change.low,3),fmt(r.change.high,3)]))+
 '<a href="displacement.json">All seeds, checkpoint hashes and intervals</a>');
}

function attentionPilot(){
 const lab=data.pilots.attention, id=Number(f.sample), round=Number(f.headRound);
 const cohort=lab.runs.filter(r=>r.config.seed===id);
 const focus=cohort.find(r=>r.config.arm===f.headArm);
 const obs=focus.observations[round], d=obs.diagnostic, m=obs.heads;
 const pass=f.headPass==="Final"?focus.config.depth-1:0;
 const divergence=f.headView==="Divergence";
 const relative=round===2?data.pilots.selectivity.find(t=>t.seed===id&&t.arm===f.headArm).passes[pass]:null;
 const pair=m[divergence?"js":"cross_entropy"][pass];
 const matrixMax=divergence?Math.log(2):Math.max(...pair.flat(),1e-8);
 const dark=(n)=>'<span class="pairShade" style="background:rgba(20,108,110,'+fmt(.035+.46*n/matrixMax,4)+')">'+fmt(n,3)+'</span>';
 const pct=n=>n==null?"pending":fmt(n*100,2)+"%";
 const base=focus.observations[0], control=cohort.find(r=>r.config.arm===(focus.config.depth===2?"H":"A")).observations[round];
 const rows=cohort.map(r=>{
   const a=r.observations[round], b=r.observations[0], q=a.diagnostic;
   return [r.config.arm===f.headArm?"<b>"+r.config.arm+"</b>":r.config.arm,esc(lab.arms[r.config.arm]),r.config.depth,q.exact,
      q.first,pct(q.p),fmt(q.advantage*100,3),a.exact,a.fresh,a.retained_other+" / "+b.retained_other, a.training?fmt(a.training.seconds):"—"];
 });
 displayed=Array.from({length:8},(_,h)=>{
   const row={seed:id,arm:f.headArm,round,pass:pass+1,head:h,depth:focus.config.depth,source:focus.config.revision,
    parent:focus.config.parent,candidate:obs.training?.candidate_sha256??data.pilots.starting_weights[focus.config.parent],complete:d.exact,total:288,
    first_correct:d.first,first_probability:d.p,first_advantage:d.advantage,frozen:obs.exact,fresh:obs.fresh,
    kept_other:obs.retained_other,prior_other:base.retained_other,entropy:m.entropy[pass][h],
    key_mass:m.key_mass[pass][h],value_mass:m.value_mass[pass][h],key_ce:m.key_ce[pass][h],
    value_ce:m.value_ce[pass][h],key_kl:m.key_kl[pass][h],muted_exact:d.muted[h]??null,
    key_share:relative?.key.share[h]??null,value_share:relative?.value.share[h]??null};
   for(let j=0;j<8;j++){row["js_"+j]=m.js[pass][h][j];row["ce_"+j]=m.cross_entropy[pass][h][j]}
   return row;
 });
 const contrasts=Object.entries(lab.contrasts).map(([k,x])=>[k[0]+" minus "+k[1],...x.seed_counts,fmt(x.pp.mean,2),fmt(x.pp.low,2)+" to "+fmt(x.pp.high,2)]);
 const identity=round===0?"Shared starting model":lab.arms[f.headArm];
 const muted=[1,2,7].map(h=>[h,d.muted[h],d.muted[h]-d.exact]);
 const keys=Object.keys(obs.skills).sort();
 const lines=keys.map(k=>{const v=obs.skills[k];return [esc(k),v.exact+" / "+v.total,v.fresh+" / 8",v.retained,v.lost,v.gained]});
 return '<div class="metrics">'+tile("Complete answers",d.exact+" / 288","Change from matched token control "+(d.exact-control.diagnostic.exact))+
  tile("Right first character",d.first+" / 288","Mean probability "+pct(d.p))+
  tile("Other skills retained",obs.retained_other+" / "+base.retained_other,"Of previously correct frozen answers")+'</div>'+
  art("Training controls · seed "+id+" · round "+round,'<p>One row per training condition. A is the single-pass control and H is the two-pass control. Initial advantage is the difference in percentage points between asking for the right key and asking for each of the other five keys.</p>'+
    table(["Arm","Training","Passes","Exact /288","First /288","First probability","Advantage, pp","Frozen /675","Fresh /168","Other 20 kept","Train s"],rows))+
  (round===2?art("Paired changes across all three seeds",'<p>Each seed column shows the change in complete answers out of 288. The 95% intervals resample 48 tables, keeping the six queries and three seeds together. They do not estimate uncertainty across new training seeds.</p>'+
    table(["Contrast","4201","4202","4203","Mean, pp","Interval, pp"],contrasts)+
    '<p>Compare D with G to test the effect of correct row labels. Compare F with I to isolate the loop that received each label. Select round zero for the starting scores.</p>'):"")+
  art("Block 4 · "+identity+" · pass "+(pass+1),"Original and muted scores use the same 48 tables. Position labels are absent from inference. The key spans two characters. The value target is its first source character."+
    table(["Head","Entropy","Key CE","Value CE","Key KL","Key mass","Value mass","Key share","Value share"],
      displayed.map(r=>[r.head,fmt(r.entropy,3),fmt(r.key_ce,3),fmt(r.value_ce,3),fmt(r.key_kl,3),pct(r.key_mass),pct(r.value_mass),pct(r.key_share),pct(r.value_share)]))+
    '<p>Mass is the fraction of all attention at the target. Share compares that target with the same field in the six rows. Equal attention gives 16.67%. Share is measured in the final round only. Entropy and cross-entropy (CE) use nats.</p>')+
  '<div class="grid">'+art(divergence?"Jensen–Shannon divergence":"Cross-entropy from row to column",
    '<p>Each cell is the mean over 288 queries. Darker cells indicate larger values. '+(divergence?"Zero means identical distributions. The maximum is ln(2) nats.":"The diagonal gives entropy. Direction matters. Color scales to this matrix.")+'</p>'+
    table(["Head",0,1,2,3,4,5,6,7],pair.map((row,h)=>[h,...row.map(dark)]),"pairGrid"))+
  art("Disable one head",'<p>Zero that head before output projection on every pass. A negative change means fewer exact answers after disabling it.</p>'+
    table(["Muted head","Exact /288","Change"],muted)+'<p>The model uses eight query heads and two shared key/value groups. A similar attention pattern cannot establish that two heads have the same function.</p>')+'</div>'+
  art("Skill retention",'<details><summary>See all 21 skills for the selected model</summary><p>Transitions compare with the previous round. Round zero compares the parent with itself.</p>'+table(["Skill","Frozen","Fresh","Kept","Lost","Gained"],lines)+'</details>')+
  '<p>Exports contain the eight displayed heads, their two matrices and the selected model’s scores. <a href="attention.json">All arms and skills</a> · <a href="selectivity.json">Final source selectivity</a></p>';
}

function frozenLoops(){
 const a=data.pilots["loop-scope"], run=a.runs.find(x=>x.seed===Number(f.sample));
 displayed=Object.entries(run.variants).map(([key,v])=>({
   seed:run.seed,condition:key,blocks:v.sequence.length,order:v.sequence.join(" "),
   correct:v.answers.frozen.exact,total:675,gained:v.answers.frozen.gained,lost:v.answers.frozen.lost,
   fresh:v.answers.fresh.exact,lookup:v.answers.lookup.exact,tps:v.tps,checkpoint:run.checkpoint,revision:a.revision
 })).sort((x,y)=>x.blocks-y.blocks);
 return art("Repeating a model trained for one pass",
   '<p>All eight blocks repeat in full mode. In inner mode only blocks 3–6 repeat. Compare equal block counts before interpreting the speed difference. This replay kept every weight fixed.</p>'+
   table(["Mode","Block calls","Exact /675","Gained","Lost","Fresh /168","Lookup /288","Tokens/s"],
   displayed.map(x=>[esc(x.condition),x.blocks,x.correct,x.gained,x.lost,x.fresh,x.lookup,fmt(x.tps,1)])))+
   art("Which blocks ran?",table(["Mode","Invocation order"],displayed.map(x=>[esc(x.condition),esc(x.order)]))+
   '<p>Speed is the median of four single-stream, uncached measurements on one RTX 3070. Compare the trained loop study separately. <a href="loop-scope.json">Open all aggregate measurements</a></p>');
}

function pointerPoint(id){
 const [,arm,n]=id.split("/"), study=pointerStudy();
 const group=study.arms[arm], round=group?.rows[Number(n)-1];
 if(!round)return;
 const replay=study.audits.find(x=>x.round===Number(n))?.arms[arm];
 $("#evidence").innerHTML=art("Loop measurement · "+arm+" · round "+n,
   '<p>Seed '+group.config.seed+' · candidate <code>'+esc(round.train.candidate_sha256)+'</code></p>'+
   '<pre>'+esc(JSON.stringify({config:group.config,round,replay},null,2))+'</pre>');
 $("#evidence").scrollIntoView({block:"nearest"});
}

function learnedLoops(){
 if(f.loopPanel==="Longer paths")return extraHops();
 const lab=pointerStudy(), split=f.loopPanel==="New tables"?"new":"fixed";
 const names={base:"Single pass",full3:"All eight",inner3:"Middle four"};
 const colors={base:"#6b5e78",full3:"#a24c1f",inner3:"#006b65"};
 const keys=Object.keys(names), labels=lab.arms.base.rows.map(x=>x.round);
 const slices={};
 for(const a of keys){
  const run=lab.arms[a];
  slices[a]=run.rows.map(x=>{
    const p=x[split], m=p.adaptive||p.one, snap=lab.audits.find(s=>s.round===x.round)?.arms[a], z=snap?.[split];
    return {arm:a,seed:run.config.seed,round:x.round,split,exact:m.exact,wrong:m.total-m.exact,net_points:m.net_points,total:m.total,
      one:p.one.exact,maximum:(p.max||p.one).exact,on_time:m.on_time??null,joint:m.joint??null,timeout:m.timeout??null,
      mean_passes:m.passes/m.total,mean_blocks:(a==="inner3"?4+4*m.passes/m.total:8*m.passes/m.total),
      one_hop:m.by_hop[1].exact,two_hop:m.by_hop[2].exact,three_hop:m.by_hop[3].exact,
      retained:m.prior?.retained??null,lost:m.prior?.lost??null,gained:m.prior?.gained??null,
      unresolved:m.prior?m.total-m.prior.retained-m.prior.lost-m.prior.gained:null,learning_net:m.prior?m.prior.gained-m.prior.lost:null,
      signed_percentage:100*m.net_points/m.total,accuracy:m.exact/m.total,
      constant_tables:z?.constant??null,changed_on_target_change:z?.different_target_changed??null,both_correct:z?.both_correct??null,
      path_and_answer:z?.path_and_answer??null,tokens:x.tokens,train_seconds:x.train_seconds,
      train_nll:x.train.nll,test_nll:m.nll,peak_training_bytes:x.train.peak_bytes,peak_evaluation_bytes:x.evaluation_peak,
      source:run.config.revision,candidate:x.train.candidate_sha256,checkpoint:snap?.checkpoint??null};
  });
 }
 displayed=keys.flatMap(k=>slices[k]);
 const key=r=>"pointer/"+r.arm+"/"+r.round;
 const lines=(field,range,subset)=>plot(subset.map(k=>({name:names[k],color:colors[k],ys:slices[k].map(r=>r[field]),ids:slices[k].map(key)})),labels,range,0);
 const point=r=>trigger("measure",key(r),r.round);
 const final=keys.map(k=>slices[k].at(-1));
 const audit=displayed.filter(r=>r.checkpoint).sort((a,b)=>a.round-b.round);
 const cell=n=>n??"—";
 return '<p>Seed '+esc(f.sample)+' · 30.48M weights · trained from scratch · 216 questions per round. Each question needs one, two or three lookups. Each new panel keeps the same held-out routing diagrams and changes their terminal values.</p>'+
  '<div class="grid">'+art("Right minus wrong",lines("net_points",[-216,216],keys)+
   '<p>One point for a correct answer, minus one for an error. Repeating one of the two terminal values on every question scores zero. Select a point to inspect the record.</p>')+
  art("Correct answer and timely stop",lines("joint",[0,216],keys.slice(1))+
   '<p>Timeouts never earn a timely stop. The single-pass control has no learned stopping rule. The horizontal axis counts training rounds.</p>')+'</div>'+
  art("Latest matched round",table(["Blocks repeated","Round","Right","Wrong","Net","Forced one","Forced max","On time","Both","Timeouts","Mean passes","Mean block calls"],
   final.map(r=>[names[r.arm],point(r),r.exact,r.wrong,delta(r.net_points),r.one,r.maximum,cell(r.on_time),cell(r.joint),cell(r.timeout),fmt(r.mean_passes),fmt(r.mean_blocks)]))+
   '<p>The two repeated models learn to predict the next address or the final value. A final value triggers a stop. One and maximum force the same trained weights to run a fixed number of passes.</p>')+
  art("Does the requested key change the answer?",
   table(["Model","Round","Constant /36 tables","Changed /324 pairs","Both right /324","Path and answer /216"],
    audit.map(r=>[names[r.arm],point(r),r.constant_tables,r.changed_on_target_change,r.both_correct,cell(r.path_and_answer)]))+
   '<p>On each table there are nine key pairs that need different answers. A change counts even when wrong. The last column requires every predicted intermediate address, the terminal character and the final output. Only independently replayed checkpoints appear here.</p>')+
  art("Round details",'<details><summary>View all '+displayed.length+' records and accuracy by path length</summary>'+
   table(["Model","Round","One /72","Two /72","Three /72","Exact","Net","Kept","Lost","Gained","Unresolved","Learning net","Tokens","Training s"],
   displayed.map(r=>[names[r.arm],point(r),r.one_hop,r.two_hop,r.three_hop,r.exact,r.net_points,cell(r.retained),cell(r.lost),cell(r.gained),cell(r.unresolved),cell(r.learning_net),r.tokens,fmt(r.train_seconds,1)]))+
   '</details><p>Retention uses matching questions on fixed tables only. <a href="'+pointerSource()+'">Open aggregate records</a></p>');
}

function extraHops(){
 const lab=pointerStudy(), audit=lab.audits.at(-1);
 if(!audit.transfer){
   displayed=[];
   return art("Beyond the training depth","<p>Pending replay for the three matched models.</p>");
 }
 const names={base:"Single pass",full3:"All eight",inner3:"Middle four"};
 displayed=audit.transfer.filter(t=>t.hops>3).map(t=>({
   seed:lab.arms[t.arm].config.seed,round:audit.round,arm:t.arm,long_chain:t.layout,short_chain:6-t.layout,hops:t.hops,limit:t.limit,
   correct:t.exact,total:t.total,continued:t.continued_beyond_three??null,on_time:t.on_time??null,timeout:t.timeout??null,
   joint:t.joint??null,path_and_answer:t.path_and_answer??null,panel:t.panel,checkpoint:audit.arms[t.arm].checkpoint
 }));
 const cell=x=>x??"—";
 return art("Does the model know to keep going?",
  "<p>These models only practiced paths up to three steps. Look at cases that require four or five. A larger allowance lets the model continue if it chooses. A forced exit cannot earn an on-time stop.</p>"+
  table(["Model","Chains","Steps needed","Allowed","Correct /72","Used 4+","On time","Timeouts","On time and correct","Path and answer"],
  displayed.map(x=>[names[x.arm],x.long_chain+" + "+x.short_chain,x.hops,x.limit,x.correct,cell(x.continued),cell(x.on_time),cell(x.timeout),cell(x.joint),cell(x.path_and_answer)]))+
  '<p>Every row contains 72 questions. Both layouts use six keys and two terminals. The longer chain now occurs more often, so compare within depth and inspect the paths. The balanced training score does not apply here. <a href="'+pointerSource()+'">Inspect all lengths</a></p>');
}

const standardNames={bf16:"BF16 control","q4-master":"Q4 + master","q4-direct":"Direct Q4","q4-stream":"Streamed Q4"};
const lowNames={bf16:"BF16 control","q1-sum4":"Direct Q1","q2-sum4":"Direct Q2","q4-sum4":"Direct Q4"};
function scratchPanel(){
 if(f.panel==="Q3 sums")return {scratchNames:{bf16:"BF16 control","q3-sum4":"Q3 · Q4 sums","q3-sum8":"Q3 · Q8 sums","q3-bf16":"Q3 · BF16 sums","q3-fp32":"Q3 · FP32 sums"},dir:"q3-256",results:data.pilots.q3};
 if(f.panel==="Q1 Q2 Q4")return {scratchNames:lowNames,dir:"low256",results:data.pilots.low,low:true};
 return {scratchNames:standardNames,dir:"q4-start256",results:data.pilots.scratch};
}
function scratchTraining(){
 const {low,scratchNames,dir,results}=scratchPanel();
 const seed=Number(f.sample), modes=Object.keys(scratchNames);
 const colors=["#244b83","#047067","#9e3c14","#794091","#865600"];
 const rows=m=>results[m].rows.filter(r=>r.seed===seed);
 const graph=(metric,range)=>plot(modes.map((mode,i)=>({
   name:scratchNames[mode],color:colors[i],
   ids:rows(mode).map(r=>"scratch/"+mode+"/"+seed+"/"+r.end),ys:rows(mode).map(r=>r[metric])
 })),rows("bf16").map(x=>x.end),range,1);
 displayed=modes.map(m=>{
   const x=results[m].endpoints.find(r=>r.seed===seed), c=results.bf16.endpoints.find(r=>r.seed===seed);
   return {...x,fresh_difference:x.fresh_mean16-c.fresh_mean16,stable_difference:x.stable16-c.stable16};
 });
 const cells=displayed.map(r=>[esc(scratchNames[r.mode]),r.exact,fmt(r.fresh_mean16),delta(r.fresh_difference),r.stable16,r.stable_difference,
    fmt(r.lost_mean16),fmt(r.peak_bytes/2**20,1),fmt(r.training_tps,0),fmt(r.decode_median,1)]);
 return '<p>30.48M parameters · full updates from scratch · 21 skills. Each point averages 32 rounds ending at the displayed round. Inspect a point to see every skill. Each method sees the same lessons and fresh probes at matching rounds.</p>'+
 '<div class="grid">'+art("Frozen answers per round · out of 675",graph("exact",[0,675]))+
 art("Fresh answers per round · out of 168",graph("fresh",[0,168]))+'</div>'+
 art("Round 256 · seed "+seed,table(["Method","Exact","Fresh","vs BF16","Stable","vs BF16","Lost","Peak MiB","Train tokens/s","Decode tokens/s"],cells)+
 '<p>Exact counts the last round. Fresh and lost are means over the last 16. Stable counts items correct in every one of those 16 rounds. Training rate uses cumulative training time. Decode is the median of the last 16 uncached measurements. Shared-device timings do not isolate a method’s speed.</p>'+
 (f.panel==="Q3 sums"?"<p>Each Q3 path starts from the same packed weights within seed. Compare gradient sums separately from the BF16 weight control.</p>":low?"<p>Each direct path uses Q4 gradient sums and BF16 moments. Q2 uses the original maximum scale. The later scale test began from a trained Q1 model.</p>":'<p>A master preserves full-precision weights and changes rounding. Streaming changes gradient and moment storage too. Treat these as whole methods.</p>')+
 '<a href="'+dir+'/summary.csv">All seeds</a> · <a href="'+dir+'/stability.csv">Stability by skill</a> · <a href="'+dir+'/proofs.json">Checkpoint identities</a>')+
 art("Plateau check across three seeds",table(["Method","Frozen gain","Upper bound","Fresh gain","Upper bound","Investigate"],modes.map(mode=>{
  const d=results[mode].decisions.at(-1);
  return [esc(scratchNames[mode]),fmt(d.exact.gain_pp),fmt(d.exact.upper_pp),fmt(d.fresh.gain_pp),fmt(d.fresh.upper_pp),d.investigate?"Yes":"No"];
 }))+'<p>All values are percentage points. The check compares rounds 193–256 with 129–192. Both upper bounds must be below one point twice in succession to flag a practical plateau.</p>');
}
function scratchDetails(key){
 const {scratchNames,results,dir:folder}=scratchPanel();
 const [,m,s,n]=key.split("/"), panel=results[m];
 const r=panel.rows.find(x=>x.seed===Number(s)&&x.end===Number(n)), dir=m==="bf16"?"uniform256":folder+"/"+m;
 const t=Object.entries(r.skills).map(([k,[frozen,fresh]])=>[esc(k),fmt(frozen/32),k==="needle"?35:32,fmt(fresh/32),8]);
 $("#evidence").innerHTML=art(scratchNames[m]+" · "+s+" · rounds "+r.first+"–"+n,
  table(["Skill","Mean exact","Frozen cases","Mean fresh","Fresh cases"],t)+
  '<p>Through '+r.tokens+' training tokens in '+fmt(r.seconds,1)+' seconds. <a href="'+dir+'/rounds.csv">Every round</a> · <a href="'+dir+'/skills.csv">Per-skill records</a></p><code>'+esc(panel.source)+'</code>');
 $("#evidence").scrollIntoView({block:"nearest"});
}

function pointerStudy(){
 return f.sample==="4201"?data.pilots["learned-loops"]:data.pilots["signed-scores"].replicas[f.sample];
}
function pointerSource(){
 return f.sample==="4201"?"learned-loops.json":"signed-scores.json";
}
function signedReport(){
 return data.pilots["signed-scores"].reports[f.sample].find(x=>x.round===Number(f.scoreRound));
}
function signedPoint(id){
 const [,a,k]=id.split("/"), snapshot=signedReport(), split=f.scoreSplit.toLowerCase();
 const arm=snapshot.arms[a], sample=arm[split], record=sample.policies[k];
 const detail={formula:data.pilots["signed-scores"].version,source:snapshot.source,checkpoint:arm.checkpoint,panel:sample.panel,
   config:pointerStudy().arms[a].config,record,from_previous:sample.moves?.find(m=>m.start===Number(k)-1)};
 $("#evidence").innerHTML=art("Measurement · "+esc(a)+" · "+esc(k),'<pre>'+esc(JSON.stringify(detail,null,2))+'</pre>');
 $("#evidence").scrollIntoView({block:"nearest"});
}
function signedScores(){
 const doc=signedReport(), split=f.scoreSplit.toLowerCase();
 if(!doc){displayed=[];return art("Checkpoint unavailable","Only seed 4201 has archived weights for rounds 4 and 12. Select round 24 for a matched comparison across all seeds. The Learned loops view retains each original round.");}
 const names={base:"Single pass",full3:"All eight",inner3:"Middle four"}, models=Object.keys(names), seq=["1","2","3","4","5"];
 const interval=x=>fmt(100*x.low,1)+" to "+fmt(100*x.high,1);
 const ref=(a,k)=>"signed/"+a+"/"+k;
 const parts=a=>doc.arms[a][split];
 const row=(a,k)=>{
  const p=parts(a), x=p.policies[k], y=x.judgment, m=p.moves?.find(c=>c.start===Number(k)-1), j=m?.all;
  const prior=k==="adaptive"?"adaptive":k==="1"?"one":k==="3"?"max":"";
  const change=pointerStudy().arms[a].rows[doc.round-1][split][prior]?.prior;
  return {seed:f.sample,round:doc.round,split,arm:a,policy:k,correct:x.correct,wrong:x.wrong,abstain:x.abstain,failure:x.failure,n:x.n,
    accuracy:x.accuracy,net:x.net,signed_percent:x.normalized,ci_low:x.interval.low,ci_high:x.interval.high,
    bits:x.confidence.bits,answer_nats:x.confidence.nll,first_character_ece:x.confidence.ece,symmetric_percent:x.weighted.normalized,preference:x.cost.per_case,
    ...Object.fromEntries(Object.entries(x.baselines).flatMap(([name,v])=>[[name+"_accuracy",v.reference],[name+"_adjusted",v.score]])),
    assigned_passes:x.budget?.passes,expected_hits:x.budget?.expected_correct,advantage:x.budget?.effect.mean,advantage_low:x.budget?.effect.low,advantage_high:x.budget?.effect.high,
    address_error:y?.address_error,terminal_error:y?.terminal_error,readout_error:y?.readout_error,delimiter_error:y?.delimiter_error,
    early:y?.early,late:y?.late,forced:y?.forced,timely:y?.timely,timely_right:y?.timely_right,timely_wrong:y?.timely_wrong,complete_path:y?.complete_path,path_answer:y?.path_answer,
    next_right:y?.first_transition,address_right:y?.address_right,address_seen:y?.address_seen,continue_right:y?.continue_right,continue_seen:y?.continue_seen,stop_right:y?.stop_right,stop_seen:y?.stop_seen,missing:y?.missing,extra:y?.extra,
    recovered:j?.gained,corrupted:j?.lost,preserved:j?.retained,unresolved:j?.unresolved,pass_net:j?.net,pass_gain:j?.gain,pass_low:m?.interval.low,pass_high:m?.interval.high,
    chose_more_n:m?.continue?.n,chose_more_net:m?.continue?.net,chose_stop_n:m?.stopped?.n,chose_stop_net:m?.stopped?.net,
    acquired:change?.gained,forgotten:change?.lost,retained:change?.retained,still_wrong:change?x.n-change.gained-change.lost-change.retained:null,
    learning_net:change?change.gained-change.lost:null,retention:change&&change.retained+change.lost?change.retained/(change.retained+change.lost):null,
    checkpoint:doc.arms[a].checkpoint,formula:data.pilots["signed-scores"].version};
 };
 displayed=models.flatMap(a=>Object.keys(parts(a).policies).map(k=>Object.fromEntries(Object.entries(row(a,k)).map(([n,v])=>[n,v??null]))));
 // Give every export row identical columns even when the preceding checkpoint is unavailable.
 const columns=[...new Set(displayed.flatMap(Object.keys))];
 displayed=displayed.map(r=>Object.fromEntries(columns.map(c=>[c,r[c]??null])));
 const adaptive=displayed.filter(r=>r.policy==="adaptive"), moves=displayed.filter(r=>r.pass_net!=null);
 const graph=(key,scale)=>plot(models.slice(1).map((a,i)=>({name:names[a],color:i?"#006b65":"#a24c1f",ids:seq.map(k=>ref(a,k)),ys:seq.map(k=>displayed.find(x=>x.arm===a&&x.policy===k)[key])})),seq,scale);
 const link=r=>trigger("measure",ref(r.arm,r.policy),r.policy==="adaptive"?"Learned exit":r.policy);
 const caseNet=(k,n)=>n==null?"—":delta(k)+" / "+n;

 const hist=displayed.filter(r=>r.learning_net!=null);
 return '<p>Each forced pass answers the same 216 questions. The learned exit can stop after one, two or three passes. Passes four and five are extra tests. Select a point for its checkpoint and measurements.</p>'+
  '<div class="grid">'+art("Right minus wrong per 100 · by pass",graph("signed_percent",[-100,100]))+
  art("Information gain · bits per answer",graph("bits",null))+'</div>'+
  art("Did the model spend its passes on the right questions?",table(["Loop","Passes used","Right /216","Expected if shuffled","Gain in pp","95% interval"],adaptive.map(r=>[
    names[r.arm],r.assigned_passes,r.correct,fmt(r.expected_hits),delta(r.advantage*100),interval({low:r.advantage_low,high:r.advantage_high})]))+
  '<p>Reassign the same pass counts among the six questions on each table. The expectation averages all possible assignments. The gain is in percentage points. Each interval resamples whole tables for this seed only.</p>')+
  art("Does another pass help?",table(["Model","Passes","Recovered","Corrupted","Kept","Still wrong","Net","Gain in pp","95% interval","Asked for more · net / n","Chose stop · net / n"],moves.map(r=>[
    names[r.arm],(r.policy-1)+" to "+r.policy,r.recovered,r.corrupted,r.preserved,r.unresolved,delta(r.pass_net),delta(100*r.pass_gain),interval({low:r.pass_low,high:r.pass_high}),caseNet(r.chose_more_net,r.chose_more_n),caseNet(r.chose_stop_net,r.chose_stop_n)]))+
  '<p>Net counts recoveries minus corruptions. Intervals resample 36 whole routing tables, 2,000 times. The final columns group the same replay by the earlier decision. They omit questions that already stopped. A request to continue at pass three hits the cap.</p>')+
  art("Stopping and path execution",table(["Loop","Early","Late","Forced","Timely right","Timely wrong","Full path","Path and answer","First lookup","Addresses","Continue","Stop","Missed steps","Extra steps"],adaptive.map(r=>[
    names[r.arm],r.early,r.late,r.forced,r.timely_right,r.timely_wrong,r.complete_path,r.path_answer,r.next_right,r.address_right+" / "+r.address_seen,r.continue_right+" / "+r.continue_seen,r.stop_right+" / "+r.stop_seen,r.missing,r.extra]))+
  '<p>Addresses and decisions use observed steps through the true endpoint. The first lookup measures the predicted next symbol. Internal key selection is unobserved.</p>')+
  art("On time but wrong",table(["Loop","Total","Earlier address","Terminal symbol","Answer letter","End marker"],adaptive.map(r=>[
    names[r.arm],r.timely_wrong,r.address_error,r.terminal_error,r.readout_error,r.delimiter_error]))+
    '<p>Each failure appears once at its first observable disagreement with the correct path or final output. A correct intermediate prediction alone cannot establish how the model solved the task.</p>')+
  art("Answer quality and confidence",table(["Model","Pass","Right","Wrong","Accuracy %","95% interval","Net","Signed /100","Bits","Loss in nats","First-token ECE","Weighted /100","Cost utility"],displayed.map(r=>[
    names[r.arm],link(r),r.correct,r.wrong,fmt(100*r.accuracy),interval({low:r.ci_low,high:r.ci_high}),r.net,delta(r.signed_percent),fmt(r.bits,3),fmt(r.answer_nats,3),fmt(r.first_character_ece,3),fmt(r.symmetric_percent),fmt(r.preference)]))+
  '<p>Information gain uses the joint likelihood of the correct letter and delimiter against a fair choice of the two visible terminals. ECE measures calibration in ten first-character confidence bins. Symmetric weights are 3, 2, 1 by depth. Cost utility pays one for a hit and charges 3, 2, 1 for mistakes.</p>')+
  art("Skill above a specified baseline",table(["Model","Pass","Two choices","Most common","Ignore key","Rotate tables","One pass","Training cap","Same budget","Previous round"],displayed.map(r=>[names[r.arm],link(r),...["two_terminals","most_common","ignore_key","rotate_tables","one","training_max","random_depth","previous"].map(n=>fmt(r[n+"_adjusted"]))]))+
  '<p>Zero matches each baseline. A score of 100 closes its entire error gap. A perfect reference leaves no gap. Ignore key repeats the response to key A. Rotation takes the same key on the next table, changing both routes and possible answers.</p>')+
  art("Learning since the previous round",hist.length?table(["Model","Pass","Acquired","Forgotten","Retained","Unresolved","Net","Retention %"],hist.map(r=>[names[r.arm],link(r),r.acquired,r.forgotten,r.retained,r.still_wrong,delta(r.learning_net),r.retention==null?"—":fmt(100*r.retention)])):'<p>Use the fixed panel to compare identical questions between checkpoints.</p>')+
  '<p><a href="signed-scores.json">Aggregate evidence</a> · <a href="learned-loops.json">Original study</a> · '+esc(data.pilots["signed-scores"].version)+'</p>';
}
