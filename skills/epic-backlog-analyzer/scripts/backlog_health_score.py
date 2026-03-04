#!/usr/bin/env python3
"""Score backlog health by epic structure, story alignment, sizing, and theme coherence."""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from collections import defaultdict
from pathlib import Path
from typing import Dict, List, Set, Tuple


REQUIRED_FIELDS = ["epic", "story"]

DIMENSION_WEIGHTS = {
    "epic_structure_quality": 0.30,
    "story_categorization": 0.25,
    "epic_sizing_balance": 0.20,
    "story_theme_uniformity": 0.25,
}

SEVERITY_ORDER = {"critical": 0, "high": 1, "medium": 2}

EFFORT_MAP = {
    "missing_epic_goal": "low",
    "missing_epic_dod": "low",
    "missing_epic_scope": "low",
    "missing_epic_outcome": "low",
    "orphan_story": "low",
    "misplaced_story": "medium",
    "suspected_duplicate": "medium",
    "oversized_epic": "high",
    "undersized_epic": "medium",
    "theme_drift": "medium",
    "mixed_persona": "high",
    "mixed_domain": "high",
    "size_imbalance": "high",
}

STOPWORDS: Set[str] = {
    "the", "a", "an", "is", "are", "was", "were", "be", "been", "being",
    "have", "has", "had", "do", "does", "did", "will", "would", "could",
    "should", "may", "might", "shall", "can", "to", "of", "in", "for",
    "on", "with", "at", "by", "from", "as", "into", "through", "during",
    "before", "after", "above", "below", "between", "and", "but", "or",
    "nor", "not", "so", "yet", "both", "either", "neither", "each",
    "every", "all", "any", "few", "more", "most", "other", "some",
    "such", "no", "only", "own", "same", "than", "too", "very", "just",
    "because", "if", "when", "where", "how", "what", "which", "who",
    "whom", "this", "that", "these", "those", "i", "me", "my", "we",
    "us", "you", "your", "he", "him", "she", "her", "it", "its", "they",
    "them", "their",
    # Agile-generic terms that create false similarity
    "user", "story", "want", "need", "able", "feature", "system",
    "data", "update", "create", "view", "manage", "support", "add",
    "new", "use", "using", "allow", "enable", "ensure", "implement",
}


class Finding:
    def __init__(self, finding_id: str, finding_type: str, epic: str,
                 story: str, severity: str, recommendation: str) -> None:
        self.finding_id = finding_id
        self.finding_type = finding_type
        self.epic = epic
        self.story = story
        self.severity = severity
        self.recommendation = recommendation

    def to_dict(self) -> dict:
        return {
            "finding_id": self.finding_id,
            "type": self.finding_type,
            "epic": self.epic,
            "story": self.story,
            "severity": self.severity,
            "recommendation": self.recommendation,
        }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Score backlog health across epic structure, "
                    "story alignment, sizing, and theme coherence."
    )
    parser.add_argument("--input", required=True, help="Input backlog CSV path")
    parser.add_argument("--output", help="Output JSON path (defaults to stdout)")
    parser.add_argument("--json", action="store_true", help="Emit JSON to stdout")
    return parser.parse_args()


def read_rows(path: Path) -> List[Dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None:
            raise ValueError("Input CSV has no header row")
        missing = [f for f in REQUIRED_FIELDS if f not in reader.fieldnames]
        if missing:
            raise ValueError(f"Missing required columns: {', '.join(missing)}")
        return list(reader)


def extract_keywords(text: str) -> Set[str]:
    """Extract lowercased non-stopword tokens of length > 2."""
    tokens = re.findall(r"[a-z]+", text.lower())
    return {t for t in tokens if t not in STOPWORDS and len(t) > 2}


def jaccard_similarity(set_a: Set[str], set_b: Set[str]) -> float:
    """Compute Jaccard similarity between two keyword sets."""
    if not set_a or not set_b:
        return 0.0
    union = set_a | set_b
    return len(set_a & set_b) / len(union) if union else 0.0


def group_by_epic(rows: List[Dict[str, str]]) -> Dict[str, List[Dict[str, str]]]:
    """Group rows by epic name. Empty epic names are keyed as empty string."""
    epics: Dict[str, List[Dict[str, str]]] = defaultdict(list)
    for row in rows:
        epic_name = row.get("epic", "").strip()
        epics[epic_name].append(row)
    return dict(epics)


# ---------------------------------------------------------------------------
# Dimension 1: Epic Structure Quality
# ---------------------------------------------------------------------------

def score_epic_structure(epic_name: str, rows: List[Dict[str, str]],
                         counter: List[int]) -> Tuple[float, List[Finding]]:
    """Score one epic on structural quality. Returns (score 0-100, findings)."""
    score = 100.0
    findings: List[Finding] = []
    sample = rows[0]

    checks = [
        ("epic_goal", 30, "critical",
         f"Add a clear goal statement to epic '{epic_name}'."),
        ("epic_dod", 25, "critical",
         f"Define a testable definition of done for epic '{epic_name}'."),
        ("epic_scope", 25, "high",
         f"Add scope boundaries and exclusions to epic '{epic_name}'."),
        ("epic_outcome", 20, "medium",
         f"Specify a measurable outcome metric for epic '{epic_name}'."),
    ]

    for field, penalty, severity, recommendation in checks:
        if not sample.get(field, "").strip():
            score -= penalty
            counter[0] += 1
            findings.append(Finding(
                f"F{counter[0]:03d}", f"missing_{field}", epic_name, "",
                severity, recommendation,
            ))

    return max(score, 0.0), findings


# ---------------------------------------------------------------------------
# Dimension 2: Story Categorization (backlog-level)
# ---------------------------------------------------------------------------

def score_categorization(epics: Dict[str, List[Dict[str, str]]],
                         epic_keyword_map: Dict[str, Set[str]],
                         counter: List[int]) -> Tuple[float, List[Finding]]:
    """Score story categorization at backlog level. Returns (score 0-100, findings)."""
    score = 100.0
    findings: List[Finding] = []

    # Orphan detection
    orphan_rows = epics.get("", [])
    for row in orphan_rows:
        counter[0] += 1
        findings.append(Finding(
            f"F{counter[0]:03d}", "orphan_story", "", row.get("story", ""),
            "critical",
            f"Story '{row.get('story', '')}' has no parent epic. Assign to an epic.",
        ))
    score -= min(len(orphan_rows) * 5, 40)

    # Misplacement detection
    misplace_count = 0
    for epic_name, rows in epics.items():
        if not epic_name:
            continue
        parent_kw = epic_keyword_map.get(epic_name, set())
        for row in rows:
            story_text = f"{row.get('story', '')} {row.get('story_description', '')}"
            story_kw = extract_keywords(story_text)
            parent_sim = jaccard_similarity(parent_kw, story_kw)

            if parent_sim >= 0.25:
                continue

            best_other = ""
            best_sim = 0.0
            for other_epic, other_kw in epic_keyword_map.items():
                if other_epic == epic_name:
                    continue
                sim = jaccard_similarity(other_kw, story_kw)
                if sim > best_sim:
                    best_sim = sim
                    best_other = other_epic

            if best_sim > 0.50:
                misplace_count += 1
                counter[0] += 1
                findings.append(Finding(
                    f"F{counter[0]:03d}", "misplaced_story", epic_name,
                    row.get("story", ""), "high",
                    f"Story '{row.get('story', '')}' in '{epic_name}' "
                    f"({parent_sim:.0%} overlap) may belong in "
                    f"'{best_other}' ({best_sim:.0%} overlap).",
                ))
    score -= min(misplace_count * 4, 40)

    # Duplicate detection
    all_stories: List[Tuple[str, str, Set[str]]] = []
    for epic_name, rows in epics.items():
        for row in rows:
            title = row.get("story", "").strip()
            kw = extract_keywords(title)
            all_stories.append((epic_name, title, kw))

    dup_count = 0
    seen_pairs: Set[Tuple[str, str]] = set()
    for i, (epic_a, title_a, kw_a) in enumerate(all_stories):
        for j, (epic_b, title_b, kw_b) in enumerate(all_stories):
            if j <= i or epic_a == epic_b:
                continue
            pair_key = (min(title_a, title_b), max(title_a, title_b))
            if pair_key in seen_pairs:
                continue
            if jaccard_similarity(kw_a, kw_b) > 0.80:
                seen_pairs.add(pair_key)
                dup_count += 1
                counter[0] += 1
                findings.append(Finding(
                    f"F{counter[0]:03d}", "suspected_duplicate",
                    f"{epic_a} / {epic_b}", f"{title_a} ~ {title_b}",
                    "medium",
                    f"Stories '{title_a}' (in '{epic_a}') and "
                    f"'{title_b}' (in '{epic_b}') appear duplicated.",
                ))
    score -= min(dup_count * 2, 20)

    return max(score, 0.0), findings


# ---------------------------------------------------------------------------
# Dimension 3: Epic Sizing Balance
# ---------------------------------------------------------------------------

def score_epic_sizing(epic_name: str, rows: List[Dict[str, str]],
                      counter: List[int]) -> Tuple[float, List[Finding]]:
    """Score one epic on sizing. Returns (score 0-100, findings)."""
    score = 100.0
    findings: List[Finding] = []
    story_count = len(rows)

    total_points = 0.0
    has_points = False
    for r in rows:
        raw = r.get("story_points", "").strip()
        if raw:
            has_points = True
            try:
                total_points += float(raw)
            except ValueError:
                pass

    oversized = story_count > 18 or (has_points and total_points > 50)
    if oversized:
        score -= 30
        counter[0] += 1
        detail = f"{story_count} stories"
        if has_points:
            detail += f", {total_points:.0f} points"
        findings.append(Finding(
            f"F{counter[0]:03d}", "oversized_epic", epic_name, "", "high",
            f"Epic '{epic_name}' has {detail}. Split into sub-epics "
            f"scoped to one quarter (target: 3-18 stories, 5-50 points).",
        ))

    undersized = story_count < 3 or (has_points and total_points < 5 and story_count < 5)
    if undersized:
        score -= 20
        counter[0] += 1
        detail = f"{story_count} stories"
        if has_points:
            detail += f", {total_points:.0f} points"
        findings.append(Finding(
            f"F{counter[0]:03d}", "undersized_epic", epic_name, "", "medium",
            f"Epic '{epic_name}' has only {detail}. Consider merging into "
            f"a related epic or reclassifying as a feature.",
        ))

    return max(score, 0.0), findings


# ---------------------------------------------------------------------------
# Dimension 4: Story Theme Uniformity
# ---------------------------------------------------------------------------

def score_theme_uniformity(epic_name: str, rows: List[Dict[str, str]],
                           epic_keywords: Set[str],
                           counter: List[int]) -> Tuple[float, List[Finding]]:
    """Score one epic on theme coherence. Returns (score 0-100, findings)."""
    score = 100.0
    findings: List[Finding] = []
    drift_count = 0
    personas: Set[str] = set()
    domains: Set[str] = set()

    for row in rows:
        story_text = f"{row.get('story', '')} {row.get('story_description', '')}"
        story_kw = extract_keywords(story_text)
        sim = jaccard_similarity(epic_keywords, story_kw)

        if sim < 0.25:
            drift_count += 1
            counter[0] += 1
            findings.append(Finding(
                f"F{counter[0]:03d}", "theme_drift", epic_name,
                row.get("story", ""), "high",
                f"Story '{row.get('story', '')}' has {sim:.0%} thematic "
                f"overlap with epic '{epic_name}'. Review placement.",
            ))

        persona = row.get("persona", "").strip()
        if persona:
            personas.add(persona.lower())
        domain = row.get("domain", "").strip()
        if domain:
            domains.add(domain.lower())

    score -= min(drift_count * 4, 40)

    if len(personas) > 2:
        score -= 10
        counter[0] += 1
        findings.append(Finding(
            f"F{counter[0]:03d}", "mixed_persona", epic_name, "", "medium",
            f"Epic '{epic_name}' targets {len(personas)} personas "
            f"({', '.join(sorted(personas))}). Narrow to 1-2 primary personas.",
        ))

    if len(domains) > 2:
        score -= 10
        counter[0] += 1
        findings.append(Finding(
            f"F{counter[0]:03d}", "mixed_domain", epic_name, "", "medium",
            f"Epic '{epic_name}' spans {len(domains)} domains "
            f"({', '.join(sorted(domains))}). Consider splitting by domain.",
        ))

    return max(score, 0.0), findings


# ---------------------------------------------------------------------------
# Aggregation helpers
# ---------------------------------------------------------------------------

def health_band(score: float) -> str:
    if score >= 80:
        return "healthy"
    if score >= 60:
        return "needs_attention"
    if score >= 40:
        return "significant_issues"
    return "critical"


def build_actions(findings: List[Finding]) -> List[dict]:
    sorted_findings = sorted(
        findings,
        key=lambda f: (SEVERITY_ORDER.get(f.severity, 9), f.finding_id),
    )
    actions = []
    for priority, f in enumerate(sorted_findings, start=1):
        actions.append({
            "priority": priority,
            "action": f.recommendation,
            "epic": f.epic,
            "type": f.finding_type,
            "effort": EFFORT_MAP.get(f.finding_type, "medium"),
        })
    return actions


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> int:
    args = parse_args()
    path = Path(args.input)

    try:
        rows = read_rows(path)
    except Exception as exc:  # noqa: BLE001
        print(f"error: {exc}", file=sys.stderr)
        return 1

    epics = group_by_epic(rows)
    counter = [0]
    all_findings: List[Finding] = []

    # Build epic keyword map (excluding orphans)
    epic_keyword_map: Dict[str, Set[str]] = {}
    for epic_name, epic_rows in epics.items():
        if not epic_name:
            continue
        goal = epic_rows[0].get("epic_goal", "") if epic_rows else ""
        epic_keyword_map[epic_name] = extract_keywords(f"{epic_name} {goal}")

    # --- Dimension 1: Epic Structure Quality ---
    structure_scores: Dict[str, float] = {}
    for epic_name, epic_rows in epics.items():
        if not epic_name:
            continue
        score, findings = score_epic_structure(epic_name, epic_rows, counter)
        structure_scores[epic_name] = score
        all_findings.extend(findings)
    avg_structure = (
        sum(structure_scores.values()) / len(structure_scores)
        if structure_scores else 0.0
    )

    # --- Dimension 2: Story Categorization ---
    cat_score, cat_findings = score_categorization(epics, epic_keyword_map, counter)
    all_findings.extend(cat_findings)

    # --- Dimension 3: Epic Sizing Balance ---
    sizing_scores: Dict[str, float] = {}
    for epic_name, epic_rows in epics.items():
        if not epic_name:
            continue
        score, findings = score_epic_sizing(epic_name, epic_rows, counter)
        sizing_scores[epic_name] = score
        all_findings.extend(findings)

    avg_sizing = (
        sum(sizing_scores.values()) / len(sizing_scores)
        if sizing_scores else 0.0
    )

    # Imbalance penalty
    if len(sizing_scores) >= 2:
        counts = sorted(len(epics[e]) for e in sizing_scores)
        median_count = counts[len(counts) // 2]
        max_count = max(len(epics[e]) for e in sizing_scores)
        if median_count > 0 and max_count > 4 * median_count:
            avg_sizing = max(avg_sizing - 15, 0.0)
            counter[0] += 1
            all_findings.append(Finding(
                f"F{counter[0]:03d}", "size_imbalance", "", "", "high",
                f"Largest epic has {max_count} stories vs median of "
                f"{median_count}. Rebalance epic scope.",
            ))

    # --- Dimension 4: Theme Uniformity ---
    theme_scores: Dict[str, float] = {}
    for epic_name, epic_rows in epics.items():
        if not epic_name:
            continue
        ekw = epic_keyword_map.get(epic_name, set())
        score, findings = score_theme_uniformity(epic_name, epic_rows, ekw, counter)
        theme_scores[epic_name] = score
        all_findings.extend(findings)
    avg_theme = (
        sum(theme_scores.values()) / len(theme_scores)
        if theme_scores else 0.0
    )

    # --- Overall ---
    dimension_scores = {
        "epic_structure_quality": round(avg_structure, 2),
        "story_categorization": round(cat_score, 2),
        "epic_sizing_balance": round(avg_sizing, 2),
        "story_theme_uniformity": round(avg_theme, 2),
    }
    overall = round(sum(
        dimension_scores[d] * w for d, w in DIMENSION_WEIGHTS.items()
    ), 2)
    band = health_band(overall)
    actions = build_actions(all_findings)

    # Per-epic scorecards
    epic_scorecards = []
    for epic_name in sorted(epic_keyword_map.keys()):
        s_struct = structure_scores.get(epic_name, 0)
        s_size = sizing_scores.get(epic_name, 0)
        s_theme = theme_scores.get(epic_name, 0)
        epic_avg = round((s_struct + s_size + s_theme) / 3.0, 2)
        epic_rows = epics[epic_name]
        total_pts = 0.0
        for r in epic_rows:
            raw = r.get("story_points", "").strip()
            if raw:
                try:
                    total_pts += float(raw)
                except ValueError:
                    pass
        epic_scorecards.append({
            "epic": epic_name,
            "structure_score": round(s_struct, 2),
            "sizing_score": round(s_size, 2),
            "theme_score": round(s_theme, 2),
            "epic_score": epic_avg,
            "story_count": len(epic_rows),
            "total_points": round(total_pts, 1),
        })

    result = {
        "overall_health_score": overall,
        "health_band": band,
        "dimension_scores": {
            dim: {
                "score": dimension_scores[dim],
                "weight": DIMENSION_WEIGHTS[dim],
                "weighted": round(dimension_scores[dim] * DIMENSION_WEIGHTS[dim], 2),
            }
            for dim in DIMENSION_WEIGHTS
        },
        "epic_scorecards": epic_scorecards,
        "findings": [f.to_dict() for f in all_findings],
        "actions": actions,
    }

    # Output
    if args.output:
        Path(args.output).write_text(
            json.dumps(result, indent=2) + "\n", encoding="utf-8"
        )
        print(f"Results written to {args.output}")
    elif args.json:
        print(json.dumps(result, indent=2))
    else:
        print(f"Backlog Health: {overall}/100 ({band})")
        print(f"  Epic Structure Quality: {dimension_scores['epic_structure_quality']}/100")
        print(f"  Story Categorization:   {dimension_scores['story_categorization']}/100")
        print(f"  Epic Sizing Balance:    {dimension_scores['epic_sizing_balance']}/100")
        print(f"  Story Theme Uniformity: {dimension_scores['story_theme_uniformity']}/100")
        print(f"\nFindings: {len(all_findings)}")
        for f in all_findings:
            print(f"  [{f.severity}] {f.finding_id}: {f.recommendation}")

    return 1 if overall < 60 else 0


if __name__ == "__main__":
    raise SystemExit(main())
