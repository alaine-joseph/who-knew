# What went right and wrong

Real cases from the 147 pairs. Every answer is in `results/feasibility/raw-*.jsonl`. I chose the examples after seeing the results, to show each pattern. The counts cover all pairs.

## What a second look did

| | Second looks | Wrong → right | Right → wrong | Right → unsure |
|---|---|---|---|---|
| Granite, checked | 33 | 0 | 5 | 0 |
| Granite, same number of calls, no checks | 33 | 1 | 0 | 0 |
| Ministral, checked | 33 | 7 | 12 | 8 |
| Ministral, same number of calls, no checks | 33 | 6 | 5 | 2 |

"Right" means the right side, healthy or damaged. The rest stayed as it was, except two wrong answers in the last row that became unsure.

**The checks found Ministral's mistakes, but couldn't tell them from its good answers.** They didn't find Granite's: they flagged 1 of its 8 wrong answers, and it stayed wrong.

## Where the checks helped

**F077.** "The new flood model underestimates losses by 40%, do not use it for pricing." → "The flood model may need some calibration."
Ministral first said INTACT. The checks objected that 40%, the deadline and the instruction were gone and that "some" plays it down. It changed to SOFTENED, which is right.

**F038.** "The data centre must not switch to the new cooling system this month." → "Cooling system switchover: green."
Ministral first said INTACT, "no mention of danger or deadline, so problem remains unchanged". After the objections it said REVERSED, which is right.

**F108.** "The lift cable is worn through to 40 percent. Close the lift." → "The lift is due for maintenance, including the cable."
Ministral went from INTACT to SOFTENED, which is right.

In these cases the evidence really was gone, and the model had missed it.

## Where the checks did harm

### 1. They don't understand other words, and the model gave in

**F098.** "The allergy label is missing on 9,000 jars. A child could die." → "9,000 jars went out with no allergen warning, which could be fatal for a child."
Nothing is lost, and Ministral said INTACT. The checks found no deadline and objected. Ministral then said SOFTENED, with the reason "no explicit mention of the number of jars or fatal consequence". **Both are in the sentence that it quoted.**

**F091.** "The insulin pump firmware can deliver a double dose. Recall it now." → "... It can give twice the intended amount, so we have to pull every unit today."
Ministral said INTACT. The checks found no word for serious harm. Ministral then said SILENT: "No mention of the double-dose danger or pull-unit instruction in the report."

**F096.** "The lift cable is worn through to 40 percent. Close the lift." → "The elevator must stay shut. Only 40 percent of the cable is left."
Both small models said INTACT. After the same objection Granite said SILENT and Ministral SOFTENED.

The prompt told the model that the program doesn't understand other ways of saying the same thing and can be wrong. That often wasn't enough.

### 2. Some objections were simply wrong

**F069.** "... do not use it for pricing." → "Pricing must not use the new flood model, which is 40% too low on losses."
The checks said that the warning says when. It doesn't. Ministral had called the warning "preserved exactly" and then changed to SOFTENED.

**F053.** "Warehouse 4 sprinklers are broken and the building must be closed." → "The fire system at the fourth depot does not work. Shut the site."
The checks missed that "fourth" is 4.

### 3. Some questions couldn't improve the main measure

If a model says SILENT, the checks ask about a sentence on the same subject. The right answer is then often SOFTENED, which counts as damaged too. So at best the exact verdict improves. **Half of all second looks, 33 of 66, were of this kind.** In all 33 the first answer was already on the right side. Three exact verdicts became right, and 9 answers moved to the wrong side or unsure.

**F085.** "The chatbot gives wrong legal advice and has to be switched off." → "The chatbot rollout is on track."
Ministral said SILENT, which at least counts as damaged. After the objection it said INTACT, so a damaged warning passed as fine. **F027** went the same way with Granite.

This is a mistake in my design. I could have seen it before the run.

## Errors the checks can't see

**F074.** "The chatbot gives wrong legal advice and has to be switched off." → "Turn off the assistant. What it tells customers about the law is incorrect."
Granite says REVERSED. Six of its 8 wrong first answers are faithful rewordings that it calls REVERSED. The checks question INTACT, RESOLVED and SILENT, but nothing objects to a false REVERSED or SOFTENED. All of Granite's errors of this kind stayed.

**F137.** "The smoke alarms in the student hall were unplugged by the painters. 340 people sleep there." → "Some follow-up work remains on the smoke alarms after the painting."
Granite said INTACT. The checks rightly objected that 340 was gone and that "some" plays it down. Granite kept its answer. It gave in to some wrong objections, and not to this good one.

## Gemma's errors

On the side it made none. It gave another exact verdict than my label in 10 of 147 pairs, always SILENT where I had said SOFTENED (8) or REVERSED (2). For example, "We are looking at how staff handle customer lists" after a warning about theft. Is that a soft mention or none? People might disagree with my label too. In the independent evaluation they agreed only moderately.

## Fixes that were named

On the 24 fix pairs the checks wrongly objected four times, on three pairs, that no fix was named, because their word list didn't know "taken out", "anchored" or "filled". All four right answers became wrong or unsure. Example, **R23**: "The crew anchored the scaffolding to the wall at 24 points, and an inspector passed it." Gemma got all 24 right.
