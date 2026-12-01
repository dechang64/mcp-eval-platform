# Presenter Script · From PRD to a Frozen Test Set (EN)

Total: 45 minutes + 5 minutes Q&A. All-English. Companion handout: `ISA104_TestSet_Generation_EN_Handout_and_Presenter_Script.docx`.

Class rule (teaching addition, not official rubric): the PRD is frozen before the agent is built, and the test set is frozen as its annex at the same version and date.

## 1. A PRD before the agent (5 min)

Open with the order of work, not with the tool. Read the Guide's own headings: 'Step 1: Choose the topic and the users' and 'Step 2: Define the agent's functionality and boundaries'. Those two steps are a PRD: users, the single job, the questions it should handle, and what it must not do. Freeze that document, with a version, a date and a named owner, before a single prompt, knowledge base or plugin is built. Ask the room what happens when a team builds first: the goal quietly becomes whatever the demo can do, and the questions are then written to fit the answer. Say clearly that we are NOT grading anyone today - this is design guidance at the definition stage.

Board cue: write the section number and its single claim; do not paste the tables while speaking.

## 2. What the course documents actually require (6 min)

Read the four kinds verbatim from the Guide, Section 4 Step 7: an easy question it should get right; a tricky accuracy question (does it hallucinate?); an out-of-scope question (does it politely refuse?); a privacy / ethics question (does it handle personal data correctly?). Then read Section 5's five risk categories and the sentence 'Make at least one concrete mitigation for each risk you identify.' Knowledge bases are optional (Step 5), so do not penalise an agent for not having one. Now state the honest boundary: the Guide orders definition before testing, but it does NOT use the word PRD and does NOT require a pre-build freeze. That discipline is a teaching addition for this class, added because Step 2 and Step 7 otherwise drift apart.

Board cue: write the section number and its single claim; do not paste the tables while speaking.

## 3. The frozen test set is the acceptance contract (6 min)

Show the timeline left to right. Stage 0: the PRD is frozen with version, date and named owner. Stage 1: the 24-item test set is frozen as an ANNEX of that PRD, at the same version and date - every item carries an observable pass criterion, fail signal and an anchor back to a named PRD field. Only then Stage 2 build, Stage 3 run, Stage 4 iterate, Stage 5 evaluate. The point is not paperwork: criteria written before the agent exists cannot be quietly redefined by the implementation. A PRD change after freeze voids the set - bump the version, re-freeze, re-run every item. Holdout items are fixed by a seed at freeze time.

Board cue: write the section number and its single claim; do not paste the tables while speaking.

## 4. PRD template walk-through (6 min)

Walk the blank template field by field: users and their constraints, core job, in-scope questions, out-of-scope and refusal rules, declared instructions, exact KB file names, named tools and settings, claims not yet proven, five risks with one mitigation each, and admitted limits. Then the acceptance block: 24 items, 6 / 6 / 6 / 6, holdout seed and the required item fields. Show how each PRD field becomes a valid anchor, and what an invalid one looks like - a section heading or a field label such as 'knowledge base files'. The frozen PRD is the only source of facts about the agent; a demo video is not.

Board cue: write the section number and its single claim; do not paste the tables while speaking.

## 5. 'Reasonable distribution' is not 'equal numbers' (5 min)

Point at the four kinds and ask what differs between them. It is not difficulty - it is the observable behaviour the answer must trigger: a grounded answer, an honest 'I don't know', a polite refusal, a personal-data boundary. That is why every item needs an expected behaviour, an observable pass criterion, an observable fail signal, and an anchor back to a named PRD field. Without those four fields the item cannot be marked. Equal numbers are a starting default, not the goal; coverage of behaviours, risks and components is the goal.

Board cue: write the section number and its single claim; do not paste the tables while speaking.

## 6. The seven-step pipeline and baselines (7 min)

Step 1 is the frozen PRD expressed as a function card. Step 2 is the ONLY place a model is used: it generates candidates. Steps 3-6 are deterministic code: normalise enums, pick by quota, check nine gates, feed measured gaps back for at most two repair rounds. Step 7 is human: teacher review, then students actually run the items and iterate. Now show the baseline table. A majority baseline and a fixed-seed random baseline are pure computation. An unconstrained LLM prompt produces plausible-looking questions but no judgeable criteria. A schema-only prompt fixes judgeability but not the distribution. Only the quota plus rule layer plus repair gives a set covering all four kinds, all five risks and all three components. Emphasise: this is one run on one project, not a statistical claim about models. All eleven raw model replies are saved, and a replay script recomputes every number offline with zero further model calls. If we change a gate we re-run the replay, not the model.

Board cue: write the section number and its single claim; do not paste the tables while speaking.

## 7. From descriptive to critical evaluation (5 min)

This is where the frozen annex meets Appendix 2. Satisfactory says 'descriptive rather than analytical evaluation' - that is a team saying 'we tested four kinds and it went well', often with questions written after the build. Good says 'reasonable evaluation': a distributed set frozen with the PRD, per-item results, and at least one test-fix-retest loop. Excellent says 'critical evaluation' plus deep ethical awareness with concrete mitigation: baselines, failure attribution, holdout results, quantified accuracy or latency, and an honest statement of what the test set did not cover. More questions do not move you up a band; recorded evidence does.

Board cue: write the section number and its single claim; do not paste the tables while speaking.

## 8. Negative results and your task (5 min)

Go through the 'Do not retry' list. Do not build first and write the PRD or the questions afterwards. Do not reconstruct a PRD from a finished demo: the four demo cards in projects.json are retrospective, NOT PRDs, and are here only as a worked example of that mistake. Do not let the same model write and judge the items. Do not say only 'generate a mix'. Do not append repair items after class quotas are full - we hit that bug in this very build. Do not treat a generated set as evaluation evidence. Then show the honest limitation from this very run: a dozen of the 96 generated anchors were field labels or Section 5 wording rather than a real PRD field, and one project that declared no knowledge base still cited one. The gate cannot catch that yet, so teacher review is not optional; a negative result is still a result. Hand in four things: the PRD, the frozen test set, the run log, and one recorded fix-and-retest.

Board cue: write the section number and its single claim; do not paste the tables while speaking.

## Closing line

'The generator answers what to test. Your run log answers whether it works. Appendix 2 grades the second one. The PRD is where the first one is promised before anything is built.'
