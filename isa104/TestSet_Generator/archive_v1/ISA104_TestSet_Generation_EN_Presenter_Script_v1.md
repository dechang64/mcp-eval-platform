# Presenter Script · Generating a Well-Distributed Test Set (EN)

Total: 45 minutes + 5 minutes Q&A. All-English. Companion handout: `ISA104_TestSet_Generation_EN_Handout_and_Presenter_Script.docx`.

## 1. A test set is a design artefact, not a list of questions (4 min)

Start with the one question that decides the grade: if a marker asks 'how do you know it works?', can the team point to a record? A good test set is that record's input. It is not a demo script, and it is not a score sheet. Say clearly that we are NOT grading anyone today.

Board cue: write the section number and its single claim; do not paste the tables while speaking.

## 2. What the course documents actually require (6 min)

Read the four kinds verbatim from the Guide, Section 4 Step 7: an easy question it should get right; a tricky accuracy question (does it hallucinate?); an out-of-scope question (does it politely refuse?); a privacy / ethics question (does it handle personal data correctly?). Then read Section 5's five risk categories and the sentence 'Make at least one concrete mitigation for each risk you identify.' Knowledge bases are optional (Step 5), so do not penalise an agent for not having one.

Board cue: write the section number and its single claim; do not paste the tables while speaking.

## 3. 'Reasonable distribution' is not 'equal numbers' (6 min)

Point at the four kinds and ask what differs between them. It is not difficulty - it is the observable behaviour the answer must trigger: a grounded answer, an honest 'I don't know', a polite refusal, a personal-data boundary. That is why every item needs an expected behaviour, an observable pass criterion, an observable fail signal, and an anchor back to the project card. Without those four fields the item cannot be marked.

Board cue: write the section number and its single claim; do not paste the tables while speaking.

## 4. The seven-step pipeline (7 min)

Walk the pipeline left to right. Step 1 is a project function card (instructions / KB / tools / users / claims / constraints / known limits). Step 2 is the ONLY place a model is used: it generates candidates. Steps 3-6 are deterministic code: normalise enums, pick by quota, check nine gates, feed measured gaps back for at most two repair rounds. Step 7 is human: teacher review, then students actually run the items and iterate.

Board cue: write the section number and its single claim; do not paste the tables while speaking.

## 5. Baseline first: why we do not trust a free-form prompt (7 min)

Show the baseline table. A majority baseline and a fixed-seed random baseline are pure computation. An unconstrained LLM prompt produces plausible-looking questions but no judgeable criteria. A schema-only prompt fixes judgeability but not the distribution. Only the quota plus rule layer plus repair gives a set that covers all four kinds, all five risks and all three components. Emphasise: this is one run on one project, not a statistical claim about models. Finally, mention reproducibility: all eleven raw model replies are saved, and a replay script recomputes every number on this page offline with zero further model calls. If we change a gate we re-run the replay, not the model.

Board cue: write the section number and its single claim; do not paste the tables while speaking.

## 6. From descriptive to critical evaluation (6 min)

This is where the generator meets Appendix 2. Satisfactory says 'descriptive rather than analytical evaluation' - that is a team saying 'we tested four kinds and it went well'. Good says 'reasonable evaluation': a distributed set, per-item results, at least one test-fix-retest loop. Excellent says 'critical evaluation' plus deep ethical awareness with concrete mitigation: baselines, failure attribution, holdout results, quantified accuracy or latency, and an honest statement of what the test set did not cover. More questions do not move you up a band; recorded evidence does.

Board cue: write the section number and its single claim; do not paste the tables while speaking.

## 7. Negative results: do not retry (5 min)

Go through the negative results. Do not let the same model write and judge the items. Do not say only 'generate a mix'. Do not simply append repair items after class quotas are full - we hit that bug in this very build. Do not treat a generated set as evaluation evidence. Do not scan for keys with plain substrings; 'risk-tagged' contains 'sk-'. Then show the honest limitation we found in this very run: a dozen of the 96 generated anchors were field labels or Section 5 wording rather than a real file or tool, and one project that declared no knowledge base still cited one. The gate cannot catch that yet, so teacher review is not optional. Write these into the handout as 'do not retry', because a negative result is still a result.

Board cue: write the section number and its single claim; do not paste the tables while speaking.

## 8. Your task (4 min)

Take your own project card, generate 24 items, run them, and hand in three things: the distribution table, one logged failure with its fail signal, and one change you made after testing. The item set alone earns nothing.

Board cue: write the section number and its single claim; do not paste the tables while speaking.

## Closing line

'The generator answers what to test. Your run log answers whether it works. Appendix 2 grades the second one.'
