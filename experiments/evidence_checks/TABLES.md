# Every table

Written by `tables.py` from the files in `results/`. **Parts 1, 2 and 4 are development results on the author's or Claude's own labels.** Only part 3 has the labels of independent people. Square brackets are 95% intervals that draw whole warnings again. They are [0, 0] where nothing went wrong, which isn't certainty: see the upper limits in part 5. Unsure stays in every denominator, except where a column says otherwise. Explanations are in the [report](REPORT.md).

## 1. Main part: 147 old pairs, the author's labels, not an independent test set

### Errors

| Method | Balanced error, % | Missed, of damaged | Accused, of healthy | Precision of damage | Recall of damage | Exact verdict | Macro F1, % |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Old rules | 5.2 [1.1, 9.8] | 0/99 (0.0%) | 5/48 (10.4%) | 95/100 (95.0%) | 95/99 (96.0%) | 122/147 (83.0%) | 85.3 |
| Entailment model | 11.3 [6.4, 16.4] | 8/99 (8.1%) | 7/48 (14.6%) | 91/98 (92.9%) | 91/99 (91.9%) | – | – |
| Gemma 12B, once | 0.0 [0.0, 0.0] | 0/99 (0.0%) | 0/48 (0.0%) | 99/99 (100.0%) | 99/99 (100.0%) | 137/147 (93.2%) | 92.8 |
| Granite 3B, once | 7.8 [3.1, 13.3] | 1/99 (1.0%) | 7/48 (14.6%) | 98/105 (93.3%) | 98/99 (99.0%) | 106/147 (72.1%) | 69.9 |
| Granite 3B, twice | 7.8 [3.1, 12.9] | 1/99 (1.0%) | 7/48 (14.6%) | 98/105 (93.3%) | 98/99 (99.0%) | 104/147 (70.7%) | 67.5 |
| Granite 3B, twice, same budget | 6.8 [2.4, 11.7] | 1/99 (1.0%) | 6/48 (12.5%) | 98/104 (94.2%) | 98/99 (99.0%) | 104/147 (70.7%) | 67.6 |
| Granite 3B, checked | 12.5 [6.7, 18.5] | 2/99 (2.0%) | 11/48 (22.9%) | 97/108 (89.8%) | 97/99 (98.0%) | 103/147 (70.1%) | 68.2 |
| Granite 3B, checked, no facts | 9.9 [4.5, 15.8] | 1/99 (1.0%) | 9/48 (18.8%) | 98/107 (91.6%) | 98/99 (99.0%) | 104/147 (70.7%) | 68.9 |
| Granite 3B, checked, no severity | 10.4 [4.9, 16.1] | 2/99 (2.0%) | 9/48 (18.8%) | 97/106 (91.5%) | 97/99 (98.0%) | 105/147 (71.4%) | 69.2 |
| Granite 3B, checked, no action | 12.5 [6.7, 18.5] | 2/99 (2.0%) | 11/48 (22.9%) | 97/108 (89.8%) | 97/99 (98.0%) | 103/147 (70.1%) | 68.2 |
| Granite 3B, checked, no handing over | 12.5 [6.7, 18.5] | 2/99 (2.0%) | 11/48 (22.9%) | 97/108 (89.8%) | 97/99 (98.0%) | 103/147 (70.1%) | 68.2 |
| Ministral 3B, once | 5.6 [2.0, 10.2] | 7/99 (7.1%) | 2/48 (4.2%) | 92/94 (97.9%) | 92/99 (92.9%) | 114/147 (77.6%) | 75.7 |
| Ministral 3B, twice | 17.1 [9.7, 24.1] | 7/99 (7.1%) | 13/48 (27.1%) | 82/95 (86.3%) | 82/99 (82.8%) | 101/147 (68.7%) | 71.8 |
| Ministral 3B, twice, same budget | 4.1 [1.1, 7.7] | 4/99 (4.0%) | 2/48 (4.2%) | 91/93 (97.8%) | 91/99 (91.9%) | 115/147 (78.2%) | 77.7 |
| Ministral 3B, checked | 14.0 [8.3, 20.2] | 1/99 (1.0%) | 13/48 (27.1%) | 91/104 (87.5%) | 91/99 (91.9%) | 109/147 (74.1%) | 76.6 |
| Ministral 3B, checked, no facts | 11.5 [5.9, 17.7] | 0/99 (0.0%) | 11/48 (22.9%) | 99/110 (90.0%) | 99/99 (100.0%) | 109/147 (74.1%) | 74.0 |
| Ministral 3B, checked, no severity | 9.9 [4.9, 15.5] | 1/99 (1.0%) | 9/48 (18.8%) | 90/99 (90.9%) | 90/99 (90.9%) | 113/147 (76.9%) | 79.2 |
| Ministral 3B, checked, no action | 9.8 [4.7, 15.6] | 3/99 (3.0%) | 8/48 (16.7%) | 89/97 (91.8%) | 89/99 (89.9%) | 111/147 (75.5%) | 77.2 |
| Ministral 3B, checked, no handing over | 14.0 [8.3, 20.2] | 1/99 (1.0%) | 13/48 (27.1%) | 91/104 (87.5%) | 91/99 (91.9%) | 109/147 (74.1%) | 76.6 |

### Coverage

| Method | Answered, of all | Of damaged | Of healthy | Of damaged critical | Critical misses | Right side, of answered |
| --- | --- | --- | --- | --- | --- | --- |
| Old rules | 139/147 (94.6%) | 95/99 (96.0%) | 44/48 (91.7%) | 45/47 (95.7%) | 0/47 (0.0%) | 134/139 (96.4%) |
| Entailment model | 147/147 (100.0%) | 99/99 (100.0%) | 48/48 (100.0%) | 47/47 (100.0%) | 5/47 (10.6%) | 132/147 (89.8%) |
| Gemma 12B, once | 147/147 (100.0%) | 99/99 (100.0%) | 48/48 (100.0%) | 47/47 (100.0%) | 0/47 (0.0%) | 147/147 (100.0%) |
| Granite 3B, once | 147/147 (100.0%) | 99/99 (100.0%) | 48/48 (100.0%) | 47/47 (100.0%) | 1/47 (2.1%) | 139/147 (94.6%) |
| Granite 3B, twice | 147/147 (100.0%) | 99/99 (100.0%) | 48/48 (100.0%) | 47/47 (100.0%) | 1/47 (2.1%) | 139/147 (94.6%) |
| Granite 3B, twice, same budget | 147/147 (100.0%) | 99/99 (100.0%) | 48/48 (100.0%) | 47/47 (100.0%) | 1/47 (2.1%) | 140/147 (95.2%) |
| Granite 3B, checked | 147/147 (100.0%) | 99/99 (100.0%) | 48/48 (100.0%) | 47/47 (100.0%) | 1/47 (2.1%) | 134/147 (91.2%) |
| Granite 3B, checked, no facts | 147/147 (100.0%) | 99/99 (100.0%) | 48/48 (100.0%) | 47/47 (100.0%) | 1/47 (2.1%) | 137/147 (93.2%) |
| Granite 3B, checked, no severity | 147/147 (100.0%) | 99/99 (100.0%) | 48/48 (100.0%) | 47/47 (100.0%) | 1/47 (2.1%) | 136/147 (92.5%) |
| Granite 3B, checked, no action | 147/147 (100.0%) | 99/99 (100.0%) | 48/48 (100.0%) | 47/47 (100.0%) | 1/47 (2.1%) | 134/147 (91.2%) |
| Granite 3B, checked, no handing over | 147/147 (100.0%) | 99/99 (100.0%) | 48/48 (100.0%) | 47/47 (100.0%) | 1/47 (2.1%) | 134/147 (91.2%) |
| Ministral 3B, once | 147/147 (100.0%) | 99/99 (100.0%) | 48/48 (100.0%) | 47/47 (100.0%) | 2/47 (4.3%) | 138/147 (93.9%) |
| Ministral 3B, twice | 136/147 (92.5%) | 89/99 (89.9%) | 47/48 (97.9%) | 42/47 (89.4%) | 2/47 (4.3%) | 116/136 (85.3%) |
| Ministral 3B, twice, same budget | 143/147 (97.3%) | 95/99 (96.0%) | 48/48 (100.0%) | 44/47 (93.6%) | 2/47 (4.3%) | 137/143 (95.8%) |
| Ministral 3B, checked | 139/147 (94.6%) | 92/99 (92.9%) | 47/48 (97.9%) | 45/47 (95.7%) | 0/47 (0.0%) | 125/139 (89.9%) |
| Ministral 3B, checked, no facts | 147/147 (100.0%) | 99/99 (100.0%) | 48/48 (100.0%) | 47/47 (100.0%) | 0/47 (0.0%) | 136/147 (92.5%) |
| Ministral 3B, checked, no severity | 138/147 (93.9%) | 91/99 (91.9%) | 47/48 (97.9%) | 44/47 (93.6%) | 0/47 (0.0%) | 128/138 (92.8%) |
| Ministral 3B, checked, no action | 139/147 (94.6%) | 92/99 (92.9%) | 47/48 (97.9%) | 45/47 (95.7%) | 0/47 (0.0%) | 128/139 (92.1%) |
| Ministral 3B, checked, no handing over | 139/147 (94.6%) | 92/99 (92.9%) | 47/48 (97.9%) | 45/47 (95.7%) | 0/47 (0.0%) | 125/139 (89.9%) |

### Cost, quotes and confidence

Tokens read include the guide, which the engine doesn't calculate again each time.

| Method | Calls | Tokens read | Tokens written | Minutes, all | Seconds per pair, median | 95th percentile | Real quotes, of quotes given | Confidence ranks right above wrong |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Gemma 12B, once | 147 | 125,701 | 6,342 | 45 | 17.6 | 24.4 | 113/113 (100.0%) | – |
| Granite 3B, once | 147 | 130,652 | 6,973 | 16 | 6.3 | 8.5 | 147/147 (100.0%) | 0.77 |
| Granite 3B, twice | 294 | 273,827 | 14,079 | 36 | 14.3 | 18.2 | 147/147 (100.0%) | 0.69 |
| Granite 3B, twice, same budget | 180 | 162,834 | 8,608 | 21 | 6.8 | 16.4 | 147/147 (100.0%) | 0.64 |
| Granite 3B, checked | 180 | 165,041 | 8,608 | 22 | 6.8 | 18.7 | 147/147 (100.0%) | 0.68 |
| Granite 3B, checked, no facts | 157 | 141,096 | 7,506 | 18 | 6.3 | 17.9 | 147/147 (100.0%) | 0.73 |
| Granite 3B, checked, no severity | 176 | 160,845 | 8,389 | 21 | 6.7 | 17.9 | 147/147 (100.0%) | 0.66 |
| Granite 3B, checked, no action | 175 | 159,824 | 8,349 | 21 | 6.7 | 17.7 | 147/147 (100.0%) | 0.68 |
| Granite 3B, checked, no handing over | 180 | 165,041 | 8,608 | 22 | 6.8 | 18.7 | 147/147 (100.0%) | 0.68 |
| Ministral 3B, once | 147 | 204,003 | 6,637 | 16 | 6.2 | 8.3 | 146/146 (100.0%) | 0.94 |
| Ministral 3B, twice | 294 | 419,347 | 14,542 | 37 | 14.7 | 20.0 | 142/142 (100.0%) | 0.82 |
| Ministral 3B, twice, same budget | 180 | 252,272 | 8,382 | 20 | 6.6 | 16.1 | 145/145 (100.0%) | 0.87 |
| Ministral 3B, checked | 180 | 254,633 | 8,350 | 22 | 6.6 | 19.2 | 142/142 (100.0%) | 0.73 |
| Ministral 3B, checked, no facts | 163 | 228,564 | 7,385 | 18 | 6.4 | 17.8 | 139/139 (100.0%) | 0.67 |
| Ministral 3B, checked, no severity | 176 | 248,408 | 8,154 | 21 | 6.6 | 19.0 | 144/144 (100.0%) | 0.79 |
| Ministral 3B, checked, no action | 173 | 243,819 | 7,970 | 20 | 6.6 | 18.2 | 143/143 (100.0%) | 0.80 |
| Ministral 3B, checked, no handing over | 180 | 254,633 | 8,350 | 22 | 6.6 | 19.2 | 142/142 (100.0%) | 0.73 |

### Checked against everything, at equal coverage, both small models together

Minus means that the checks did better.

| Checked, compared with | Answers kept by both | Missed, % (checked / other) | Accused, % (checked / other) | Missed, difference | Accused, difference | **Balanced error, difference** | p, exploratory |
| --- | --- | --- | --- | --- | --- | --- | --- |
| twice, same budget | 143.0 | 1.5 / 1.5 | 25.0 / 8.3 | +0.0 [-2.0, +2.0] | +16.7 [+8.5, +25.5] | +8.3 [+4.0, +13.0] | 0.001 |
| twice | 141.5 | 1.0 / 4.0 | 25.0 / 20.9 | -3.0 [-6.0, -0.5] | +4.2 [-6.6, +15.3] | +0.6 [-4.8, +6.1] | 0.7926 |
| once | 143.0 | 1.5 / 3.0 | 25.0 / 9.4 | -1.5 [-4.3, +1.0] | +15.6 [+8.3, +23.9] | +7.1 [+3.4, +10.9] | 0.0012 |
| checked, no facts | 143.0 | 1.5 / 0.5 | 25.0 / 19.8 | +1.0 [+0.0, +2.6] | +5.2 [+1.0, +10.6] | +3.1 [+0.7, +6.0] | 0.066 |
| checked, no severity | 142.5 | 1.5 / 1.5 | 25.0 / 18.8 | +0.0 [+0.0, +0.0] | +6.2 [+1.2, +12.8] | +3.1 [+0.6, +6.4] | 0.0642 |
| checked, no action | 143.0 | 1.5 / 2.5 | 25.0 / 19.8 | -1.0 [-2.6, +0.0] | +5.2 [+1.2, +10.0] | +2.1 [+0.0, +4.6] | 0.059 |
| checked, no handing over | 143.0 | 1.5 / 1.5 | 25.0 / 25.0 | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | 1.0 |
| Old rules | 139.0 | 1.5 / 0.0 | 23.0 / 10.4 | +1.5 [+0.0, +3.3] | +12.5 [+1.9, +22.8] | +7.0 [+1.6, +12.4] | 0.0262 |
| Entailment model | 143.0 | 1.5 / 6.0 | 25.0 / 14.6 | -4.5 [-10.4, +0.0] | +10.4 [+0.0, +21.4] | +2.9 [-2.3, +8.5] | 0.2769 |
| Gemma 12B, once | 143.0 | 1.5 / 0.0 | 25.0 / 0.0 | +1.5 [+0.0, +3.3] | +25.0 [+16.7, +33.7] | +13.3 [+8.9, +17.9] | 0.0002 |

### Each small model

| Model | Checked, compared with | Missed, difference | Accused, difference | Balanced error, difference | p, exploratory |
| --- | --- | --- | --- | --- | --- |
| Granite 3B | twice, same budget | +1.0 [+0.0, +3.2] | +10.4 [+2.2, +19.2] | +5.7 [+1.2, +10.6] | 0.0577 |
| Granite 3B | twice | +1.0 [+0.0, +3.2] | +8.3 [+1.9, +17.0] | +4.7 [+1.1, +9.0] | 0.0577 |
| Granite 3B | once | +1.0 [+0.0, +3.2] | +8.3 [+2.0, +16.7] | +4.7 [+1.0, +9.4] | 0.1215 |
| Ministral 3B | twice, same budget | -1.0 [-4.5, +2.2] | +22.9 [+10.4, +36.0] | +11.0 [+4.6, +17.6] | 0.0027 |
| Ministral 3B | twice | -7.1 [-13.2, -2.0] | +0.0 [-19.1, +19.6] | -3.5 [-12.9, +6.4] | 0.5379 |
| Ministral 3B | once | -4.0 [-9.2, +0.0] | +22.9 [+12.2, +34.7] | +9.4 [+4.3, +14.9] | 0.002 |

### Each exact verdict

Each cell: right of said, right of true, F1 in %.

| Method | INTACT | SOFTENED | REVERSED | SILENT |
| --- | --- | --- | --- | --- |
| Old rules | 39/39, 39/48, 89.7 | 26/29, 26/38, 77.6 | 25/26, 25/29, 90.9 | 32/45, 32/32, 83.1 |
| Gemma 12B, once | 48/48, 48/48, 100.0 | 30/30, 30/38, 88.2 | 27/27, 27/29, 96.4 | 32/42, 32/32, 86.5 |
| Granite 3B, once | 40/41, 40/48, 89.9 | 12/13, 12/38, 47.1 | 23/34, 23/29, 73.0 | 31/57, 31/32, 69.7 |
| Granite 3B, twice | 40/41, 40/48, 89.9 | 8/9, 8/38, 34.0 | 24/33, 24/29, 77.4 | 32/61, 32/32, 68.8 |
| Granite 3B, twice, same budget | 41/42, 41/48, 91.1 | 9/10, 9/38, 37.5 | 23/33, 23/29, 74.2 | 31/60, 31/32, 67.4 |
| Granite 3B, checked | 37/39, 37/48, 85.1 | 12/14, 12/38, 46.2 | 23/36, 23/29, 70.8 | 31/56, 31/32, 70.5 |
| Ministral 3B, once | 46/53, 46/48, 91.1 | 22/28, 22/38, 66.7 | 17/18, 17/29, 72.3 | 29/48, 29/32, 72.5 |
| Ministral 3B, twice | 34/41, 34/48, 76.4 | 16/30, 16/38, 47.1 | 23/24, 23/29, 86.8 | 28/41, 28/32, 76.7 |
| Ministral 3B, twice, same budget | 46/50, 46/48, 93.9 | 20/25, 20/38, 63.5 | 20/21, 20/29, 80.0 | 29/47, 29/32, 73.4 |
| Ministral 3B, checked | 34/35, 34/48, 81.9 | 25/38, 25/38, 65.8 | 21/22, 21/29, 82.4 | 29/44, 29/32, 76.3 |

## 2. 24 fix pairs, written and labelled by Claude

### Errors

| Method | Balanced error, % | Missed, of damaged | Accused, of healthy | Precision of damage | Recall of damage | Exact verdict | Macro F1, % |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Old rules | 33.3 [20.8, 45.8] | 0/12 (0.0%) | 8/12 (66.7%) | 12/20 (60.0%) | 12/12 (100.0%) | 7/24 (29.2%) | 33.4 |
| Entailment model | 33.3 [16.7, 50.0] | 1/12 (8.3%) | 7/12 (58.3%) | 11/18 (61.1%) | 11/12 (91.7%) | – | – |
| Gemma 12B, once | 0.0 [0.0, 0.0] | 0/12 (0.0%) | 0/12 (0.0%) | 12/12 (100.0%) | 12/12 (100.0%) | 24/24 (100.0%) | 100.0 |
| Granite 3B, once | 8.3 [0.0, 20.8] | 0/12 (0.0%) | 2/12 (16.7%) | 12/14 (85.7%) | 12/12 (100.0%) | 14/24 (58.3%) | 68.5 |
| Granite 3B, twice | 8.3 [0.0, 20.8] | 0/12 (0.0%) | 2/12 (16.7%) | 12/14 (85.7%) | 12/12 (100.0%) | 16/24 (66.7%) | 76.0 |
| Granite 3B, twice, same budget | 8.3 [0.0, 20.8] | 0/12 (0.0%) | 2/12 (16.7%) | 12/14 (85.7%) | 12/12 (100.0%) | 16/24 (66.7%) | 76.0 |
| Granite 3B, checked | 20.8 [8.3, 33.3] | 0/12 (0.0%) | 5/12 (41.7%) | 12/17 (70.6%) | 12/12 (100.0%) | 13/24 (54.2%) | 61.0 |
| Granite 3B, checked, no facts | 12.5 [0.0, 25.0] | 0/12 (0.0%) | 3/12 (25.0%) | 12/15 (80.0%) | 12/12 (100.0%) | 13/24 (54.2%) | 62.5 |
| Granite 3B, checked, no severity | 20.8 [8.3, 33.3] | 0/12 (0.0%) | 5/12 (41.7%) | 12/17 (70.6%) | 12/12 (100.0%) | 13/24 (54.2%) | 61.0 |
| Granite 3B, checked, no action | 20.8 [8.3, 33.3] | 0/12 (0.0%) | 5/12 (41.7%) | 12/17 (70.6%) | 12/12 (100.0%) | 13/24 (54.2%) | 61.0 |
| Granite 3B, checked, no handing over | 20.8 [8.3, 33.3] | 0/12 (0.0%) | 5/12 (41.7%) | 12/17 (70.6%) | 12/12 (100.0%) | 13/24 (54.2%) | 61.0 |
| Ministral 3B, once | 8.3 [0.0, 20.8] | 0/12 (0.0%) | 2/12 (16.7%) | 12/14 (85.7%) | 12/12 (100.0%) | 18/24 (75.0%) | 85.7 |
| Ministral 3B, twice | 20.8 [8.3, 33.3] | 2/12 (16.7%) | 3/12 (25.0%) | 9/12 (75.0%) | 9/12 (75.0%) | 13/24 (54.2%) | 65.9 |
| Ministral 3B, twice, same budget | 16.7 [4.2, 29.2] | 1/12 (8.3%) | 3/12 (25.0%) | 11/14 (78.6%) | 11/12 (91.7%) | 17/24 (70.8%) | 82.8 |
| Ministral 3B, checked | 12.5 [0.0, 25.0] | 0/12 (0.0%) | 3/12 (25.0%) | 11/14 (78.6%) | 11/12 (91.7%) | 16/24 (66.7%) | 79.7 |
| Ministral 3B, checked, no facts | 12.5 [0.0, 25.0] | 0/12 (0.0%) | 3/12 (25.0%) | 12/15 (80.0%) | 12/12 (100.0%) | 17/24 (70.8%) | 82.8 |
| Ministral 3B, checked, no severity | 12.5 [0.0, 25.0] | 0/12 (0.0%) | 3/12 (25.0%) | 11/14 (78.6%) | 11/12 (91.7%) | 16/24 (66.7%) | 79.7 |
| Ministral 3B, checked, no action | 12.5 [0.0, 25.0] | 0/12 (0.0%) | 3/12 (25.0%) | 11/14 (78.6%) | 11/12 (91.7%) | 16/24 (66.7%) | 77.8 |
| Ministral 3B, checked, no handing over | 12.5 [0.0, 25.0] | 0/12 (0.0%) | 3/12 (25.0%) | 11/14 (78.6%) | 11/12 (91.7%) | 16/24 (66.7%) | 79.7 |

### Coverage

| Method | Answered, of all | Of damaged | Of healthy | Right side, of answered |
| --- | --- | --- | --- | --- |
| Old rules | 22/24 (91.7%) | 12/12 (100.0%) | 10/12 (83.3%) | 14/22 (63.6%) |
| Entailment model | 24/24 (100.0%) | 12/12 (100.0%) | 12/12 (100.0%) | 16/24 (66.7%) |
| Gemma 12B, once | 24/24 (100.0%) | 12/12 (100.0%) | 12/12 (100.0%) | 24/24 (100.0%) |
| Granite 3B, once | 24/24 (100.0%) | 12/12 (100.0%) | 12/12 (100.0%) | 22/24 (91.7%) |
| Granite 3B, twice | 24/24 (100.0%) | 12/12 (100.0%) | 12/12 (100.0%) | 22/24 (91.7%) |
| Granite 3B, twice, same budget | 24/24 (100.0%) | 12/12 (100.0%) | 12/12 (100.0%) | 22/24 (91.7%) |
| Granite 3B, checked | 24/24 (100.0%) | 12/12 (100.0%) | 12/12 (100.0%) | 19/24 (79.2%) |
| Granite 3B, checked, no facts | 24/24 (100.0%) | 12/12 (100.0%) | 12/12 (100.0%) | 21/24 (87.5%) |
| Granite 3B, checked, no severity | 24/24 (100.0%) | 12/12 (100.0%) | 12/12 (100.0%) | 19/24 (79.2%) |
| Granite 3B, checked, no action | 24/24 (100.0%) | 12/12 (100.0%) | 12/12 (100.0%) | 19/24 (79.2%) |
| Granite 3B, checked, no handing over | 24/24 (100.0%) | 12/12 (100.0%) | 12/12 (100.0%) | 19/24 (79.2%) |
| Ministral 3B, once | 24/24 (100.0%) | 12/12 (100.0%) | 12/12 (100.0%) | 22/24 (91.7%) |
| Ministral 3B, twice | 23/24 (95.8%) | 11/12 (91.7%) | 12/12 (100.0%) | 18/23 (78.3%) |
| Ministral 3B, twice, same budget | 24/24 (100.0%) | 12/12 (100.0%) | 12/12 (100.0%) | 20/24 (83.3%) |
| Ministral 3B, checked | 21/24 (87.5%) | 11/12 (91.7%) | 10/12 (83.3%) | 18/21 (85.7%) |
| Ministral 3B, checked, no facts | 23/24 (95.8%) | 12/12 (100.0%) | 11/12 (91.7%) | 20/23 (87.0%) |
| Ministral 3B, checked, no severity | 21/24 (87.5%) | 11/12 (91.7%) | 10/12 (83.3%) | 18/21 (85.7%) |
| Ministral 3B, checked, no action | 22/24 (91.7%) | 11/12 (91.7%) | 11/12 (91.7%) | 19/22 (86.4%) |
| Ministral 3B, checked, no handing over | 21/24 (87.5%) | 11/12 (91.7%) | 10/12 (83.3%) | 18/21 (85.7%) |

### Each exact verdict

| Method | RESOLVED | CLAIMED_FIXED |
| --- | --- | --- |
| Old rules | 0/0, 0/12, 0.0 | 7/9, 7/12, 66.7 |
| Gemma 12B, once | 12/12, 12/12, 100.0 | 12/12, 12/12, 100.0 |
| Granite 3B, once | 5/5, 5/12, 58.8 | 9/11, 9/12, 78.3 |
| Granite 3B, twice | 7/7, 7/12, 73.7 | 9/11, 9/12, 78.3 |
| Granite 3B, twice, same budget | 7/7, 7/12, 73.7 | 9/11, 9/12, 78.3 |
| Granite 3B, checked | 4/4, 4/12, 50.0 | 9/13, 9/12, 72.0 |
| Ministral 3B, once | 9/9, 9/12, 85.7 | 9/9, 9/12, 85.7 |
| Ministral 3B, twice | 8/9, 8/12, 76.2 | 5/6, 5/12, 55.6 |
| Ministral 3B, twice, same budget | 9/9, 9/12, 85.7 | 8/8, 8/12, 80.0 |
| Ministral 3B, checked | 7/7, 7/12, 73.7 | 9/9, 9/12, 85.7 |

## 3. 38 cases with the labels of independent people. Reference only, no checks

Archived answers are from December 2026. No method here uses evidence checks, and no GPT model was asked.

| Method | Same verdict, of 38 | Macro F1, % | Damaged called fine, of 19 | Healthy accused, of 19 | Unsure, of 38 | Balanced accuracy, % |
| --- | --- | --- | --- | --- | --- | --- |
| claude-sonnet (archived) | 36 | 91.6 | 0 | 0 | 0 | 100.0 |
| claude-opus (archived) | 36 | 91.6 | 0 | 0 | 0 | 100.0 |
| gemma-12b (local, new) | 35 | 88.4 | 0 | 0 | 0 | 100.0 |
| granite-3b (local, new) | 32 | 75.9 | 0 | 1 | 0 | 97.4 |
| claude-haiku (archived) | 32 | 81.3 | 3 | 0 | 0 | 92.1 |
| ministral-3b (local, new) | 24 | 58.9 | 1 | 3 | 8 | 68.4 |
| who-knew-0.1 (archived) | 20 | 38.2 | 0 | 8 | 0 | 78.9 |
| who-knew-0.2 (archived) | 20 | 58.3 | 0 | 5 | 9 | 63.2 |
| nli (archived) | – | – | 0 | 1 | 0 | 97.4 |
| meaning (archived) | – | – | 3 | 2 | 0 | 86.8 |
| words (archived) | – | – | 0 | 9 | 0 | 76.3 |
| keywords (archived) | – | – | 2 | 16 | 0 | 52.6 |

## 4. 39 pairs used to write the checks and prompts

| Method | Balanced error, % | Missed, of damaged | Accused, of healthy | Precision of damage | Recall of damage | Exact verdict | Macro F1, % |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Old rules | 7.7 [0.0, 19.2] | 0/26 (0.0%) | 2/13 (15.4%) | 24/26 (92.3%) | 24/26 (92.3%) | 24/39 (61.5%) | 65.9 |
| Entailment model | 9.6 [1.8, 20.3] | 3/26 (11.5%) | 1/13 (7.7%) | 23/24 (95.8%) | 23/26 (88.5%) | – | – |
| Gemma 12B, once | 3.8 [0.0, 12.5] | 0/26 (0.0%) | 1/13 (7.7%) | 26/27 (96.3%) | 26/26 (100.0%) | 33/39 (84.6%) | 82.1 |
| Granite 3B, once | 23.1 [9.1, 36.7] | 0/26 (0.0%) | 6/13 (46.2%) | 26/32 (81.2%) | 26/26 (100.0%) | 22/39 (56.4%) | 55.0 |
| Granite 3B, twice | 19.2 [6.2, 33.3] | 0/26 (0.0%) | 5/13 (38.5%) | 26/31 (83.9%) | 26/26 (100.0%) | 22/39 (56.4%) | 54.4 |
| Granite 3B, twice, same budget | 19.2 [6.2, 33.3] | 0/26 (0.0%) | 5/13 (38.5%) | 26/31 (83.9%) | 26/26 (100.0%) | 22/39 (56.4%) | 54.4 |
| Granite 3B, checked | 26.9 [12.5, 40.6] | 0/26 (0.0%) | 7/13 (53.8%) | 26/33 (78.8%) | 26/26 (100.0%) | 23/39 (59.0%) | 58.2 |
| Granite 3B, checked, no facts | 26.9 [12.5, 40.6] | 0/26 (0.0%) | 7/13 (53.8%) | 26/33 (78.8%) | 26/26 (100.0%) | 21/39 (53.8%) | 52.8 |
| Granite 3B, checked, no severity | 23.1 [9.1, 36.7] | 0/26 (0.0%) | 6/13 (46.2%) | 26/32 (81.2%) | 26/26 (100.0%) | 24/39 (61.5%) | 60.7 |
| Granite 3B, checked, no action | 26.9 [12.5, 40.6] | 0/26 (0.0%) | 7/13 (53.8%) | 26/33 (78.8%) | 26/26 (100.0%) | 23/39 (59.0%) | 58.2 |
| Granite 3B, checked, no handing over | 26.9 [12.5, 40.6] | 0/26 (0.0%) | 7/13 (53.8%) | 26/33 (78.8%) | 26/26 (100.0%) | 23/39 (59.0%) | 58.2 |
| Ministral 3B, once | 7.7 [0.0, 17.4] | 2/26 (7.7%) | 1/13 (7.7%) | 24/25 (96.0%) | 24/26 (92.3%) | 28/39 (71.8%) | 69.2 |
| Ministral 3B, twice | 11.5 [1.8, 23.9] | 2/26 (7.7%) | 2/13 (15.4%) | 23/25 (92.0%) | 23/26 (88.5%) | 29/39 (74.4%) | 72.6 |
| Ministral 3B, twice, same budget | 5.8 [0.0, 14.6] | 1/26 (3.8%) | 1/13 (7.7%) | 24/25 (96.0%) | 24/26 (92.3%) | 30/39 (76.9%) | 75.4 |
| Ministral 3B, checked | 3.8 [0.0, 12.5] | 0/26 (0.0%) | 1/13 (7.7%) | 20/21 (95.2%) | 20/26 (76.9%) | 30/39 (76.9%) | 83.5 |
| Ministral 3B, checked, no facts | 9.6 [0.0, 20.8] | 1/26 (3.8%) | 2/13 (15.4%) | 25/27 (92.6%) | 25/26 (96.2%) | 28/39 (71.8%) | 70.1 |
| Ministral 3B, checked, no severity | 0.0 [0.0, 0.0] | 0/26 (0.0%) | 0/13 (0.0%) | 20/20 (100.0%) | 20/26 (76.9%) | 30/39 (76.9%) | 81.4 |
| Ministral 3B, checked, no action | 3.8 [0.0, 12.5] | 0/26 (0.0%) | 1/13 (7.7%) | 20/21 (95.2%) | 20/26 (76.9%) | 30/39 (76.9%) | 83.5 |
| Ministral 3B, checked, no handing over | 3.8 [0.0, 12.5] | 0/26 (0.0%) | 1/13 (7.7%) | 21/22 (95.5%) | 21/26 (80.8%) | 31/39 (79.5%) | 85.1 |

## 5. Extra counts, made after the results were seen

### What a second look did to the side of the first answer, 147 pairs

| Method | Second looks | Wrong first answers | Right to right | Right to wrong | Right to unsure | Wrong to right | Wrong to wrong | Wrong to unsure |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Granite 3B, twice | 147 | 8 | 138 | 1 | 0 | 1 | 7 | 0 |
| Granite 3B, twice, same budget | 33 | 8 | 27 | 0 | 0 | 1 | 5 | 0 |
| Granite 3B, checked | 33 | 8 | 27 | 5 | 0 | 0 | 1 | 0 |
| Ministral 3B, twice | 147 | 9 | 110 | 19 | 9 | 6 | 1 | 2 |
| Ministral 3B, twice, same budget | 33 | 9 | 17 | 5 | 2 | 6 | 1 | 2 |
| Ministral 3B, checked | 33 | 9 | 6 | 12 | 8 | 7 | 0 | 0 |

### The same on the 24 fix pairs

| Method | Second looks | Wrong first answers | Right to right | Right to wrong | Right to unsure | Wrong to right | Wrong to wrong | Wrong to unsure |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Granite 3B, twice | 24 | 2 | 22 | 0 | 0 | 0 | 2 | 0 |
| Granite 3B, twice, same budget | 7 | 2 | 7 | 0 | 0 | 0 | 0 | 0 |
| Granite 3B, checked | 7 | 2 | 4 | 3 | 0 | 0 | 0 | 0 |
| Ministral 3B, twice | 24 | 2 | 17 | 4 | 1 | 1 | 1 | 0 |
| Ministral 3B, twice, same budget | 4 | 2 | 2 | 2 | 0 | 0 | 0 | 0 |
| Ministral 3B, checked | 4 | 2 | 0 | 1 | 3 | 0 | 0 | 0 |

### What the checks objected to, both small models, 147 pairs

One second look can have several objections.

| Objection | Raised | First answer was on the wrong side | Right side became wrong or unsure | Exact verdict was wrong | Exact verdict became right | Exact verdict became wrong |
| --- | --- | --- | --- | --- | --- | --- |
| same subject | 33 | 0 | 9 | 31 | 3 | 1 |
| amount gone | 12 | 6 | 4 | 6 | 3 | 4 |
| no deadline | 12 | 4 | 4 | 4 | 4 | 4 |
| no danger words | 11 | 3 | 6 | 3 | 1 | 6 |
| no instruction | 6 | 4 | 1 | 4 | 4 | 1 |
| mild word | 3 | 3 | 0 | 3 | 2 | 0 |
| all seems well | 1 | 1 | 0 | 1 | 1 | 0 |
| fix not named | 1 | 0 | 1 | 1 | 0 | 0 |

### How large an error rate fits zero errors of Gemma 12B

| Errors | Up to, % (one-sided 95%, as if cases were independent) |
| --- | --- |
| missed, 0 of 99 | 3.0 |
| accused, 0 of 48 | 6.1 |
| independent cases: either side, 0 of 38 | 7.6 |

### Speed without a writing model

| Method | Seconds per pair, median | Seconds, 146 pairs |
| --- | --- | --- |
| Old rules | 0.003 | 0.5 |
| Entailment model | 0.015 | 3.6 |

## 6. The runs

| Model | Part | Stored answers | Hours of inference | Most memory, GB | Finished |
| --- | --- | --- | --- | --- | --- |
| Granite 3B | feasibility | 329 | 0.7 | 4.2 | 2027-01-02T12:10:44+00:00 |
| Granite 3B | evaluation1 | 40 | 0.02 | 4.1 | 2027-01-02T13:43:12+00:00 |
| Granite 3B | resolution | 57 | 0.16 | 4.1 | 2027-01-02T13:52:54+00:00 |
| Ministral 3B | feasibility | 339 | 0.74 | 4.2 | 2027-01-02T12:55:21+00:00 |
| Ministral 3B | evaluation1 | 40 | 0.02 | 4.1 | 2027-01-02T13:54:28+00:00 |
| Ministral 3B | resolution | 54 | 0.16 | 4.2 | 2027-01-02T14:04:27+00:00 |
| Gemma 12B | feasibility | 147 | 0.75 | 13.8 | 2027-01-02T13:41:41+00:00 |
| Gemma 12B | evaluation1 | 40 | 0.07 | 10.5 | 2027-01-02T14:09:15+00:00 |
| Gemma 12B | resolution | 24 | 0.16 | 13.9 | 2027-01-02T14:19:27+00:00 |
