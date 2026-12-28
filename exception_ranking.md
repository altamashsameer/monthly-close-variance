# Exception ranking

`variance_exceptions` turns the monthly review into a short list for the person running close: which unfavorable lines come first, and how much of the month's overspend they explain. All amounts and rows are fictional; the model and this note were developed with AI assistance.

```sql
select month_start, rank_in_month, department, expense_category,
       variance_eur, share_of_month_unfavorable_pct, exception_type
from main.variance_exceptions
order by month_start, rank_in_month;
```

Rules the model applies:

- A line is ranked only when both a budget and an actual exist. A missing pair has no variance, so it is a coverage problem rather than an overspend problem and stays in `monthly_close_review`.
- Unfavorable means `actual > budget`, so under-budget lines are excluded. The ranking is a triage list, not a measure of risk or of how large a line is.
- Spend against an explicit zero budget is kept and tagged `zero_budget_spend` instead of being dropped. It is a real overspend and usually needs a different conversation than a normal overrun.
- `share_of_month_unfavorable_pct` divides the line's variance by the sum of that month's unfavorable variances, so the shares in a month add to about 100%. Ties in amount break alphabetically by department and category, which keeps the output stable.

For December that is two lines: hosting 300.00 over budget (85.71% of the month's unfavorable variance) and 50.00 of spend with no budget line (14.29%). November has one line. Ranking by amount puts the biggest number first; it does not say which line is most worth investigating, since a small line can still point to a process problem.
