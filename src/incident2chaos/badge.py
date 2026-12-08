"""Coverage of a team's own coded postmortems, and an SVG badge for a README."""

import glob
import os

from .codebook import injectability
from .coverage import wilson
from .generate import load_report

LABEL = "Primary faults we can inject"
NONE_STATED = "No primary faults stated"
GREY = "#555"


def reports_coverage(folder):
    """Share of a folder's coded reports (YAML or JSON) whose primary fault a chaos tool injects directly.

    Each report file counts once, whatever fault class it names. A report states a primary fault when
    its primary_fault (or, without one, the first of its faults) is F1 to F20; F99 or nothing is not stated.
    """
    paths = sorted(p for ext in ("*.yaml", "*.yml", "*.json")
                   for p in glob.glob(os.path.join(folder, "**", ext), recursive=True))
    counts = {"A": 0, "P": 0, "N": 0, "NS": 0}
    not_stated = []
    for path in paths:
        report = load_report(path)
        value = injectability(report.primary_fault or "F99", report.source)
        counts[value] += 1
        if value == "NS":
            not_stated.append(os.path.relpath(path, folder))
    stated = counts["A"] + counts["P"] + counts["N"]
    low, high = wilson(counts["A"], stated)
    return {"reports": len(paths), "stated": stated, **counts, "not_stated": not_stated,
            "A_share": counts["A"] / stated if stated else 0.0, "A_low": low, "A_high": high}


def whole_percent(part, whole):
    """part of whole as a whole percent, halves rounded up (1 of 8 is 13%), in integers so no float drifts."""
    return (200 * part + whole) // (2 * whole)


def badge_value(result):
    """The badge's value: "A of S (P%)", S the reports that state a primary fault."""
    return f"{result['A']} of {result['stated']} ({whole_percent(result['A'], result['stated'])}%)"


def _text_width(text):
    return 7 * len(text) + 12  # Verdana at 11px runs about 7px a character


def badge_svg(result):
    """A flat badge. Scored: the label on grey, "A of S (P%)" on a colour by band.
    No report states a primary fault: one grey box saying so, with no percentage."""
    if result["stated"] == 0:
        width = _text_width(NONE_STATED)
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="20" role="img" '
                f'aria-label="{NONE_STATED}"><title>{NONE_STATED}</title>'
                f'<rect width="{width}" height="20" fill="{GREY}"/>'
                f'<g fill="#fff" text-anchor="middle" font-family="Verdana,DejaVu Sans,sans-serif" font-size="11">'
                f'<text x="{width / 2}" y="14">{NONE_STATED}</text></g></svg>')
    value = badge_value(result)
    share = result["A_share"]
    colour = "#1F7A3D" if share >= 0.75 else "#B7791F" if share >= 0.5 else "#B42318"
    left, right = _text_width(LABEL), _text_width(value)
    width = left + right
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="20" role="img" '
            f'aria-label="{LABEL}: {value}"><title>{LABEL}: {value}</title>'
            f'<rect width="{left}" height="20" fill="{GREY}"/>'
            f'<rect x="{left}" width="{right}" height="20" fill="{colour}"/>'
            f'<g fill="#fff" text-anchor="middle" font-family="Verdana,DejaVu Sans,sans-serif" font-size="11">'
            f'<text x="{left / 2}" y="14">{LABEL}</text><text x="{left + right / 2}" y="14">{value}</text></g></svg>')
