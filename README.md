# The year renewables passed coal

A short analysis of world electricity generation, 1985 to 2025, written up as an eight-post thread.

- `thread.md`: the thread, with a chart for four of the posts
- `charts/`: the four charts as PNG files
- `findings.csv`: the main figures behind the thread
- `analysis.py`: rebuilds all of the above from the data

## Run it

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python analysis.py
```

## Data

[owid/energy-data](https://github.com/owid/energy-data) by Our World in Data (CC BY 4.0). It draws on
Ember and the Energy Institute, whose own licence terms may apply to the underlying data.
Authors: Pablo Rosado, Hannah Ritchie, Edouard Mathieu and Max Roser.

## Limits

- The repository was archived in April 2026. Newer data is on the
  [Our World in Data site](https://ourworldindata.org/datasets/energy/owid-energy), with different column names.
- 2025 figures are recent and may be revised. The renewables lead over coal is only about 2%.
- Sources differ on the headline. [Ember](https://ember-energy.org/latest-insights/global-electricity-review-2026/)
  has renewables ahead of coal in 2025, while the
  [International Energy Agency](https://www.iea.org/reports/global-energy-review-2026/electricity-supply)
  says they virtually matched it.
- "First time" means first in this dataset, whose world totals by source start in 1985.
- "Renewables" includes hydro and bioenergy.
- Only 90 countries report 2025 solar data, so the solar ranking covers those. The rest of the world is
  the world total minus the six countries shown.
- Africa has no 2025 total here, so regional comparisons use 2024. Figures are generation per person,
  not household use or access.
