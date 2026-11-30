# WasteWise AI

**Demand forecasting and preparation planning to cut café food waste.**

**[Try the live demo →](https://muhsina-thayyil.vercel.app/wastewise/)**

Every morning a café decides how many croissants, muffins and sandwiches to prepare.
Too many, and they're left over. Too few, and customers walk away. Recorded sales hide that
second cost: a café that sold all 40 croissants never learns that 55 people wanted one.

WasteWise forecasts next-day demand per branch and item, turns the forecast into a
preparation quantity, and works out the ingredients needed against current stock.

> All data in this repository is synthetic. No real café data is used, and no real-world
> waste reduction is claimed until the method is tested with a real café.

## What's in it

| Layer | What it does | Where |
| --- | --- | --- |
| Data model | SQLite schema: branches, menu items, orders, production, recipes, inventory | `database/schema.sql`, `src/wastewise/database.py`, `docs/` |
| Simulation | 5 branches, 50 menu items, 90 days (1 Jul – 28 Sep 2026). Reproducible (fixed seed) | `src/wastewise/seed_data.py` |
| Analytics | SQL analysis and a Power BI dashboard of production against sales | `database/m2_*.sql`, `WastewiseDAshboad.pbix` |
| Forecasting | Baselines, a 7-day moving average and a Random Forest | `src/wastewise/forecast.py`, `forecast_ml.py` |
| Evaluation | Fair comparison on a 21-day holdout, plus preparation-buffer simulation | `src/wastewise/evaluate.py` → `docs/EVALUATION_RESULTS.md` |
| Recommendation | Tomorrow's preparation plan and ingredient needs per branch | `src/wastewise/recommend.py` |
| Web demo | Static dashboard over the exported results: plan, forecast check, buffer simulator, branch history | `src/wastewise/export_demo.py` → `demo/` |

![Entity relationship diagram](docs/WasteWise_AI_ERD.png)

## The key modelling decision: leftover is not waste

The first version treated *produced minus sold* as waste for every item. That was wrong in two ways:

- **Made-to-order drinks** (cappuccino, latte) are only made after someone orders, so they never
  have unsold finished units. What matters for them is ingredient use.
- **Pre-prepared items** (bakery, desserts, sandwiches) can be left over *or* run out.

So the V2 simulation generates **customer demand first**, then:

```
sales     = min(demand, prepared)
leftover  = max(prepared - sales, 0)
shortage  = max(demand - sales, 0)
```

This makes both costs visible: overproduction and missed sales. The original database
(`wastewise.db`) is kept unchanged because the Power BI dashboard uses it; V2 lives in
`wastewise_v2.db` and `data/simulated_demand.csv`.

## Results

Test period 8–28 Sep 2026 (21 days, 1,050 branch-item-days). Every forecast uses only data from
before the day it predicts. The Random Forest is trained only on days before the test period.

| Method | MAE (units) | Bias |
| --- | --- | --- |
| Random Forest (lag, weekday and rolling features) | 5.59 | +0.27 |
| Average of the last 4 matching weekdays | 5.59 | −0.04 |
| 7-day moving average | 6.41 | +0.11 |
| Same weekday last week | 7.20 | +0.09 |

Preparation simulation for pre-prepared items (forecast rounded up, plus a safety buffer):

| Plan | Leftover | Shortage | Demand served |
| --- | --- | --- | --- |
| Current preparation (simulated café) | 2,270 | 688 | 95.6% |
| 4-weekday average, +5% | 1,904 | 972 | 93.8% |
| 4-weekday average, +10% | 2,422 | 701 | 95.5% |
| Random Forest, +5% | 2,029 | 897 | 94.3% |
| Random Forest, +10% | 2,571 | 645 | 95.9% |

**What this shows, honestly:**

1. **A simple weekday average is as accurate as the Random Forest.** Demand here is driven mostly by
   the day of the week, and the simple method has almost no bias. That's why `recommend.py` uses it:
   it's as good and far easier to explain to a café manager.
2. **The buffer is a trade-off, not a free win.** Each extra 5% cuts shortages by roughly a quarter
   and adds about 500 leftover units over three weeks.
3. **No single setting beats the simulated café on both leftovers and shortages yet.** The café in
   the simulation already prepares close to demand. The next step is per-category buffers (bakery and
   sandwiches have the highest errors) rather than one buffer for everything.

Full tables, including error by category: [`docs/EVALUATION_RESULTS.md`](docs/EVALUATION_RESULTS.md).

## Run it

Windows, Python 3.11+:

```
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt

.venv\Scripts\python src\wastewise\evaluate.py      # compare methods, write results
.venv\Scripts\python src\wastewise\recommend.py 1   # tomorrow's plan for branch 1
```

Example output of `recommend.py`:

```
Preparation plan for branch 1, Tuesday 29 September 2026

        item_name category preparation_type  forecast  prepare
        Croissant   Bakery     pre_prepared      52.8       59
 Chicken Sandwich Sandwich     pre_prepared      36.0       40
       Cappuccino   Coffee    made_to_order      62.8       63
...
Ingredient needs against current stock
     ingredient    unit  needed  in_stock status
           Milk  litres   33.60        65     ok
   Coffee Beans      kg    4.25        22     ok
...
```

To rebuild the V2 data from scratch: `.venv\Scripts\python src\wastewise\seed_data.py`
(it only ever writes to `wastewise_v2.db`).

## Roadmap

- Per-category buffers, then re-run the evaluation
- FastAPI endpoint for the daily plan
- Automated morning brief (n8n → API → LLM explanation → email). The LLM explains the numbers;
  it never invents them
- "Ask WasteWise": a read-only assistant that answers questions through approved tools
- Pilot with a real café, using its POS exports

## Tech

Python · pandas · scikit-learn · SQLite · SQL · Power BI
