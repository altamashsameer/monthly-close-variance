with expected as (
    select * from (values
        (date '2026-11-01', 'Operations', 'Hosting', 1000.00, 1115.50, 115.50, 11.55,
         'over_budget', 1, 100.00, 115.50, 1),
        (date '2026-12-01', 'Operations', 'Hosting', 1000.00, 1300.00, 300.00, 30.00,
         'over_budget', 1, 85.71, 350.00, 2),
        (date '2026-12-01', 'Sales', 'Events', 0.00, 50.00, 50.00, null,
         'zero_budget_spend', 2, 14.29, 350.00, 2)
    ) as r(month_start, department, expense_category, budget_eur, actual_eur,
           variance_eur, variance_pct, exception_type, rank_in_month,
           share_of_month_unfavorable_pct, month_unfavorable_eur,
           month_unfavorable_lines)
), observed as (
    select * from {{ ref('variance_exceptions') }}
), missing_rows as (
    select * from expected except all select * from observed
), unexpected_rows as (
    select * from observed except all select * from expected
)
select * from missing_rows
union all
select * from unexpected_rows
