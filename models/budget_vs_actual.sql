with totals as (
    select
        month_start,
        department,
        expense_category,
        sum(amount_eur) filter (where scenario = 'budget') as budget_eur,
        sum(amount_eur) filter (where scenario = 'actual') as actual_eur
    from {{ ref('close_inputs') }}
    group by month_start, department, expense_category
)
select
    month_start,
    department,
    expense_category,
    budget_eur,
    actual_eur,
    actual_eur - budget_eur as variance_eur,
    round(100.0 * (actual_eur - budget_eur) / nullif(budget_eur, 0), 2) as variance_pct,
    case
        when budget_eur is null then 'missing_budget'
        when actual_eur is null then 'missing_actual'
        when budget_eur = 0 and actual_eur <> 0 then 'zero_budget_with_spend'
        when actual_eur > budget_eur then 'over_budget'
        when actual_eur < budget_eur then 'under_budget'
        else 'on_budget'
    end as review_status
from totals
