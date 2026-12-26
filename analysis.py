"""Global electricity analysis: builds the charts, findings.csv and thread.md.

Run: python analysis.py
Data: Our World in Data energy dataset (legacy release, April 2026).
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parent
CHARTS = ROOT / "charts"
CHARTS.mkdir(exist_ok=True)
YEAR, PREV = 2025, 2024

BLUE, ORANGE, GRAY = "#257de0", "#f47230", "#c2c2c2"
INK, INK2, GRID = "#191919", "#666666", "#e7e7e7"
SOURCE = "Data: Our World in Data (Ember; Energy Institute), April 2026 release"
plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Helvetica Neue", "Arial", "DejaVu Sans"],
    "text.color": INK, "axes.edgecolor": GRAY, "axes.labelcolor": INK2,
    "xtick.color": INK2, "ytick.color": INK2, "font.size": 13,
})


# ---------- Load and check ----------
df = pd.read_csv(ROOT / "data" / "owid-energy-data.csv")
assert not df.duplicated(["country", "year"]).any(), "duplicate country-years"

world = df[df.country == "World"].set_index("year").loc[1985:YEAR]
SOURCES = {
    "Solar": "solar_electricity", "Wind": "wind_electricity",
    "Gas": "gas_electricity", "Nuclear": "nuclear_electricity",
    "Hydro": "hydro_electricity", "Coal": "coal_electricity",
    "Oil": "oil_electricity", "Bioenergy": "biofuel_electricity",
    "Other renewables": "other_renewable_exc_biofuel_electricity",
}
gap = (world.loc[2000:, list(SOURCES.values())].sum(axis=1)
       - world.loc[2000:, "electricity_generation"]).abs().max()
assert gap < 1, "sources should add up to total generation"

# Rows with an ISO code are countries; the rest are regions and aggregates.
countries = df[df.iso_code.notna()]


# ---------- Analysis ----------
coal, renew = world.coal_electricity, world.renewables_electricity
solar, wind = world.solar_electricity, world.wind_electricity
change = pd.Series({k: world.at[YEAR, c] - world.at[PREV, c] for k, c in SOURCES.items()})
demand = world.at[YEAR, "electricity_generation"] - world.at[PREV, "electricity_generation"]
solar_wind = change["Solar"] + change["Wind"]
fossil = change[["Coal", "Gas", "Oil"]].sum()

by_country = countries.pivot(index="country", columns="year", values="solar_electricity")
solar_growth = (by_country[YEAR] - by_country[PREV]).dropna().sort_values(ascending=False)

africa = df[df.country == "Africa"].set_index("year")
africa_gen = (africa.at[2024, "electricity_generation"] / africa.at[2014, "electricity_generation"] - 1) * 100
africa_pop = (africa.at[2024, "population"] / africa.at[2014, "population"] - 1) * 100
pc_2014, pc_2024 = (africa.at[y, "per_capita_electricity"] for y in (2014, 2024))
world_pc = world.at[2024, "per_capita_electricity"]

# The thread makes "first time" claims, so stop if the data stops supporting them.
assert list(world.index[renew > coal]) == [YEAR]
assert list(world.index[solar > wind]) == [YEAR]
assert fossil < 0

F = {
    "renewables_twh_2025": renew[YEAR], "coal_twh_2025": coal[YEAR],
    "renewables_share_pct_2025": renew[YEAR] / world.at[YEAR, "electricity_generation"] * 100,
    "coal_share_pct_2025": coal[YEAR] / world.at[YEAR, "electricity_generation"] * 100,
    "generation_change_twh": demand, "solar_plus_wind_change_twh": solar_wind,
    "solar_wind_pct_of_growth": solar_wind / demand * 100,
    "fossil_change_twh": fossil, "solar_change_twh": change["Solar"],
    "solar_growth_pct": change["Solar"] / solar[PREV] * 100,
    "solar_vs_2015_multiple": solar[YEAR] / solar[2015],
    "solar_twh_2025": solar[YEAR], "wind_twh_2025": wind[YEAR],
    "china_solar_change_twh": solar_growth["China"],
    "china_pct_of_solar_growth": solar_growth["China"] / change["Solar"] * 100,
    "africa_generation_change_pct_2014_24": africa_gen,
    "africa_population_change_pct_2014_24": africa_pop,
    "africa_kwh_per_person_2014": pc_2014, "africa_kwh_per_person_2024": pc_2024,
    "world_kwh_per_person_2024": world_pc,
    "world_to_africa_ratio_2024": world_pc / pc_2024,
}
pd.Series(F, name="value").round(2).rename_axis("metric").to_csv(ROOT / "findings.csv")


# ---------- Charts ----------
def frame(title, subtitle):
    fig, ax = plt.subplots(figsize=(10, 6.25), dpi=160)
    fig.subplots_adjust(left=0.08, right=0.92, top=0.80, bottom=0.13)
    fig.text(0.04, 0.93, title, fontsize=20, fontweight="bold")
    fig.text(0.04, 0.875, subtitle, fontsize=13, color=INK2)
    fig.text(0.04, 0.025, SOURCE, fontsize=10, color=INK2)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.tick_params(length=0)
    ax.set_axisbelow(True)
    return fig, ax


def save(fig, name):
    fig.savefig(CHARTS / name, facecolor="white")
    plt.close(fig)


def hbars(ax, s, colors, fmt):
    """Horizontal bars, largest on top, value at the tip."""
    s = s[::-1]
    ax.barh(s.index, s.values, height=0.5, color=colors[::-1])
    pad = s.abs().max() * 0.012
    for i, v in enumerate(s.values):
        ax.text(max(v, 0) + pad, i, fmt(v), va="center", fontsize=13)
    ax.set_xticks([])
    ax.spines["bottom"].set_visible(False)
    ax.tick_params(axis="y", labelsize=13, labelcolor=INK)


fig, ax = frame("Renewables passed coal in 2025",
                "World electricity generation, terawatt-hours (TWh)")
fig.subplots_adjust(right=0.80)
for s, color, name, va in ((renew, BLUE, "Renewables", "bottom"), (coal, ORANGE, "Coal", "top")):
    ax.plot(s.index, s, color=color, lw=2, solid_capstyle="round")
    ax.plot(YEAR, s[YEAR], "o", ms=8, color=color, mec="white", mew=1.5, clip_on=False)
    ax.annotate(f"{name} {s[YEAR]:,.0f}", (YEAR, s[YEAR]), xytext=(10, 0),
                textcoords="offset points", va=va, annotation_clip=False)
ax.set_ylim(0, 12000)
ax.set_xlim(1985, YEAR)
ax.set_yticks(range(0, 12001, 3000), ["0", "3K", "6K", "9K", "12K"])
ax.set_xticks([1985, 1995, 2005, 2015, 2025])
ax.tick_params(axis="x", pad=12)
ax.grid(axis="y", color=GRID, lw=0.8)
ax.legend(handles=[plt.Line2D([], [], color=BLUE, lw=2, label="Renewables (incl. hydro)"),
                   plt.Line2D([], [], color=ORANGE, lw=2, label="Coal")],
          loc="upper left", frameon=False)
save(fig, "1_renewables_vs_coal.png")

fig, ax = frame("Solar did most of the work",
                f"Change in world electricity generation, {PREV} to {YEAR}, TWh")
fig.subplots_adjust(left=0.20)
c = change.sort_values(ascending=False)
hbars(ax, c, [BLUE if k in ("Solar", "Wind") else GRAY for k in c.index], lambda v: f"{v:+,.0f}")
ax.axvline(0, color=GRAY, lw=1)
save(fig, "2_change_by_source.png")

fig, ax = frame("China added more solar power than everyone else combined",
                f"Increase in solar generation, {PREV} to {YEAR}, TWh")
fig.subplots_adjust(left=0.20)
top = solar_growth.head(6)
top["Rest of world"] = change["Solar"] - top.sum()
hbars(ax, top, [BLUE] + [GRAY] * 6, lambda v: f"{v:,.0f}")
save(fig, "3_solar_growth_by_country.png")

fig, ax = frame("Africa's electricity per person has not grown in a decade",
                "Electricity generated per person, 2024, kilowatt-hours (kWh)")
fig.subplots_adjust(left=0.20)
regions = ["North America", "Oceania", "Europe", "World", "Asia", "South America", "Africa"]
pc = (df[(df.year == 2024) & df.country.isin(regions)]
      .set_index("country").per_capita_electricity.sort_values(ascending=False))
hbars(ax, pc, [BLUE if k == "Africa" else GRAY for k in pc.index], lambda v: f"{v:,.0f}")
ax.text(pc["Africa"] + 650, 0, f"(was {pc_2014:,.0f} in 2014)", va="center", color=INK2)
save(fig, "4_electricity_per_person.png")


# ---------- Thread ----------
posts = [
    (f"In 2025, renewables generated more of the world's electricity than coal, "
     f"according to Ember's data. In this dataset, which goes back to 1985, that had never happened before.\n\n"
     f"I analysed 40 years of global electricity data. Here's what stands out 🧵", None),
    (f"Renewables: {renew[YEAR]:,.0f} TWh ({F['renewables_share_pct_2025']:.1f}% of supply)\n"
     f"Coal: {coal[YEAR]:,.0f} TWh ({F['coal_share_pct_2025']:.1f}%)\n\n"
     f"It's close: the International Energy Agency puts the two virtually level. "
     f"Renewables here includes hydro, still the largest single renewable source.",
     "1_renewables_vs_coal.png"),
    (f"What changed? World generation grew by {demand:,.0f} TWh in 2025. "
     f"Solar and wind together grew by {solar_wind:,.0f} TWh, matching almost all of it.\n\n"
     f"Fossil generation slipped by {-fossil:,.0f} TWh.", "2_change_by_source.png"),
    (f"Solar is the standout. It grew {F['solar_growth_pct']:.0f}% in one year and is now "
     f"{F['solar_vs_2015_multiple']:.0f}x its 2015 level.\n\n"
     f"It also passed wind for the first time: {solar[YEAR]:,.0f} vs {wind[YEAR]:,.0f} TWh.", None),
    (f"But the growth is concentrated. China alone delivered "
     f"{F['china_pct_of_solar_growth']:.0f}% of the increase in solar generation, "
     f"about {solar_growth['China'] / solar_growth['United States']:.0f}x as much as the US in second place.",
     "3_solar_growth_by_country.png"),
    (f"And not everyone is sharing in it. From 2014 to 2024, Africa's generation rose "
     f"{africa_gen:.0f}%, but its population rose {africa_pop:.0f}%.\n\n"
     f"Electricity per person went from {pc_2014:,.0f} to {pc_2024:,.0f} kWh. "
     f"The world average is about {F['world_to_africa_ratio_2024']:.0f}x Africa's.",
     "4_electricity_per_person.png"),
    ("My takeaway: clean power is now growing about as fast as demand. The next questions are "
     "whether it can outpace demand every year, and whether it reaches the places with the least power.", None),
    ("Data: Our World in Data (Ember, Energy Institute), April 2026 release. 2025 figures may be "
     "revised.\n\nCode and charts: https://github.com/PRESTPELUM/energy-analytics\n\nWhich country should I look at next?", None),
]
out = ["# Thread: the year renewables passed coal\n"]
for i, (text, chart) in enumerate(posts, 1):
    assert len(text) + 6 <= 280, f"post {i} is too long: {len(text)}"
    out.append(f"## {i}/{len(posts)}\n\n{text}\n")
    if chart:
        out.append(f"![Chart for post {i}](charts/{chart})\n")
(ROOT / "thread.md").write_text("\n".join(out), encoding="utf-8")
print(pd.Series(F).round(2).to_string())
