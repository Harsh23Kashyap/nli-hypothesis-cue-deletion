import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";
import { readPrefs, writePrefs } from "./prefs";

type Arm = "full" | "pmi" | "control_s0" | "control_s1" | "control_s2";
interface Case {
  kind: string;
  cohort_position: number;
  premise: string;
  hypothesis: string;
  tokens: string[];
  gold: string;
  predictions: Record<Arm, string>;
}
interface Study extends StudyData {
  accuracy: Record<Arm, number>;
  majority_accuracy: number;
  pmi_words: Record<string, string[]>;
  control_words: string[];
  cases: Case[];
  data_source: string;
}

const PREFS_KEY = "annotation-artifacts-bench";
const ARM_NAMES: Record<Arm, string> = {
  full: "No deletion",
  pmi: "PMI deletion",
  control_s0: "Matched control, draw 1",
  control_s1: "Matched control, draw 2",
  control_s2: "Matched control, draw 3",
};
const ARMS = Object.keys(ARM_NAMES) as Arm[];

const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;

function esc(s: string): string {
  return s.replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]!);
}

/** Every figure on the page is read from a claim's display_values, so it matches claims.json character for character. */
function figures(data: Study) {
  const by = new Map(data.claims.map((c) => [c.id, c.display_values]));
  return (id: string, i: number) => {
    const v = by.get(id)?.[i];
    if (v === undefined) throw new Error(`missing display value ${id}[${i}]`);
    return v;
  };
}

/** Hypothesis text with deleted words marked: tape for PMI words, a plain strike for the control's words. */
function hypothesisHtml(c: Case, data: Study, show: "pmi" | "control" | "both"): string {
  const control = new Set(data.control_words);
  const words = c.hypothesis.match(/[\p{L}\p{N}_]+|[^\p{L}\p{N}_\s]/gu) ?? [];
  return words
    .map((raw) => {
      const t = raw.toLowerCase();
      if (!/[\p{L}\p{N}_]/u.test(raw)) return `<span class="punct">${esc(raw)}</span>`;
      const cues = data.pmi_words[t];
      if (cues && show !== "control") {
        return `<span class="tape"><span class="tape-word">${esc(raw)}</span><span class="tape-cue">cues ${esc(cues.join(", "))}</span></span>`;
      }
      if (control.has(t) && show !== "pmi") return `<span class="struck" title="removed by the matched control">${esc(raw)}</span>`;
      return `<span class="tok">${esc(raw)}</span>`;
    })
    .join(" ")
    .replace(/ (<span class="punct">)/g, "$1");
}

function chartSvg(data: Study, f: ReturnType<typeof figures>): string {
  const lo = 0.6, hi = 0.67, w = 640, left = 196, right = 24, rowH = 44, top = 16;
  const x = (v: number) => left + ((v - lo) / (hi - lo)) * (w - left - right);
  const label: Record<Arm, string> = { full: f("C4", 0), pmi: f("C1", 2), control_s0: f("C1", 5), control_s1: f("C5", 0), control_s2: f("C5", 1) };
  const h = top + rowH * ARMS.length + 8;
  const rows = ARMS.map((a, i) => {
    const y = top + rowH * i + rowH / 2;
    const cls = a === "pmi" ? "dot-accent" : a === "full" ? "dot-hollow" : "dot-neutral";
    return `<g><text class="ch-arm" x="0" y="${y + 5}">${ARM_NAMES[a]}</text>
      <line class="ch-rule" x1="${left}" x2="${w - right}" y1="${y}" y2="${y}"/>
      <circle class="${cls}" cx="${x(data.accuracy[a]).toFixed(1)}" cy="${y}" r="7"/>
      <text class="ch-val" x="${(x(data.accuracy[a]) + (a === "pmi" ? -12 : 12)).toFixed(1)}" y="${y - 12}" text-anchor="${a === "pmi" ? "end" : "start"}">${label[a]}</text></g>`;
  }).join("");
  return `<svg viewBox="0 0 ${w} ${h}" role="img" aria-labelledby="chart-title chart-desc">
    <title id="chart-title">Hypothesis-only test accuracy by deletion arm</title>
    <desc id="chart-desc">No deletion ${label.full}, PMI deletion ${label.pmi}, matched controls ${label.control_s0}, ${label.control_s1} and ${label.control_s2}, on ${f("C1", 4)} test rows.</desc>
    ${rows}</svg>`;
}

function render(data: Study): void {
  const f = figures(data);
  const prefs = readPrefs(PREFS_KEY, { caseIndex: 0, compare: "control_s0" as Arm });
  let caseIndex = Number.isInteger(prefs.caseIndex) && prefs.caseIndex >= 0 && prefs.caseIndex < data.cases.length ? prefs.caseIndex : 0;
  let compare: Arm = ARMS.includes(prefs.compare) && prefs.compare !== "pmi" ? prefs.compare : "control_s0";
  const hero = data.cases[0];

  app.innerHTML = `
  <section class="first" aria-labelledby="q">
    <div class="first-text">
      <h1 id="q">How much of a hypothesis-only SNLI score rests on a few words annotators reused?</h1>
      <h2 class="setting">The paper: SNLI test split, hypothesis only</h2>
      <p>A fastText classifier that never sees the premise scored ${esc(f("C8", 4))} on SNLI, against ${esc(f("C8", 5))} for the majority class (Table 2 of Gururangan et al.).</p>
      <h2 class="setting">Our study: a fixed cohort of ${esc(f("C1", 4))} SNLI test rows, retrained without cue words</h2>
      <p class="finding">Deleting the ${esc(f("C1", 0))} top PMI words cut hypothesis-only accuracy to <strong>${esc(f("C1", 2))}</strong> (${esc(f("C1", 3))} of ${esc(f("C1", 4))} rows). Deleting ${esc(f("C1", 0))} frequency-matched other words left it at ${esc(f("C1", 5))} (${esc(f("C1", 6))} of ${esc(f("C1", 4))}).</p>
      <p><a class="action" href="#bench">Open the hypothesis bench</a></p>
    </div>
    <figure class="card hero-card" aria-labelledby="hero-cap">
      <p class="card-label">Saved test hypothesis, PMI words taped over</p>
      <p class="hyp">${hypothesisHtml(hero, data, "pmi")}</p>
      <p class="premise"><span class="muted">Premise, unseen by the model:</span> ${esc(hero.premise)}</p>
      <dl class="pair-list verdicts">
        <dt>Gold label</dt><dd>${esc(hero.gold)}</dd>
        <dt>No deletion</dt><dd>${esc(hero.predictions.full)}</dd>
        <dt>PMI deletion</dt><dd class="accent-text">${esc(hero.predictions.pmi)}</dd>
        <dt>Matched control</dt><dd>${esc(hero.predictions.control_s0)}</dd>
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
      <p>${esc(data.claims.find((c) => c.id === "C8")!.text)} The paper's figure is on the test split; our check ran on validation so the test split stayed unscored until the sealed run. We used a scikit-learn logistic regression on unigram and bigram presence, the alternative the paper's footnote 2 reports as similar, not fastText.</p>
    </section>
    <section class="half" aria-labelledby="ours-h">
      <h2 id="ours-h">Our study: SNLI test cohort, PMI deletion against a matched control</h2>
      <p>We recomputed the top ${esc(f("C1", 1))} PMI words per class from the training split, deleted those ${esc(f("C1", 0))} words from every training and test hypothesis, retrained, and compared with deleting ${esc(f("C1", 0))} other words of similar frequency. The comparison and its target were sealed before the test split was scored.</p>
      <p>${esc(data.claims.find((c) => c.id === "C2")!.text)}</p>
      <figure class="chart" aria-labelledby="chart-cap">
        <div class="scroll-region" role="region" aria-label="Accuracy by arm chart" tabindex="0">${chartSvg(data, f)}</div>
        <figcaption id="chart-cap" class="muted">Hypothesis-only accuracy on the same ${esc(f("C1", 4))} test rows. The axis is cropped; the majority class sits far to the left at ${esc(f("C4", 3))}.</figcaption>
      </figure>
      <h3>Where the loss sits: rows with and without a PMI word</h3>
      <p>${esc(data.claims.find((c) => c.id === "C7")!.text)}</p>
      <h3>How much of the signal that is: no deletion against majority</h3>
      <p>${esc(data.claims.find((c) => c.id === "C4")!.text)}</p>
    </section>
  </div>

  <section id="bench" class="bench" aria-labelledby="bench-h">
    <h2 id="bench-h">Hypothesis bench: saved SNLI test cases</h2>
    <p class="muted">Eight test hypotheses chosen by a fixed rule in cohort order: four the PMI deletion got wrong while both other arms got right, two the other way round, and two with no PMI word where every arm agrees.</p>
    <div class="bench-grid">
      <div class="case-list" role="group" aria-label="Choose a case">
        ${data.cases.map((c, i) => `<button type="button" class="case-btn" data-case="${i}" aria-pressed="false"><span class="case-kind">${esc(c.kind)}</span><span class="case-hyp">${esc(c.hypothesis)}</span></button>`).join("")}
      </div>
      <div class="evidence card" aria-live="polite">
        <p class="card-label" id="ev-kind"></p>
        <p class="hyp" id="ev-hyp"></p>
        <p class="premise" id="ev-premise"></p>
        <div class="controls">
          <label for="compare">Compare PMI deletion with</label>
          <select id="compare">${ARMS.filter((a) => a !== "pmi").map((a) => `<option value="${a}">${ARM_NAMES[a]}</option>`).join("")}</select>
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
      <p>Tokens are lowercased words and punctuation. PMI uses word presence per training hypothesis with add-100 smoothing, as in the paper. Each matched control draws words whose training document frequency is close to that of a PMI word. ${esc(data.claims.find((c) => c.id === "C6")!.text)}</p>
      <p>${esc(data.claims.find((c) => c.id === "C11")!.text)}</p>
      <ul>
        <li>One linear classifier on unigrams and bigrams, one dataset, one cutoff of ${esc(f("C1", 1))} words per class.</li>
        <li>SNLI test hypotheses share premises, so the bootstrap interval is likely somewhat too narrow.</li>
        <li>Deletion is applied to training text too, so the result is about retraining without these cues, not about a trained model losing them.</li>
        <li>${esc(data.claims.find((c) => c.id === "C12")!.text)}</li>
      </ul>
    </details>
    <details><summary>Evidence and checks</summary>
      <ul>${data.claims.map((c) => `<li><span class="claim-id">${esc(c.id)}</span> ${esc(c.text)}</li>`).join("")}</ul>
    </details>
    <details><summary>Sources and licenses</summary>
      <ul>
        <li>Gururangan, Swayamdipta, Levy, Schwartz, Bowman and Smith, Annotation Artifacts in Natural Language Inference Data, NAACL, <a href="https://aclanthology.org/N18-2017/">ACL Anthology</a> and <a href="https://arxiv.org/abs/1803.02324">arXiv</a>, CC BY 4.0.</li>
        <li>Hypotheses and premises shown here: ${esc(data.data_source)}. <a href="https://huggingface.co/datasets/stanfordnlp/snli">Dataset page</a>.</li>
        <li>Data file sha256 <code>${esc(data.data_sha256)}</code>, package version ${esc(data.package_version)}.</li>
      </ul>
    </details>
  </section>`;

  const buttons = [...app.querySelectorAll<HTMLButtonElement>(".case-btn")];
  const select = app.querySelector<HTMLSelectElement>("#compare")!;
  select.value = compare;

  function show(i: number): void {
    caseIndex = i;
    const c = data.cases[i];
    buttons.forEach((b, j) => b.setAttribute("aria-pressed", String(j === i)));
    app.querySelector("#ev-kind")!.textContent = `Case: ${c.kind}`;
    app.querySelector("#ev-hyp")!.innerHTML = hypothesisHtml(c, data, compare === "full" ? "pmi" : "both");
    app.querySelector("#ev-premise")!.innerHTML = `<span class="muted">Premise, unseen by the model:</span> ${esc(c.premise)}`;
    app.querySelector("#ev-rows")!.innerHTML = ARMS.map((a) => {
      const hit = c.predictions[a] === c.gold;
      const mark = a === "pmi" || a === compare ? " class=\"compared\"" : "";
      return `<tr${mark}><th scope="row">${ARM_NAMES[a]}</th><td>${esc(c.predictions[a])}</td><td>${hit ? "yes" : "no"}</td></tr>`;
    }).join("") + `<tr><th scope="row">Gold label</th><td>${esc(c.gold)}</td><td></td></tr>`;
    const same = c.predictions.pmi === c.predictions[compare];
    app.querySelector("#ev-compare")!.textContent = same
      ? `PMI deletion and ${ARM_NAMES[compare].toLowerCase()} give the same label here: ${c.predictions.pmi}.`
      : `PMI deletion says ${c.predictions.pmi}; ${ARM_NAMES[compare].toLowerCase()} says ${c.predictions[compare]}; gold is ${c.gold}.`;
    writePrefs(PREFS_KEY, { caseIndex, compare });
  }

  buttons.forEach((b, i) => b.addEventListener("click", () => { playback.pause(); show(i); }));
  select.addEventListener("change", () => { compare = select.value as Arm; show(caseIndex); });

  const play = app.querySelector<HTMLButtonElement>("#play")!;
  const playState = app.querySelector<HTMLElement>("#playstate")!;
  const playback = new Playback(data.cases.length, 2600, (i) => show(i), (s) => {
    playState.textContent = s;
    play.textContent = s === "playing" ? "Pause" : "Step through cases";
  });
  play.hidden = reducedMotion.matches;
  play.addEventListener("click", () => {
    if (play.textContent === "Pause") playback.pause();
    else { if (caseIndex >= data.cases.length - 1) playback.jump(0); else playback.jump(caseIndex); playback.play(); }
  });

  app.querySelector("#export")!.addEventListener("click", () => {
    const c = data.cases[caseIndex];
    downloadJson(`annotation-artifacts-case-${c.cohort_position}.json`, {
      kind: "snli-case-sheet",
      case: c,
      compare_arm: compare,
      pmi_words_in_hypothesis: c.tokens.filter((t) => t in data.pmi_words),
      control_words_in_hypothesis: c.tokens.filter((t) => data.control_words.includes(t)),
    }, data, ["C1", "C2", "C7"]);
  });

  show(caseIndex);
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  status.hidden = false;
  errorBox.hidden = true;
  try {
    const data = (await loadData()) as Study;
    if (!Array.isArray(data.cases) || !data.accuracy) throw new Error("unexpected data shape");
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    status.hidden = true;
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
