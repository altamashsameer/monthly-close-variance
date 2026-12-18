with source_totals as (
    select month_start,
           sum(amount_eur) filter (where scenario = 'budget') as budget_eur,
           sum(amount_eur) filter (where scenario = 'actual') as actual_eur
    from {{ ref('close_inputs') }}
    group by month_start
), model_totals as (
    select month_start, sum(budget_eur) as budget_eur, sum(actual_eur) as actual_eur
    from {{ ref('budget_vs_actual') }}
    group by month_start
)
select coalesce(s.month_start, m.month_start) as month_start
from source_totals s
full outer join model_totals m using (month_start)
where s.month_start is null or m.month_start is null
   or s.budget_eur is distinct from m.budget_eur
   or s.actual_eur is distinct from m.actual_eur
