(function(){const e=document.createElement("link").relList;if(e&&e.supports&&e.supports("modulepreload"))return;for(const r of document.querySelectorAll('link[rel="modulepreload"]'))c(r);new MutationObserver(r=>{for(const i of r)if(i.type==="childList")for(const l of i.addedNodes)l.tagName==="LINK"&&l.rel==="modulepreload"&&c(l)}).observe(document,{childList:!0,subtree:!0});function n(r){const i={};return r.integrity&&(i.integrity=r.integrity),r.referrerPolicy&&(i.referrerPolicy=r.referrerPolicy),r.crossOrigin==="use-credentials"?i.credentials="include":r.crossOrigin==="anonymous"?i.credentials="omit":i.credentials="same-origin",i}function c(r){if(r.ep)return;r.ep=!0;const i=n(r);fetch(r.href,i)}})();async function M(){const t=await fetch(new URL("data.json",document.baseURI),{cache:"no-store"});if(!t.ok)throw new Error(`HTTP ${t.status}`);const e=await t.json();if(e.schema!==1||!Array.isArray(e.claims))throw new Error("unexpected data shape");return e}function _(t,e,n,c){const r={schema:1,package_version:n.package_version,data_sha256:n.data_sha256,claim_ids:c,exported_at:new Date().toISOString(),...e},i=new Blob([JSON.stringify(r,null,1)],{type:"application/json"}),l=document.createElement("a");l.href=URL.createObjectURL(i),l.download=t,l.click(),URL.revokeObjectURL(l.href)}const I=window.matchMedia("(prefers-reduced-motion: reduce)");class P{constructor(e,n,c,r){this.steps=e,this.intervalMs=n,this.onStep=c,this.onState=r,document.addEventListener("visibilitychange",()=>{document.hidden&&this.pause()})}steps;intervalMs;onStep;onState;timer;step=0;play(){if(I.matches){this.jump(this.steps-1);return}this.timer===void 0&&(this.onState("playing"),this.timer=window.setInterval(()=>{if(this.step>=this.steps-1){this.stop("done");return}this.jump(this.step+1)},this.intervalMs))}pause(){this.timer!==void 0&&this.stop("paused")}reset(){this.stop("paused"),this.jump(0)}jump(e){this.step=Math.max(0,Math.min(e,this.steps-1)),this.onStep(this.step)}stop(e){window.clearInterval(this.timer),this.timer=void 0,this.onState(e)}}function N(t,e){try{const n=localStorage.getItem(t);if(!n)return e;const c=JSON.parse(n);return typeof c=="object"&&c!==null?{...e,...c}:e}catch{return e}}function k(t,e){try{localStorage.setItem(t,JSON.stringify(e))}catch{}}const x="annotation-artifacts-bench",g={full:"No deletion",pmi:"PMI deletion",control_s0:"Matched control, draw 1",control_s1:"Matched control, draw 2",control_s2:"Matched control, draw 3"},$=Object.keys(g),u=document.querySelector("#status"),S=document.querySelector("#error"),p=document.querySelector("#app");function s(t){return t.replace(/[&<>"]/g,e=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"})[e])}function j(t){const e=new Map(t.claims.map(n=>[n.id,n.display_values]));return(n,c)=>{const r=e.get(n)?.[c];if(r===void 0)throw new Error(`missing display value ${n}[${c}]`);return r}}function C(t,e,n){const c=new Set(e.control_words);return(t.hypothesis.match(/[\p{L}\p{N}_]+|[^\p{L}\p{N}_\s]/gu)??[]).map(i=>{const l=i.toLowerCase();if(!/[\p{L}\p{N}_]/u.test(i))return`<span class="punct">${s(i)}</span>`;const m=e.pmi_words[l];return m&&n!=="control"?`<span class="tape"><span class="tape-word">${s(i)}</span><span class="tape-cue">cues ${s(m.join(", "))}</span></span>`:c.has(l)&&n!=="pmi"?`<span class="struck" title="removed by the matched control">${s(i)}</span>`:`<span class="tok">${s(i)}</span>`}).join(" ").replace(/ (<span class="punct">)/g,"$1")}function A(t,e){const y=a=>196+(a-.6)/.07000000000000006*420,h={full:e("C4",0),pmi:e("C1",2),control_s0:e("C1",5),control_s1:e("C5",0),control_s2:e("C5",1)},f=16+44*$.length+8,o=$.map((a,v)=>{const d=16+44*v+22,b=a==="pmi"?"dot-accent":a==="full"?"dot-hollow":"dot-neutral";return`<g><text class="ch-arm" x="0" y="${d+5}">${g[a]}</text>
      <line class="ch-rule" x1="196" x2="616" y1="${d}" y2="${d}"/>
      <circle class="${b}" cx="${y(t.accuracy[a]).toFixed(1)}" cy="${d}" r="7"/>
      <text class="ch-val" x="${(y(t.accuracy[a])+(a==="pmi"?-12:12)).toFixed(1)}" y="${d-12}" text-anchor="${a==="pmi"?"end":"start"}">${h[a]}</text></g>`}).join("");return`<svg viewBox="0 0 640 ${f}" role="img" aria-labelledby="chart-title chart-desc">
    <title id="chart-title">Hypothesis-only test accuracy by deletion arm</title>
    <desc id="chart-desc">No deletion ${h.full}, PMI deletion ${h.pmi}, matched controls ${h.control_s0}, ${h.control_s1} and ${h.control_s2}, on ${e("C1",4)} test rows.</desc>
    ${o}</svg>`}function q(t){const e=j(t),n=N(x,{caseIndex:0,compare:"control_s0"});let c=Number.isInteger(n.caseIndex)&&n.caseIndex>=0&&n.caseIndex<t.cases.length?n.caseIndex:0,r=$.includes(n.compare)&&n.compare!=="pmi"?n.compare:"control_s0";const i=t.cases[0];p.innerHTML=`
  <section class="first" aria-labelledby="q">
    <div class="first-text">
      <h1 id="q">How much of a hypothesis-only SNLI score rests on a few words annotators reused?</h1>
      <h2 class="setting">The paper: SNLI test split, hypothesis only</h2>
      <p>A fastText classifier that never sees the premise scored ${s(e("C8",4))} on SNLI, against ${s(e("C8",5))} for the majority class (Table 2 of Gururangan et al.).</p>
      <h2 class="setting">Our study: a fixed cohort of ${s(e("C1",4))} SNLI test rows, retrained without cue words</h2>
      <p class="finding">Deleting the ${s(e("C1",0))} top PMI words cut hypothesis-only accuracy to <strong>${s(e("C1",2))}</strong> (${s(e("C1",3))} of ${s(e("C1",4))} rows). Deleting ${s(e("C1",0))} frequency-matched other words left it at ${s(e("C1",5))} (${s(e("C1",6))} of ${s(e("C1",4))}).</p>
      <p><a class="action" href="#bench">Open the hypothesis bench</a></p>
    </div>
    <figure class="card hero-card" aria-labelledby="hero-cap">
      <p class="card-label">Saved test hypothesis, PMI words taped over</p>
      <p class="hyp">${C(i,t,"pmi")}</p>
      <p class="premise"><span class="muted">Premise, unseen by the model:</span> ${s(i.premise)}</p>
      <dl class="pair-list verdicts">
        <dt>Gold label</dt><dd>${s(i.gold)}</dd>
        <dt>No deletion</dt><dd>${s(i.predictions.full)}</dd>
        <dt>PMI deletion</dt><dd class="accent-text">${s(i.predictions.pmi)}</dd>
        <dt>Matched control</dt><dd>${s(i.predictions.control_s0)}</dd>
      </dl>
      <figcaption id="hero-cap" class="muted">With its cue word gone, the PMI-deletion model flips this hypothesis away from the gold label; the matched control keeps it.</figcaption>
    </figure>
  </section>

  <div class="halves">
    <section class="half" aria-labelledby="paper-h">
      <h2 id="paper-h">The paper: SNLI and MultiNLI, hypothesis only</h2>
      <p>Gururangan et al. asked whether the crowdworkers who wrote SNLI and MultiNLI hypotheses left patterns that give the label away without the premise. They trained a classifier on the hypothesis alone, ranked words by pointwise mutual information (PMI) with each label, and split each test set into the rows that classifier gets right (easy) and the rest (hard) to re-score full NLI models.</p>
      <p>Their SNLI word lists name the kind of cue we delete: "outdoors" and "animal" for entailment, "tall" and "first" for neutral, "nobody" and "sleeping" for contradiction.</p>
      <h3>What we reproduced: SNLI validation split</h3>
      <p>${s(t.claims.find(o=>o.id==="C8").text)} The paper's figure is on the test split; our check ran on validation so the test split stayed unscored until the sealed run. We used a scikit-learn logistic regression on unigram and bigram presence, the alternative the paper's footnote 2 reports as similar, not fastText.</p>
    </section>
    <section class="half" aria-labelledby="ours-h">
      <h2 id="ours-h">Our study: SNLI test cohort, PMI deletion against a matched control</h2>
      <p>We recomputed the top ${s(e("C1",1))} PMI words per class from the training split, deleted those ${s(e("C1",0))} words from every training and test hypothesis, retrained, and compared with deleting ${s(e("C1",0))} other words of similar frequency. The comparison and its target were sealed before the test split was scored.</p>
      <p>${s(t.claims.find(o=>o.id==="C2").text)}</p>
      <figure class="chart" aria-labelledby="chart-cap">
        <div class="scroll-region" role="region" aria-label="Accuracy by arm chart" tabindex="0">${A(t,e)}</div>
        <figcaption id="chart-cap" class="muted">Hypothesis-only accuracy on the same ${s(e("C1",4))} test rows. The axis is cropped; the majority class sits far to the left at ${s(e("C4",3))}.</figcaption>
      </figure>
      <h3>Where the loss sits: rows with and without a PMI word</h3>
      <p>${s(t.claims.find(o=>o.id==="C7").text)}</p>
      <h3>How much of the signal that is: no deletion against majority</h3>
      <p>${s(t.claims.find(o=>o.id==="C4").text)}</p>
    </section>
  </div>

  <section id="bench" class="bench" aria-labelledby="bench-h">
    <h2 id="bench-h">Hypothesis bench: saved SNLI test cases</h2>
    <p class="muted">Eight test hypotheses chosen by a fixed rule in cohort order: four the PMI deletion got wrong while both other arms got right, two the other way round, and two with no PMI word where every arm agrees.</p>
    <div class="bench-grid">
      <div class="case-list" role="group" aria-label="Choose a case">
        ${t.cases.map((o,a)=>`<button type="button" class="case-btn" data-case="${a}" aria-pressed="false"><span class="case-kind">${s(o.kind)}</span><span class="case-hyp">${s(o.hypothesis)}</span></button>`).join("")}
      </div>
      <div class="evidence card" aria-live="polite">
        <p class="card-label" id="ev-kind"></p>
        <p class="hyp" id="ev-hyp"></p>
        <p class="premise" id="ev-premise"></p>
        <div class="controls">
          <label for="compare">Compare PMI deletion with</label>
          <select id="compare">${$.filter(o=>o!=="pmi").map(o=>`<option value="${o}">${g[o]}</option>`).join("")}</select>
        </div>
        <div class="scroll-region" role="region" aria-label="Predictions by arm" tabindex="0">
          <table class="preds"><caption class="muted">Predicted label in each arm against the gold label</caption>
            <thead><tr><th scope="col">Arm</th><th scope="col">Prediction</th><th scope="col">Matches gold</th></tr></thead>
            <tbody id="ev-rows"></tbody></table>
        </div>
        <p id="ev-compare"></p>
        <div class="actions">
          <button type="button" id="export" class="primary">Export case sheet</button>
          <button type="button" id="play">Step through cases</button>
          <span id="playstate" class="muted" role="status">stopped</span>
        </div>
      </div>
    </div>
  </section>

  <section class="more" aria-labelledby="more-h">
    <h2 id="more-h">Methods, checks and sources</h2>
    <details><summary>Methods and limits</summary>
      <p>Tokens are lowercased words and punctuation. PMI uses word presence per training hypothesis with add-100 smoothing, as in the paper. Each matched control draws words whose training document frequency is close to that of a PMI word. ${s(t.claims.find(o=>o.id==="C6").text)}</p>
      <p>${s(t.claims.find(o=>o.id==="C11").text)}</p>
      <ul>
        <li>One linear classifier on unigrams and bigrams, one dataset, one cutoff of ${s(e("C1",1))} words per class.</li>
        <li>SNLI test hypotheses share premises, so the bootstrap interval is likely somewhat too narrow.</li>
        <li>Deletion is applied to training text too, so the result is about retraining without these cues, not about a trained model losing them.</li>
        <li>${s(t.claims.find(o=>o.id==="C12").text)}</li>
      </ul>
    </details>
    <details><summary>Evidence and checks</summary>
      <ul>${t.claims.map(o=>`<li><span class="claim-id">${s(o.id)}</span> ${s(o.text)}</li>`).join("")}</ul>
    </details>
    <details><summary>Sources and licenses</summary>
      <ul>
        <li>Gururangan, Swayamdipta, Levy, Schwartz, Bowman and Smith, Annotation Artifacts in Natural Language Inference Data, NAACL, <a href="https://aclanthology.org/N18-2017/">ACL Anthology</a> and <a href="https://arxiv.org/abs/1803.02324">arXiv</a>, CC BY 4.0.</li>
        <li>Hypotheses and premises shown here: ${s(t.data_source)}. <a href="https://huggingface.co/datasets/stanfordnlp/snli">Dataset page</a>.</li>
        <li>Data file sha256 <code>${s(t.data_sha256)}</code>, package version ${s(t.package_version)}.</li>
      </ul>
    </details>
  </section>`;const l=[...p.querySelectorAll(".case-btn")],m=p.querySelector("#compare");m.value=r;function w(o){c=o;const a=t.cases[o];l.forEach((d,b)=>d.setAttribute("aria-pressed",String(b===o))),p.querySelector("#ev-kind").textContent=`Case: ${a.kind}`,p.querySelector("#ev-hyp").innerHTML=C(a,t,r==="full"?"pmi":"both"),p.querySelector("#ev-premise").innerHTML=`<span class="muted">Premise, unseen by the model:</span> ${s(a.premise)}`,p.querySelector("#ev-rows").innerHTML=$.map(d=>{const b=a.predictions[d]===a.gold;return`<tr${d==="pmi"||d===r?' class="compared"':""}><th scope="row">${g[d]}</th><td>${s(a.predictions[d])}</td><td>${b?"yes":"no"}</td></tr>`}).join("")+`<tr><th scope="row">Gold label</th><td>${s(a.gold)}</td><td></td></tr>`;const v=a.predictions.pmi===a.predictions[r];p.querySelector("#ev-compare").textContent=v?`PMI deletion and ${g[r].toLowerCase()} give the same label here: ${a.predictions.pmi}.`:`PMI deletion says ${a.predictions.pmi}; ${g[r].toLowerCase()} says ${a.predictions[r]}; gold is ${a.gold}.`,k(x,{caseIndex:c,compare:r})}l.forEach((o,a)=>o.addEventListener("click",()=>{f.pause(),w(a)})),m.addEventListener("change",()=>{r=m.value,w(c)});const y=p.querySelector("#play"),h=p.querySelector("#playstate"),f=new P(t.cases.length,2600,o=>w(o),o=>{h.textContent=o,y.textContent=o==="playing"?"Pause":"Step through cases"});y.hidden=I.matches,y.addEventListener("click",()=>{y.textContent==="Pause"?f.pause():(c>=t.cases.length-1?f.jump(0):f.jump(c),f.play())}),p.querySelector("#export").addEventListener("click",()=>{const o=t.cases[c];_(`annotation-artifacts-case-${o.cohort_position}.json`,{kind:"snli-case-sheet",case:o,compare_arm:r,pmi_words_in_hypothesis:o.tokens.filter(a=>a in t.pmi_words),control_words_in_hypothesis:o.tokens.filter(a=>t.control_words.includes(a))},t,["C1","C2","C7"])}),w(c)}async function L(){u.setAttribute("aria-busy","true"),u.textContent="Loading saved results",u.hidden=!1,S.hidden=!0;try{const t=await M();if(!Array.isArray(t.cases)||!t.accuracy)throw new Error("unexpected data shape");q(t),p.hidden=!1,p.setAttribute("data-ready",""),u.setAttribute("aria-busy","false"),u.textContent="",u.hidden=!0}catch{u.setAttribute("aria-busy","false"),u.textContent="",S.hidden=!1}}document.querySelector("#retry").addEventListener("click",()=>{L()});L();
