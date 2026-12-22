with expected as (
    select * from (values
        (date '2026-11-01', 2, 2, 0, 0, 1700.00, 1725.50, null, null, null, 25.50, 1.50),
        (date '2026-12-01', 6, 4, 1, 1, 1950.00, 2230.00, 95.00, 300.00, 50.00, 280.00, 14.36)
    ) as r(month_start, close_lines, comparable_lines, missing_budget_lines, missing_actual_lines,
           comparable_budget_eur, comparable_actual_eur, actual_without_budget_eur,
           budget_without_actual_eur, zero_budget_spend_eur, comparable_variance_eur,
           comparable_variance_pct)
), observed as (
    select * from {{ ref('monthly_close_review') }}
), missing_rows as (
    select * from expected except all select * from observed
), unexpected_rows as (
    select * from observed except all select * from expected
)
select * from missing_rows
union all
select * from unexpected_rows
