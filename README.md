# lysimeter

Water-balance and evapotranspiration (ET) calculations for lysimeter
measurements.

A lysimeter measures the soil water balance. This package turns raw
measurements (column mass, precipitation, irrigation, drainage) into
water-balance terms using the soil-water balance equation:

```
ET = P + I - D - dS
```

where `P` = precipitation, `I` = irrigation, `D` = drainage,
`dS` = change in stored water, all as water-equivalent depths in mm.

## Quick start (local machine)

You run this on **your own computer** — this is where Claude Code can read,
edit, and run your files directly once installed locally.

### 1. Get the code

```bash
git clone https://github.com/lhs8255/lysimeter.git
cd lysimeter
git checkout claude/test-coverage-analysis-3d9xih
```

### 2. Set up and run the tests (one command)

```bash
./scripts/setup-local.sh
```

This creates a `.venv`, installs the package, and runs the test suite with a
coverage report. Equivalent manual steps:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
pytest
```

### 3. (Optional) Run Claude Code locally

To have Claude work directly on the files on your machine:

```bash
npm install -g @anthropic-ai/claude-code
cd lysimeter
claude
```

## Usage

```python
from lysimeter import WaterBalance, mass_change_to_depth

# A weighing lysimeter lost 4 kg of water over a 2 m^2 surface.
delta_storage = mass_change_to_depth(-4.0, area_m2=2.0)  # -> -2.0 mm

wb = WaterBalance(
    precipitation=10.0,
    irrigation=5.0,
    drainage=2.0,
    delta_storage=delta_storage,
)
print(wb.evapotranspiration)  # 15.0 mm
```

## Tests & coverage

```bash
pytest                       # runs tests + coverage (configured in pyproject.toml)
pytest --cov-report=html     # writes an HTML report to htmlcov/
```

Coverage is enforced at `fail_under = 90` and runs in CI on every push and
pull request (see `.github/workflows/ci.yml`).
