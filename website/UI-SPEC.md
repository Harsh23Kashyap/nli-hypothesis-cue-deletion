# UI spec: cue words in SNLI hypotheses

## Audience and job

A reader who knows NLP evaluation (the professor, an admissions reader with an ML background) and has two minutes. The page has one job: show that a classifier which never sees the premise still reads the label off a handful of words, what the paper measured, what we measured when those words are deleted, and let the reader open real SNLI hypotheses and see which words were taken away and what each model then said.

## Research object and direction

The object is a single crowdworker hypothesis: one short sentence written to be true, maybe true or false of a photo caption. The paper's finding lives in individual words of that sentence ("sleeping", "nobody", "outdoors", "tall"). The page is drawn as an annotator's cue sheet: a warm paper surface, the hypothesis set large in a reading serif, and the deleted words covered with a strip of umber tape that leaves the word legible underneath. Everything else on the page is quiet.

- Character: exact, unhurried, a little handmade
- World: annotation worksheets, a pencil and a roll of paper tape
- Moment: the hypothesis card with its taped words (first screen and the bench)
- Signature: cue tape. Each PMI word deleted in our study is covered by a strip of umber tape, with the label it cues written small beneath it. Words removed by the frequency-matched control get a plain grey strike instead, so the two deletions read differently. The tape appears only on hypothesis text.

## Type pairing

- Charter (system serif stack: Charter, "Bitstream Charter", Georgia, serif) for headings and hypothesis text, weights 400 and 500
- Avenir Next (system stack: "Avenir Next", Avenir, "Segoe UI", sans-serif) for body, labels and controls
- SF Mono and Menlo for figures in the chart, tabular figures everywhere
- Sizes on a 1.25 scale in rem: 0.875, 1, 1.25, 1.563, 2.0, 2.441. Sentence case throughout, no tracked capitals.

## Palette with contrast

Light (paper): bg #f6f5f1, surface #fdfcf9, text #2a2620, secondary #554f45, muted #6b655b, accent #59462b, tape #ddd0b9 with text #2a2620 on it, strike grey #8a8478 (line only), hairline text at 12% opacity.
Dark (lamp-lit desk): bg #1d1b18, surface #26231f, text #ece8e0, secondary #c4bdb0, muted #a8a194, accent #d0b285, tape #4d3f2b with text #ece8e0, strike #8f887c.
Every text and line pair is in palette.json and checked by `prt contrast`. The accent is the only hue; it marks the PMI arm in the chart, the selected case and the primary action.

## Spacing

4px grid; section gap 64px (4rem), group gap 24px, inside a group 8 to 12px. Cards pad 20 to 24px. Measure capped at 68ch.

## Layout archetype

Cue-sheet split. First screen: question, the paper's Table 2 figure, our deletion result with its control and one action on the left; one saved hypothesis card with taped words on the right. Below, the paper half and our half sit side by side, each under a heading that names its own data split. Then the hypothesis bench (case list, evidence card, arm compare, step-through, export) wrapped around the one chart. Closed disclosures for methods and limits, evidence, sources and licenses. At narrow widths and large text every split stacks in reading order.

## Signature visualisation

One measured chart: a dot chart of hypothesis-only test accuracy for the five arms (no deletion, PMI deletion, three frequency-matched controls) on one cropped axis, values labelled at each dot, the PMI dot in the accent and the rest in neutral steps. The majority-class line is stated in text because it sits far off the cropped axis.

## Control states

Case buttons: idle (surface, hairline), hover (surface step), focus (3px accent ring), selected (aria-pressed, accent left rule and tint). Compare select: native select at 44px. Play: "Step through cases" becomes "Pause" while running and reports paused or finished in a status line. Export: one primary button. Loading: status line with aria-busy. Error: explained message and Retry.

## Motion

None on load. The only motion is the user-started step-through, which moves the selection once every few seconds over the 8 saved cases and stops at the last one; it pauses on hidden tabs, and under reduced motion the Play control is hidden. Hover and focus change color only.

## Copy tone

Plain, specific, numbers with denominators, labels without trailing periods, no hype. Claims about the paper's setting sit under the paper heading; claims about our test cohort sit under our heading.

## References used

1. The paper's Table 4 (top PMI words per class): decided that the label each taped word cues is written beneath it.
2. Proofreading and redaction marks on printed galleys: decided tape that hides nothing (the word stays legible) instead of a black bar.
3. Unslop by Damir Sokolovsky (signs list): decided one accent, sentence case, no pills or glows, one chart.
4. Cleveland dot plots: decided dots on one axis for five accuracies instead of bars that would exaggerate a cropped axis.
