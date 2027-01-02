"""Draw the charts of the report from the stored scores. Written before the main run.

    python -m experiments.evidence_checks.figures
"""
import json
from html import escape

from experiments.evidence_checks.local import CONFIG, HERE
from experiments.evidence_checks.run import SMALL

INK, SOFT, GRID, BLUE, ORANGE = "#191919", "#666666", "#e4e4e4", "#257de0", "#f47230"
NAMES = {"granite-3b": "Granite 3B", "ministral-3b": "Ministral 3B", "gemma-12b": "Gemma 12B", "rules": "Old rules", "entailment": "Entailment model"}
ROW = 30


def name(system: str) -> str:
    who, _, rest = system.partition(", ")
    return NAMES.get(who, who) + (f", {rest}" if rest else "")


def text(x, y, s, size=13, color=INK, anchor="start", weight=400) -> str:
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{color}" text-anchor="{anchor}" font-weight="{weight}">{escape(str(s))}</text>'


def line(x1, y1, x2, y2, color=GRID, width=1.0, dash="") -> str:
    return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{color}" stroke-width="{width}"' + (f' stroke-dasharray="{dash}"' if dash else "") + "/>"


def page(width: int, height: int, title: str, subtitle: str, body: list[str]) -> str:
    head = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img" font-family="system-ui, Segoe UI, Helvetica, Arial, sans-serif">'
    return "\n".join([head, f"<title>{escape(title)}</title>", f'<rect width="{width}" height="{height}" fill="#ffffff"/>',
                      text(20, 30, title, 17, weight=600), text(20, 51, subtitle, 13, SOFT), *body, "</svg>"]) + "\n"


def dots(title: str, subtitle: str, rows: list[str], panels: list[tuple], left: int = 232, wide: int = 190, decimals: int = 0) -> str:
    """One panel per measure. A panel is (heading, ticks, values), a value is (middle, interval, colour). The number stands at the right."""
    gap, top = 62, 96
    bottom = top + ROW * len(rows)
    body = [text(left - 14, top + ROW * i + 20, r, anchor="end") for i, r in enumerate(rows)]
    for p, (heading, ticks, values) in enumerate(panels):
        x0 = left + p * (wide + gap)
        low, high = ticks[0], ticks[-1]

        def at(v, x0=x0, low=low, high=high):
            return x0 + wide * (min(max(v, low), high) - low) / (high - low)
        body.append(text(x0, top - 14, heading, 13, weight=600))
        body += [line(at(t), top, at(t), bottom, SOFT if t == 0 and low < 0 else GRID) + text(at(t), bottom + 18, t, 12, SOFT, "middle") for t in ticks]
        for i, (middle, interval, color) in enumerate(values):
            y = top + ROW * i + 15
            if interval:
                body.append(line(at(interval[0]), y, at(interval[1]), y, color, 2))
            body.append(f'<circle cx="{at(middle):.1f}" cy="{y}" r="5" fill="{color}" stroke="#ffffff" stroke-width="2"/>')
            body.append(text(x0 + wide + 10, y + 5, f"{middle:+.{decimals}f}" if low < 0 else f"{middle:.{decimals}f}", 12, SOFT))
    return page(left + len(panels) * (wide + gap) + 6, bottom + 36, title, subtitle, body)


def main() -> None:
    def scores(part: str) -> dict:
        return json.loads((HERE / "results" / part / "scores.json").read_text(encoding="utf-8"))
    main_run, out = scores("feasibility"), HERE / "figures"
    out.mkdir(exist_ok=True)
    systems, n = main_run["systems"], main_run["cases"]
    shown = [s for s in ("rules", "entailment") if s in systems] + [f"{m}, {s}" for m in SMALL for s in ("once", "twice", "twice, same budget", "checked")]
    shown += [f"{m}, once" for m in CONFIG["models"] if m not in SMALL and f"{m}, once" in systems]
    checked = [ORANGE if s.endswith(", checked") else BLUE for s in shown]
    panels = [(h, range(0, 101, 25), [(systems[s][k]["%"], systems[s][k]["interval"], c) for s, c in zip(shown, checked, strict=True)])
              for h, k in (("Missed, % of damaged", "missed, of damaged"), ("Accused, % of healthy", "accused, of healthy"), ("Balanced error, %", "balanced error"))]
    (out / "errors.svg").write_text(dots("Errors on the 147 old pairs, lower is better", f"{n['damaged']} damaged and {n['all'] - n['damaged']} healthy pairs, the author's labels. "
                                         "Lines are 95% intervals. Orange: with checks", [name(s) for s in shown], panels, decimals=1), encoding="utf-8")
    versus = main_run["small models together, checked against"]
    keys = [(h, f"difference in {k}, points", f"interval of {k}") for h, k in (("Missed", "missed"), ("Accused", "accused"), ("Balanced error", "balanced error"))]
    biggest = max(abs(v) for d in versus.values() for _, _, i in keys for v in (d[i] or [0]))
    edge = next(e for e in (10, 20, 30, 40, 60, 80, 100) if e >= biggest or e == 100)
    panels = [(h, (-edge, -edge // 2, 0, edge // 2, edge), [(d[k], d[i], BLUE) for d in versus.values()]) for h, k, i in keys]
    (out / "differences.svg").write_text(dots("Checked minus each alternative, in points, at equal coverage", "Both small models together. Left of zero: the checks did better. "
                                              "Lines are 95% intervals", [name(s) for s in versus], panels, decimals=1), encoding="utf-8")
    archive = scores("evaluation1")
    methods = {k: v for k, v in archive["methods"].items() if v["right, of 38"] is not None}
    order = sorted(methods, key=lambda k: -methods[k]["right, of 38"])
    label = [f"{k.split(': ')[1]} ({k.split(': ')[0]})" for k in order]
    values = [(methods[k]["right, of 38"], None, ORANGE if k.startswith("local") else BLUE) for k in order]
    (out / "archive.svg").write_text(dots("One question, no checks: same verdict as independent people", f"Cases out of {archive['cases']}. Blue: archived answers. Orange: local models. "
                                          "No system here uses the evidence checks", label, [("Right", (0, 10, 20, 30, 38), values)], wide=420), encoding="utf-8")


if __name__ == "__main__":
    main()
