function researchMap(){
 const query=f.query.trim().toLowerCase();
 displayed=data.research.filter(r=>
    (f.section==="All"||f.section===r.section) &&
    (f.evidenceClass==="All"||f.evidenceClass===r.evidence) &&
    (/^[0-9]+$/.test(query)?String(r.id)===query:
        Object.values(r).join(" ").toLowerCase().includes(query)));
 const total=displayed.length;
 const cards=displayed.map(r=>'<article class="topic"><div class="line"><span class="tag">'+esc(r.section)+'</span><span class="pill">'+esc(r.evidence)+'</span></div>'+
 '<h2>'+r.id+' · '+esc(r.category)+'</h2><p>'+esc(r.hypothesis)+'</p><b>First experiment</b><p>'+esc(r.test)+'</p><b>Decision check</b><p>'+esc(r.check)+'</p>'+
 '<small>'+esc(r.origin)+'</small><div class="connections">Related '+r.related.split(",").map(x=>trigger("goto",x,x)).join(" ")+'</div></article>');
 return '<p role="status">'+total+' of '+data.research.length+' categories · Archive and CPU indicate partial evidence only. Select a related number to follow a connection.</p>'+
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
 if(v==="map"){
    $("#intro").innerHTML=badge("SSS research program · five sections","Research map","Each category has a hypothesis, a first controlled experiment and a result that could challenge it. Numbers stay fixed across studies.");
    return '<label>Search by number or text<input type="search" id="query" maxlength="96" value="'+esc(f.query)+'" placeholder="Try 61 or gradient"></label>'+select("section","Section")+select("evidenceClass","Evidence");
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
