with expected as (
    select * from (values
        (date '2026-11-01', 'Operations', 'Hosting', 1000.00, 1115.50, 115.50, 11.55, 'over_budget'),
        (date '2026-11-01', 'Sales', 'Travel', 700.00, 610.00, -90.00, -12.86, 'under_budget'),
        (date '2026-12-01', 'Operations', 'Hosting', 1000.00, 1300.00, 300.00, 30.00, 'over_budget'),
        (date '2026-12-01', 'Sales', 'Travel', 700.00, 630.00, -70.00, -10.00, 'under_budget'),
        (date '2026-12-01', 'Finance', 'Software', 300.00, null, null, null, 'missing_actual'),
        (date '2026-12-01', 'Finance', 'Training', null, 95.00, null, null, 'missing_budget'),
        (date '2026-12-01', 'Sales', 'Events', 0.00, 50.00, 50.00, null, 'zero_budget_with_spend'),
        (date '2026-12-01', 'Finance', 'Audit', 250.00, 250.00, 0.00, 0.00, 'on_budget')
    ) as r(month_start, department, expense_category, budget_eur,
           actual_eur, variance_eur, variance_pct, review_status)
), model_rows as (
    select * from {{ ref('budget_vs_actual') }}
), missing_rows as (
    select * from expected except all select * from model_rows
), unexpected_rows as (
    select * from model_rows except all select * from expected
)
select * from missing_rows
union all
select * from unexpected_rows
