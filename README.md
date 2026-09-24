# p404

Overlays random nearby coordinates and a city name on every image in `input/`, writing results to `output/`.

## Setup

```sh
uv sync
```

## Usage

```sh
uv run p404 --lat -6.09 --lon -39.45 --city "Sobral" --radius 10 --seed 123
```

Run `uv run p404 --help` for all options (`--input` and `--output` override the default directories).
