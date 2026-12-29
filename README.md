# Lab

A collection of Python mini projects, puzzles and visualisations.

## Setup

Use Python 3.14 and Poetry from the repository root.

```bash
poetry install
```

## Visualisations

The [Processing sketches](visualisations/) use py5, which requires Java.
Run sketches from their own directories so they can find local assets.

```bash
cd visualisations/BarnsleyFern
poetry run python main.py
```

[Coding Challenges](visualisations/CodingChallenges/) collects solutions to
Daniel Shiffman's challenges ([The Coding Train](https://thecodingtrain.com/challenges)
and [YouTube](https://www.youtube.com/playlist?list=PLRqwX-V7Uu6ZiZxtDDRCi6uhfTH4FilpH)).

## Development

Some projects reuse module names. Run mypy on each file independently.

```bash
find . -type f -name "*.py" -not -path "./.venv/*" -not -path "./_out/*" -exec poetry run mypy {} \;
```
