# Epic Health Methodology

## Scoring Dimensions

All dimensions use a 0-100 deductive scale per epic, then average to backlog level.

### Epic Structure Quality (Weight: 30%)

Deductions from 100:
- Missing goal statement: -30
- Missing definition of done: -25
- Missing scope boundaries: -25
- Missing outcome metric: -20

### Story Categorization (Weight: 25%)

Deductions from 100 at backlog level:
- Per orphan story (no parent epic): -5, cap -40
- Per misplaced story (parent Jaccard < 0.25, alternate > 0.50): -4, cap -40
- Per duplicate story pair (title Jaccard > 0.80): -2, cap -20

### Epic Sizing Balance (Weight: 20%)

Target range per epic: 3-18 stories, 5-50 story points (one calendar quarter).
- Oversized (>18 stories or >50 points): -30
- Undersized (<3 stories or <5 points): -20
- Extreme imbalance (largest > 4x median story count): -15 on backlog average

### Story Theme Uniformity (Weight: 25%)

- Per drifting story (epic Jaccard < 0.25): -4, cap -40
- Mixed personas (>2 in one epic): -10
- Mixed domains (>2 in one epic): -10

## Theme Detection

`keywords(text) = lowercase tokens after stopword removal, length > 2`

`jaccard(A, B) = |A intersection B| / |A union B|`

Flag stories with similarity < 0.25 to parent epic keywords.

## Overall Score

`Overall = Structure * 0.30 + Categorization * 0.25 + Sizing * 0.20 + Theme * 0.25`

## Health Bands

- 80-100: Healthy
- 60-79: Needs Attention
- 40-59: Significant Issues
- 0-39: Critical

## Finding Severity

- critical: blocks planning (missing goals, orphan stories)
- high: causes delivery risk (oversized epics, misplaced stories, theme drift above 20%)
- medium: degrades quality (undersized epics, duplicates, mixed personas)
