# Lab

A collection of Python mini projects, puzzles and visualisations.

## Setup

Use Python 3.14 and Poetry from the repository root.

```bash
poetry install
```

## Visualisations

Dragon and the other [Processing sketches](visualisations/) use py5, which requires Java.
Run standalone sketches directly. Each Coding Challenge and multi-file project has its own
folder with a `main.py` entry point.

```bash
poetry run python visualisations/barnsley_fern.py
poetry run python visualisations/l_systems/main.py
poetry run python visualisations/coding_challenges/c003_snake_game/main.py
```

The [image gallery](visualisations/images/) contains saved py5 sketches.
Coding Challenges, L-systems and Red Black Knights each have a subfolder there.
The Matplotlib surface plot writes to `_out/3dplot.jpg` when you run
`poetry run python visualisations/plot_3d.py`.

[Coding Challenges](visualisations/coding_challenges/) collects solutions to
Daniel Shiffman's challenges ([The Coding Train](https://thecodingtrain.com/challenges)
and [YouTube](https://www.youtube.com/playlist?list=PLRqwX-V7Uu6ZiZxtDDRCi6uhfTH4FilpH)).

## Development

Some projects reuse module names. Run mypy on each file independently.

```bash
find . -type f -name "*.py" -not -path "./.venv/*" -not -path "./_out/*" -exec poetry run mypy {} \;
```
