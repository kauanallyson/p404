# p404

Overlays random nearby coordinates and a city name on every image in `input/`, writing results to `output/`.

## Setup

```sh
uv sync
```

## Usage

```sh
uv run p404 --lat 6.7 --lon -4.20 --city "Sobral-CE" --radius 10
```

Run `uv run p404 --help` for all options (`--input` and `--output` override the default directories).
