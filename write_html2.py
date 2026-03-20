
# Appends the JavaScript + closing tags to index.html
OUT = 'frontend/index.html'

PART2 = r"""<script>
const DRUG_META = {
  Alcohol  :{label:'Alcohol',            emoji:'\u{1F37A}',cat:'common',      isHard:false},
  Caff     :{label:'Caffeine',           emoji:'\u{2615}',cat:'common',      isHard:false},
  Choc     :{label:'Chocolate',          emoji:'\u{1F36B}',cat:'common',      isHard:false},
  Nicotine :{label:'Nicotine',           emoji:'\u{1F6AC}',cat:'common',      isHard:false},
  Cannabis :{label:'Cannabis',           emoji:'\u{1F33F}',cat:'common',      isHard:false},
  Legalh   :{label:'Legal Highs',        emoji:'\u{1F48A}',cat:'common',      isHard:false},
  Amphet   :{label:'Amphetamines',       emoji:'\u{1F489}',cat:'prescription',isHard:true },
  Benzos   :{label:'Benzodiazepines',    emoji:'\u{1F48A}',cat:'prescription',isHard:false},
  Amyl     :{label:'Amyl Nitrite',       emoji:'\u{1F9EA}',cat:'prescription',isHard:false},
  Ketamine :{label:'Ketamine',           emoji:'\u{1F52C}',cat:'prescription',isHard:true },
  Mushrooms:{label:'Magic Mushrooms',    emoji:'\u{1F344}',cat:'prescription',isHard:false},
  VSA      :{label:'Volatile Substances',emoji:'\u{1FAE7}',cat:'prescription',isHard:true },
  Coke     :{label:'Cocaine',            emoji:'\u{26A0}\uFE0F',cat:'highrisk',isHard:true},
  Crack    :{label:'Crack Cocaine',      emoji:'\u{1F6A8}',cat:'highrisk',   isHard:true },
  Ecstasy  :{label:'Ecstasy / MDMA',    emoji:'\u{1F48A}',cat:'highrisk',   isHard:false},
  Heroin   :{label:'Heroin',             emoji:'\u{1F6A8}',cat:'highrisk',   isHard:true },
  LSD      :{label:'LSD / Acid',         emoji:'\u{1F300}',cat:'highrisk',   isHard:false},
  Meth     :{label:'Methamphetamine',    emoji:'\u{1F6A8}',cat:'highrisk',   isHard:true },
};
const DRUG_DESC = {
  Alcohol:'Beer, wine, spirits or any alcoholic drink', Caff:'Coffee, tea, energy drinks, cola',
  Choc:'Chocolate or cocoa-based products', Nicotine:'Cigarettes, e-cigarettes, vaping, chewing tobacco',
  Cannabis:'Marijuana, weed, hash, THC products', Legalh:'Herbal highs, synthetic cannabinoids, bath salts',
  Amphet:'Speed, Adderall, Ritalin, dexamphetamine', Benzos:'Valium, Xanax, Ativan — prescription tranquilisers',
  Amyl:'Poppers, rush, liquid gold', Ketamine:'Special K — anaesthetic used recreationally',
  Mushrooms:'Psilocybin mushrooms, magic truffles', VSA:'Glue sniffing, aerosols, solvents',
  Coke:'Cocaine powder — nose candy, blow', Crack:'Crack cocaine — smokeable form of cocaine',
  Ecstasy:'MDMA, molly, pills', Heroin:'Smack, brown, diamorphine',
  LSD:'Acid, tabs, blotter paper', Meth:'Crystal meth, ice, tina',
};
const WHEN_LABELS = {CL6:'Today / Yesterday',CL5:'This week',CL4:'This month',CL3:'This year',CL2:'A few years ago',CL1:'Over 10 years ago'};
const FREQ_LABELS = {daily:'Daily',weekly:'Weekly',monthly:'Monthly',rarely:'Rarely',once:'Just once',stopped:"I've stopped"};
const FREQ_TO_CL  = {daily:6,weekly:5,monthly:4,rarely:3,once:2,stopped:1};
const ICON_BG     = {common:'icon-common',prescription:'icon-prescription',highrisk:'icon-highrisk'};
const ALL_DRUGS   = Object.keys(DRUG_META);
const HARD_DRUGS  = ALL_DRUGS.filter(k => DRUG_META[k].isHard);

let addedDrugs = [], anon = false;

function goTo(n) {
  document.querySelectorAll('.screen').forEach(s => s.classList.remove('active'));
  document.getElementById('screen-'+n).classList.add('active');
  [1,2,3,4].forEach(i => {
    const st=document.getElementById('st'+i), sd=document.getElementById('sd'+i);
    st.classList.remove('active','done');
    if(i<n){st.classList.add('done');sd.textContent='✓';}
    else if(i===n){st.classList.add('active');sd.textContent=i;}
    else{sd.textContent=i;}
  });
  window.scrollTo({top:0,behavior:'smooth'});
}

function syncSlider(el,id){
  const v=parseFloat(el.value);
  document.getElementById(id).textContent=v.toFixed(1);
  el.style.setProperty('--pct',((v+3)/6*100)+'%');
}
function initSliders(){
  document.querySelectorAll('input[type=range]').forEach(el=>{
    el.style.setProperty('--pct',((parseFloat(el.value)+3)/6*100)+'%');
  });
}

function toggleAnon(){anon=!anon;document.getElementById('anon-box').classList.toggle('on',anon);}
function genToken(){return Array.from({length:12},()=>Math.floor(Math.random()*16).toString(16)).join('').toUpperCase();}

function openModal(){
  document.getElementById('modal-drug').value='';
  document.getElementById('drug-desc').className='drug-desc-pill';
  document.getElementById('drug-desc').textContent='';
  document.querySelectorAll('.chip').forEach(c=>c.classList.remove('sel'));
  document.querySelectorAll('.chip input').forEach(r=>r.checked=false);
  document.getElementById('modal-err').className='modal-err';
  const added=addedDrugs.map(d=>d.drugKey);
  document.querySelectorAll('#modal-drug option').forEach(opt=>{
    if(!opt.value)return;
    opt.disabled=added.includes(opt.value);
    const orig=opt.dataset.orig||opt.textContent;
    opt.dataset.orig=orig;
    opt.textContent=added.includes(opt.value)?orig+' \u2713 Added':orig;
  });
  document.getElementById('modal-overlay').classList.add('open');
  document.body.style.overflow='hidden';
}
function closeModal(){document.getElementById('modal-overlay').classList.remove('open');document.body.style.overflow='';}
function overlayClick(e){if(e.target===document.getElementById('modal-overlay'))closeModal();}
function onDrugPick(){
  const key=document.getElementById('modal-drug').value;
  const pill=document.getElementById('drug-desc');
  if(key&&DRUG_DESC[key]){pill.textContent='\u{1F4AC}  '+DRUG_DESC[key];pill.className='drug-desc-pill show';}
  else{pill.className='drug-desc-pill';}
}

document.addEventListener('click',function(e){
  const chip=e.target.closest('.chip');
  if(!chip)return;
  const radio=chip.querySelector('input[type=radio]');
  if(!radio)return;
  document.querySelectorAll('.chip input[name="'+radio.name+'"]').forEach(r=>r.closest('.chip').classList.remove('sel'));
  chip.classList.add('sel');
  radio.checked=true;
});

function confirmAdd(){
  const key=document.getElementById('modal-drug').value;
  const when=document.querySelector('input[name="when"]:checked')?.value;
  const freq=document.querySelector('input[name="freq"]:checked')?.value;
  if(!key){showErr('\u26A0\uFE0F  Please select a substance first.');return;}
  if(!when){showErr('\u26A0\uFE0F  Please select when you last used it.');return;}
  if(!freq){showErr('\u26A0\uFE0F  Please select how often you use it.');return;}
  addedDrugs.push({drugKey:key,when,freq});
  renderEntries();
  closeModal();
}
function showErr(msg){const e=document.getElementById('modal-err');e.textContent=msg;e.className='modal-err show';}

function renderEntries(){
  const list=document.getElementById('drug-entries');
  const empty=document.getElementById('empty-state');
  list.innerHTML='';
  empty.style.display=addedDrugs.length===0?'block':'none';
  addedDrugs.forEach((d,i)=>{
    const m=DRUG_META[d.drugKey]||{label:d.drugKey,emoji:'\u{1F48A}',cat:'common',isHard:false};
    const row=document.createElement('div');
    row.className='drug-entry';
    row.innerHTML=
      '<div class="entry-icon '+(ICON_BG[m.cat]||'icon-common')+'">'+m.emoji+'</div>'+
      '<div class="entry-info"><div class="entry-name">'+m.label+'</div>'+
      '<div class="entry-tags">'+
        '<span class="etag etag-when">\u{1F4C5} '+WHEN_LABELS[d.when]+'</span>'+
        '<span class="etag etag-freq">\u{1F501} '+FREQ_LABELS[d.freq]+'</span>'+
        (m.isHard?'<span class="etag etag-risk">\u{1F6A8} High-risk</span>':'')+
      '</div></div>'+
      '<button class="entry-del" onclick="removeDrug('+i+')" title="Remove">\u2715</button>';
    list.appendChild(row);
  });
}
function removeDrug(i){addedDrugs.splice(i,1);renderEntries();}

function computeRisk(){
  const N=parseFloat(document.getElementById('Nscore').value)||0;
  const A=parseFloat(document.getElementById('Ascore').value)||0;
  const C=parseFloat(document.getElementById('Cscore').value)||0;
  const FREQ_MOD={daily:1.0,weekly:0.85,monthly:0.65,rarely:0.35,once:0.2,stopped:0.15};
  const CL_NUM={CL1:1,CL2:2,CL3:3,CL4:4,CL5:5,CL6:6};
  let hardScore=0,totalScore=0,variety=addedDrugs.length,recent=0;
  addedDrugs.forEach(d=>{
    const clVal=CL_NUM[d.when]||1;
    const eScore=clVal*(FREQ_MOD[d.freq]||0.5);
    const m=DRUG_META[d.drugKey];
    totalScore+=eScore;
    if(m&&m.isHard)hardScore+=eScore;
    if(clVal>=4)recent++;
  });
  const maxH=HARD_DRUGS.length*6, maxT=ALL_DRUGS.length*6, psychIdx=N-A-C;
  let score=0;
  score+=Math.max(0,Math.min(1,(N+3)/6))*38;
  score+=(hardScore/maxH)*22;
  score+=(recent/ALL_DRUGS.length)*18;
  score+=Math.max(0,Math.min(1,(psychIdx+9)/18))*10;
  score+=(variety/ALL_DRUGS.length)*8;
  score+=Math.max(0,Math.min(1,(-C+3)/6))*4;
  score=Math.min(100,Math.max(0,+score.toFixed(1)));
  const level=score<35?'Low':score<65?'Moderate':'High';
  const nPct=Math.round(((N+3)/6)*100);
  const hdPct=Math.round((hardScore/maxH)*100);
  const ruPct=Math.round((recent/ALL_DRUGS.length)*100);
  const dvPct=Math.round((variety/ALL_DRUGS.length)*100);
  const shap=[
    {n:'Neuroticism',v:nPct},{n:'Hard Drug Score',v:hdPct},{n:'Recent Use',v:ruPct},
    {n:'Drug Variety',v:dvPct},{n:'Total Drug Load',v:Math.round((totalScore/maxT)*100)},
    {n:'Psych Index',v:Math.round(Math.max(0,Math.min(100,(psychIdx+9)/18*100)))}
  ];
  return{score,level,nPct,hdPct,ruPct,dvPct,shap};
}

function runAnalysis(){
  const btn=document.getElementById('analyze-btn'),spin=document.getElementById('spin'),lbl=document.getElementById('btn-label');
  btn.classList.add('busy');spin.style.display='block';lbl.textContent='Analysing...';
  setTimeout(()=>{btn.classList.remove('busy');spin.style.display='none';lbl.textContent='\u{1F50D} Get My Results';showResults(computeRisk());},1400);
}

const TIPS={
  Low:[{e:'\u2705',t:'Great news — no immediate concern detected.'},{e:'\u{1F4A1}',t:'Keep up healthy habits: regular sleep, exercise, and staying connected.'},{e:'\u{1F4C5}',t:'Consider an annual mental wellness check-in as a good habit.'},{e:'\u{1F4D8}',t:'Try mindfulness or journaling to maintain positive wellbeing.'}],
  Moderate:[{e:'\u26A0\uFE0F',t:'Moderate risk detected — worth paying attention to.'},{e:'\u{1F9E0}',t:'Consider talking to a counsellor or mental health professional.'},{e:'\u{1F6AB}',t:'Reduce or avoid high-risk substances like cocaine or heroin.'},{e:'\u{1F3C3}',t:'30 mins of physical activity daily significantly improves mood.'},{e:'\u{1F465}',t:'Stay connected — isolation increases depression risk.'},{e:'\u{1F4CB}',t:'Book a mental health screening within the next 30 days.'}],
  High:[{e:'\u{1F6A8}',t:'High risk detected — please seek support soon.'},{e:'\u{1F3E5}',t:'Talk to a mental health professional as soon as possible.'},{e:'\u{1F691}',t:'In crisis? iCall: 9152987821 \u00B7 Vandrevala: 1860-2662-345'},{e:'\u{1F6AB}',t:'Stop or urgently reduce hard drug use — they worsen depression.'},{e:'\u{1F465}',t:'Reach out to a trusted friend, family member, or counsellor today.'},{e:'\u{1F4CB}',t:'Request a structured mental health screening at your institution.'}]
};
const EMOJI_MAP={Low:'\u{1F33F}',Moderate:'\u{1F324}',High:'\u26C8'};
const CLASS_MAP={Low:'rh-low',Moderate:'rh-mod',High:'rh-high'};

function showResults({score,level,nPct,hdPct,ruPct,dvPct,shap}){
  goTo(4);
  document.getElementById('result-hero').className='result-hero '+CLASS_MAP[level];
  document.getElementById('rh-emoji').textContent=EMOJI_MAP[level];
  document.getElementById('rh-level').textContent=level+' Risk';
  document.getElementById('rh-sub').textContent='Risk Score: '+score+' / 100';
  const circ=295;
  setTimeout(()=>{document.getElementById('gauge-fill').style.strokeDashoffset=circ-(score/100)*circ;},150);
  let cur=0;
  const timer=setInterval(()=>{cur=Math.min(cur+score/55,score);document.getElementById('gauge-num').textContent=Math.round(cur);if(cur>=score)clearInterval(timer);},18);
  setTimeout(()=>document.getElementById('rh-bar-fill').style.width=score+'%',200);
  [['bf-n','bp-n',nPct],['bf-hd','bp-hd',hdPct],['bf-ru','bp-ru',ruPct],['bf-dv','bp-dv',dvPct]].forEach(([fid,pid,pct])=>{
    document.getElementById(pid).textContent=pct+'%';
    setTimeout(()=>document.getElementById(fid).style.width=pct+'%',500);
  });
  const maxV=Math.max(...shap.map(s=>s.v),1);
  document.getElementById('shap-container').innerHTML=shap.map(({n,v},i)=>
    '<div style="display:flex;align-items:center;gap:7px;margin-bottom:9px">'+
    '<div style="font-family:var(--font);font-size:11px;font-weight:700;color:var(--text-mid);width:105px;flex-shrink:0">'+n+'</div>'+
    '<div style="flex:1;height:7px;background:var(--bg);border:1px solid var(--border);border-radius:4px;overflow:hidden">'+
    '<div id="shap-'+i+'" style="height:100%;background:linear-gradient(90deg,var(--teal),#00bcd4);border-radius:4px;width:0%;transition:width 1.1s cubic-bezier(.4,0,.2,1) '+(0.3+i*0.08)+'s"></div></div>'+
    '<div style="font-family:var(--font);font-size:11px;font-weight:800;color:var(--teal-dark);width:30px;text-align:right">'+v+'%</div></div>'
  ).join('');
  setTimeout(()=>{shap.forEach(({v},i)=>{const el=document.getElementById('shap-'+i);if(el)el.style.width=((v/maxV)*100)+'%';});},300);
  document.getElementById('guide-list').innerHTML=TIPS[level].map((g,i)=>
    '<div class="guide-item" style="animation-delay:'+(i*.07)+'s"><div class="guide-em">'+g.e+'</div><div class="guide-text">'+g.t+'</div></div>'
  ).join('');
  const bar=document.getElementById('anon-bar');
  if(anon){document.getElementById('anon-token-val').textContent=genToken();bar.classList.add('show');}
  else{bar.classList.remove('show');}
}

function restart(){addedDrugs=[];renderEntries();goTo(1);}
initSliders();
</script>
</body>
</html>
"""

with open(OUT, 'a', encoding='utf-8') as f:
    f.write(PART2)

print("Part 2 appended. Done.")
