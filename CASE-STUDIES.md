# Case studies

Three real chains of documents, read by the program. The text in `examples/` is quoted from official reports, and the verdicts are the program's own. Version 0.1 was not changed after it read cases 2 and 3.

Version 0.2 is more careful about people. It changed two verdicts from SOFTENED to UNSURE: the engineering manager in case 2, and the second warning in case 3. While I was building it, a new rule called that second warning INTACT. That was wrong, so I corrected the rule.

## 1. Challenger, 1986

The page tells this one in full. Engineers said not to launch below 53 °F. Their management reversed it, and the officials above were not told. Source: [Rogers Commission report](https://www.nasa.gov/history/rogersrep/v1ch5.htm).

## 2. Columbia, 2003

Foam struck the wing at launch. Engineers wanted photographs of the damage while the shuttle was in orbit. The request was cancelled, and seven people died during the return.

| Who | What they said | Verdict |
|---|---|---|
| Engineer | severe enough damage "could present potentially grave hazards" | the warning |
| Engineering manager, to the management team | "a potential for significant tile damage here, but thermal analysis does not indicate that there is potential for a burn-through" | UNSURE |
| Chair of the management team | "no safety of flight kind of issue, it's more of a turnaround issue" | SILENT |

Source: [Columbia Accident Investigation Board report, volume I](https://www.nasa.gov/wp-content/uploads/static/history/columbia/reports/CAIBreportv1.pdf), pages 152, 157, 161 and 162.

**What a fair reader should also know**
- The engineer printed the "grave hazards" email and showed it to a colleague, but never sent it. He told the Board that he didn't want to jump the chain of command. So the warning died before it reached the first layer above.
- Two days after the briefing he accepted an analysis that found no safety of flight issue. In the same email he said the chair had been left with the impression that all the work was finished, when it wasn't.
- UNSURE is fairer to the manager than the earlier SOFTENED. In the same briefing he said there was "a lot of uncertainty".
- The official minutes of the meeting didn't mention the debris strike.

**Where the program did badly:** it didn't recognise "Can we petition (beg) for outside agency assistance?" as a warning. It looks for danger, numbers and instructions, and this was a plea. That may be the most important sentence in the chain.

## 3. Boeing 737 MAX, 2012 to 2016

Flight software called MCAS could push the nose down without a command from the pilot.

| Who | What they said | Verdict |
|---|---|---|
| Boeing test record | "A slow reaction time scenario (> 10 seconds) found the failure to be catastrophic" | the first warning |
| Boeing engineer | "Are we vulnerable to single AOA sensor failures with the MCAS implementation or is there some checking that occurs?" | the second warning |
| Email to an FAA official | MCAS is "completely transparent to the flight crew and only operates WAY outside of the normal operating envelope" | first SILENT, second UNSURE |

Source: [House Transportation Committee final report, September 2020](https://democrats-transportation.house.gov/imo/media/doc/2020.09.15%20FINAL%20737%20MAX%20Report%20for%20Public%20Release.pdf), pages 100 and 119.

**What a fair reader should also know**
- The report says there was no specific requirement to share the test result with the FAA.
- The committee couldn't determine whether the sender of the email knew that MCAS had been redesigned.
- This isn't a chain of command inside one company. It compares what a company knew with what it told its regulator.
- I first gave the engineer's email its own level. The program then blamed it for not passing on the test, which was unfair, so both now sit in one level.
- "UNSURE" is generous. The email mentions MCAS but not the sensor.

## What the three have in common

In each case the warning was written down. The person who needed it could have found it by asking one question: *what did the people closest to this say, in their own words?*
