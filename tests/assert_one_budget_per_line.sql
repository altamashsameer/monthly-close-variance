-- A close line can post several actuals, but only one budget belongs on it.
-- Without this check a duplicated budget row would silently double the budget
-- and make every variance on that line look favorable.
with budgets as (
    select month_start, department, expense_category, count(*) as budget_rows
    from {{ ref('close_inputs') }}
    where scenario = 'budget'
    group by month_start, department, expense_category
)
select *
from budgets
where budget_rows > 1
