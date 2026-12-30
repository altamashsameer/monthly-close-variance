# Monthly close: budget vs. actual

A dbt + DuckDB portfolio exercise for reviewing monthly spend after close. All amounts, departments and source rows are fictional. AI-assisted development; no client or employer data is used.

## What the model answers

At the month × department × expense category level, how much did we spend, how far are we from budget, and which rows need review? All amounts are EUR. Expenses are positive; a positive variance means overspend. Multiple actual postings roll up to one comparison row. A missing budget or missing actual stays NULL rather than turning into a false zero. An explicit zero budget is kept, but its variance percentage is undefined.

## Run locally

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
dbt seed --profiles-dir .
dbt run --profiles-dir .
dbt test --profiles-dir .
```

One included exception is repeated hosting overspend in Operations: December actual spend was €1,300 against €1,000 budget, a €300 (30%) unfavorable variance. The model identifies the variance; the ledger alone does not show its cause. Review unbudgeted spend and missing actuals separately from the overspend ranking.

```sql
select month_start, department, expense_category, budget_eur,
       actual_eur, variance_eur, variance_pct, review_status
from main.budget_vs_actual
where month_start = date '2026-12-01'
order by variance_eur desc nulls last;
```

The fixture includes partial coverage, split postings, and a zero budget. The tests check the expected comparison rows in both directions and reconcile actual and budget amounts back to the source. This is an expense-only example, not a full close with accruals, foreign exchange or a revenue P&L.

## Data tests

`models/schema.yml` adds generic tests: the seed's key columns are not null, `scenario` only takes `budget` or `actual`, `review_status` and `exception_type` only take the values the models document, and `monthly_close_review` holds one row per month. `tests/assert_one_budget_per_line.sql` covers the failure the generic tests miss: a duplicated budget row. Two budgets on one line would double that budget and make its variance look favorable, while every other test still passed. It fails on a seeded duplicate.

```sh
dbt build --profiles-dir .
```

The build now runs 16 data tests alongside the three models; all pass on the checked-in seed data.

## Close dashboard

`dashboard.py` renders one local HTML page from the built DuckDB database: each month's comparable variance, how many lines are comparable, the coverage gaps, and the ranked exceptions.

```sh
dbt build --profiles-dir .
python dashboard.py
```

Open `dashboard.html`. The script needs the `duckdb` Python package, which `dbt-duckdb` already installs, and it writes nothing except the page you name. Nothing is hosted and no data leaves the machine. The preview below is generated from the fictional seed data.

![Close dashboard showing November and December with coverage gaps and ranked exceptions](close-dashboard.png)

`python -m unittest test_dashboard -v` covers the amount formatting, coverage wording, ordering, label escaping and the read from a built database.

## Exception ranking

`variance_exceptions` ranks the unfavorable lines within each month and shows how much of that month's overspend each one explains. It ranks only lines with both a budget and an actual, keeps spend against a zero budget as a tagged row, and leaves missing pairs to the monthly review. [exception_ranking.md](exception_ranking.md) covers the rules and their limits.

```sql
select month_start, rank_in_month, department, expense_category,
       variance_eur, share_of_month_unfavorable_pct, exception_type
from main.variance_exceptions
order by month_start, rank_in_month;
```

## Monthly reviewer summary

This AI-assisted extension of the fictional finance exercise turns the detailed expense rows into a one-row-per-month review. Run `dbt build --profiles-dir .` and query:

```sql
select month_start, comparable_lines, close_lines, comparable_variance_eur,
       comparable_variance_pct, actual_without_budget_eur,
       budget_without_actual_eur, zero_budget_spend_eur
from main.monthly_close_review
order by month_start;
```

In December, 4 of 6 lines are comparable. Those four total €2,230 actual against €1,950 budget, or €280 over (+14.36%). Review the €95 actual without a budget and the €300 budget without an actual separately. The €50 posted against an explicit zero budget is already in the comparable variance; the dedicated flag is for triage, not a separate amount to add.

A comparable line has both an actual and a budget. The monthly percentage is the comparable variance divided by the comparable budget, not an average of individual line percentages. Amounts for an absent bucket remain NULL. If a month has no comparable budget or its comparable budget totals zero, the comparable percentage is undefined.
