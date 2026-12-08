# Unslop review

Method: Unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e), signs list in references/signs.md, applied to the QA screenshots desktop-home.png, tablet-text-200.png and phone-text-250.png (3 screenshots opened).

## Audit before fixes

- Copy: hypothesis text was rendered from lowercased tokens, so a sentence read "a vehicle is crossing a river ." with a space before the period. It looked like machine output, not the annotator's sentence.
- Type: the browser hyphenated body text ("oth-er", "delet-ed") because the starter sets automatic hyphens on paragraphs.
- Type: arm names in the predictions table used the default bold (700) for table headers, heavier than the 400 and 500 weights used everywhere else.
- Components: at 250% text on a phone, the chart's minimum width scaled with the text, so its dots sat far off screen inside the scroll region and only the arm names showed.
- Not found: gradients, glows, emoji, pills, tracked uppercase labels, hype copy, decorative visuals, looping motion. The page has one accent (umber), one chart and one signature (the cue tape).

## Fixes

- Hypotheses now keep their original casing and punctuation; the tape and strike marks are matched on lowercased words, which is how the model tokenizes them.
- Paragraph, list and table text uses manual hyphenation.
- Table header weight set to 500.
- Chart minimum width fixed at 480px, so it no longer grows with text size.

## After

QA was rerun after the fixes: 39 of 39 checks passed. The first screen leads with the question, the paper's Table 2 figure and our deletion result with its control, and one saved hypothesis card. Every claim sits under a heading that names its own setting (the paper's SNLI test split, our validation check, our SNLI test cohort).
