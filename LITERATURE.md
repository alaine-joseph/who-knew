# Related research, and what it leaves open

Read in December 2026. I read the papers below in full text, except where a row says otherwise. This is a structured reading of thirteen papers found by a few searches, not a systematic review. There will be relevant work I missed, so nothing here is a claim to be first.

**How I searched:** queries on repeated AI summarising, omissions in summaries, fact checking of summaries, lost uncertainty, and bad news in organisations. I kept papers that measure what gets lost or changed between a text and a later text.

## The two closest papers

| | LLM as a Broken Telephone | Detecting Omissions in LLM-Generated Medical Summaries | Who Knew? |
|---|---|---|---|
| Source | [Mohamed et al., 2025](https://arxiv.org/abs/2502.20258) | [Oukelmoun et al., EMNLP 2025 Industry](https://aclanthology.org/2025.emnlp-industry.22) | This repository |
| Objective | Does information distort when a model processes its own output again and again? | Find omissions cheaply, without a large model | Say what each report in a chain did to one warning |
| Method | Up to 100 rounds of translating there and back, or rephrasing. No summarising | Word embeddings and anomaly detection on the report and its summary | Rules for severity, urgency, certainty and action, with a small sentence model |
| Data | 150 documents from each of three sets: book summaries, scripts, news | 1,348 synthetic French medical reports with summaries. Omissions made by removing about half of the sentences | 226 invented pairs, three historical chains, two public datasets of labelled summaries |
| Judged by | Similarity measures, and FActScore with an AI as judge | Labels known from how the data was made. Two surgeons checked a part (κ = 0.82) | Ten independent people on 40 pairs (α 0.47, or 0.55 for the primary five). My labels on the rest |
| Finding | Distortion builds up. A low temperature and a tighter prompt reduce it | F1 0.91, against 0.85 for the best GPT-based method tested | See [METHODOLOGY.md](METHODOLOGY.md) |
| Limits | Models with 7 to 9 billion parameters, general texts, one overall score. It doesn't ask whether *critical* facts fare differently | Large artificial omissions in one field and language. Present or missing, no milder forms | Small, invented, one author, English, and no proof yet that it beats simpler methods |

## Other close work

| Paper | What it does | What it found | What that means here |
|---|---|---|---|
| [Dhanda, preprint, not peer reviewed](https://www.researchsquare.com/article/rs-11019497/v1) (abstract only) | One risk fact and one routine fact in each of 50 synthetic psychiatric notes, four small models, with and without a safety instruction | 4% to 26% of risk facts omitted. The instruction helped only the worst model (26% to 8%) and cost routine facts in three of four | **The nearest design to my relay test.** Mine adds ten levels and larger models, with fewer cases |
| [CARE, Bedi et al., 2026](https://arxiv.org/abs/2606.08969) | Marks possible omissions in medical summaries with a statistical bound on how many are missed | In a small study, reviewers' coverage of omissions rose from 50.4% to 79.0% | Stronger guarantees than mine. It names severity weights as a possible extension |
| [MED-OMIT, Schumacher et al., 2024](https://arxiv.org/abs/2311.08303) | Weighs each omitted fact by its importance for the diagnosis | Annotators agreed 80% of the time with its call on what was omitted | Weighing omissions by importance **has been done**, in medicine |
| [OLDS, Zou et al., 2023](https://arxiv.org/abs/2211.07145) | Labels omissions in dialogue summaries from five datasets | Omission strongly affects quality, and is hard to detect | Omission detection is an established task |
| [Telephone game, Perez et al., ICLR 2025](https://arxiv.org/abs/2407.04503) | Chains of models that rephrase, continue or take inspiration from a text | Small biases add up. Open instructions cause more drift | It follows tone and length, not single facts |
| [Generalization bias, Peters and Chin-Yee, 2025](https://arxiv.org/abs/2504.00025) | 4,900 AI summaries of science texts | AI summaries were nearly five times as likely as human ones to generalise too broadly, even when asked for accuracy | Lost qualifiers are one kind of "softened", here in the other direction |
| [SPICED, Wright et al., 2022](https://arxiv.org/abs/2210.13001) | 6,000 pairs of findings, labelled for how much the information changed | Similarity scores alone don't show whether it is the same finding | A graded measure of change exists, for science news |
| [Certainty in science news, Pei and Jurgens, 2021](https://arxiv.org/abs/2109.14776) | Labels how certain a finding sounds, in papers and in news | News reported findings with **less** certainty | Certainty can be measured. One of my four measures does it more crudely |
| [SummaC, Laban et al., 2022](https://arxiv.org/abs/2111.09525) | Entailment models that check a summary sentence by sentence | 74.4% balanced accuracy on six datasets | The standard cheap method. It is one of the comparisons in my evaluation |
| [FineSurE, Song et al., 2024](https://arxiv.org/abs/2407.00908) | A language model checks which key facts a summary holds | Agrees with people about as well as they agree with each other (α 0.65 and 0.66) | A direct rival to my rules, and the source of my first outside labels |
| [UniSumEval, Lee et al., Findings of EMNLP 2024](https://arxiv.org/abs/2409.19898) | Key-fact labels by people for nine kinds of text | People agree only moderately on whether a fact is there (α 0.58) | The source of my unseen test. The agreement limits how well anything can score |

On people rather than models, there is long-standing research on why bad news doesn't travel upward, often called the MUM effect or organisational silence. I have read only abstracts of it, for example [Tourish and Robson, 2003](https://doi.org/10.1108/13632540410807628), and draw no conclusions from it here.

## What Who Knew? can't claim

- Finding omissions, weighing them by importance, checking summaries for facts, and studying repeated AI rewriting have all been done, with more data and better validation.
- Comparing a serious fact with a routine one has been done, in the preprint above.

## What I didn't find, and could defend with evidence

1. **Kinds of damage to one warning.** The omission papers above ask whether something is present. I didn't find labelled data that separates *missing*, *milder* and *contradicted* for the same warning in workplace reports. The labelling study is a small first step.
2. **Critical facts over many steps.** The repeated-rewriting papers score whole texts, and the risk-fact preprint has one step. I didn't find a study of both together. My relay test is a pilot of that.
3. **Where in a chain it happened.** I didn't find a tool that names the report in which a warning changed, and separates that from a problem that was really fixed.

Each is a gap in what I found, not a proof that nobody has done it.

## What would show that the method contributes something

It has to beat the simple methods, the entailment model and a language model with the same instructions, on labels from independent people. [The plan](evaluation/v1/PLAN.md) sets that bar in advance. If a language model does better, then the honest contribution is the task, the data and the comparison, not the rules.

**That is what happened.** In [the evaluation](REPORT.md) the rules beat none of the seven other methods by the plan's standard, and language models did much better.
