# The final experiment: do evidence checks help a small language model?

**No.** Fixed checks that question a model's verdict made two small local models worse. A larger local model, asked once without checks, made no error on healthy or damaged. This was the last planned experiment of Who Knew?

| Read | For |
|---|---|
| [SUMMARY.md](SUMMARY.md) | One page: question, method, results, limits |
| [REPORT.md](REPORT.md) | The full report |
| [ERRORS.md](ERRORS.md) | What went right and wrong, with real cases |
| [ARCHITECTURE.md](ARCHITECTURE.md) | Diagrams of the original program, the hybrid and the comparisons |
| [TABLES.md](TABLES.md) | Every number with its numerator and denominator |
| [PROTOCOL.md](PROTOCOL.md), [SEAL.json](SEAL.json) | The plan, sealed before the main run |

Everything in this folder is an experiment. The Who Knew? program, its website and its [independent evaluation](../../REPORT.md) are unchanged.

## The files

| File | What it does |
|---|---|
| `config.json` | Exact models, versions, checksums, licences and settings |
| `GUIDE.md`, `prompts.py` | What the models were asked |
| `checks.py` | The fixed checks |
| `local.py`, `run.py` | Ask a model on this computer, store every raw answer |
| `data.py`, `resolution.py`, `critical.json` | The cases, kept in separate parts |
| `stats.py`, `score.py` | Equal coverage, intervals, scores and the decision rule |
| `power.py`, `seal.py` | The power simulation and the seal |
| `analysis.py`, `tables.py`, `figures.py` | Extra counts made after the results, tables and charts. Not sealed, and they decide nothing |
| `results/PART/raw-MODEL.jsonl` | Every answer as the model wrote it, with tokens, seconds and confidence |
| `results/PART/predictions-MODEL.jsonl` | The verdict of every system for every case |
| `results/PART/computer-MODEL.json` | Model file, settings, processor, package versions, memory and time |
| `results/PART/scores.json` | Every score |
| `results/build-granite-wrong-prompt/` | A failed trial, kept and not scored |

## Repeat it

**Check the scores without a model.** This takes about a minute. It replays every stored answer through the sealed code and compares the results.

```bash
pip install -e ".[dev]"
python -m experiments.evidence_checks.seal check
pytest -q tests/test_evidence_checks.py
```

**Calculate the scores again.** The entailment model is [nli-deberta-v3-small](https://huggingface.co/Xenova/nli-deberta-v3-small): put `tokenizer.json` and `onnx/model_quantized.onnx` in `./nli`.

```bash
pip install tokenizers
python -m experiments.evidence_checks.score feasibility --nli ./nli
python -m experiments.evidence_checks.score resolution --nli ./nli
python -m experiments.evidence_checks.score evaluation1
python -m experiments.evidence_checks.analysis
python -m experiments.evidence_checks.tables
python -m experiments.evidence_checks.figures
```

**Ask the models again.** This takes about three hours on 4 processor cores, and 16 GB of memory for the larger model. Download the three files named in `config.json` from huggingface.co into `./gguf`. Move `results/feasibility` away first, because stored answers are never asked twice.

```bash
pip install llama-cpp-python==0.3.38
python -m experiments.evidence_checks.run local feasibility granite-3b --gguf ./gguf
```

Repeat for `ministral-3b` and `gemma-12b`, and for the parts `evaluation1` and `resolution`. Another processor can round differently and change a few answers.
