-- One row per close month. Compare like-for-like lines and surface gaps.
with summary as (
    select
        month_start,
        count(*) as close_lines,
        count(variance_eur) as comparable_lines,
        count_if(budget_eur is null) as missing_budget_lines,
        count_if(actual_eur is null) as missing_actual_lines,
        sum(budget_eur) filter (where variance_eur is not null) as comparable_budget_eur,
        sum(actual_eur) filter (where variance_eur is not null) as comparable_actual_eur,
        sum(actual_eur) filter (where budget_eur is null) as actual_without_budget_eur,
        sum(budget_eur) filter (where actual_eur is null) as budget_without_actual_eur,
        sum(actual_eur) filter (where review_status = 'zero_budget_with_spend') as zero_budget_spend_eur
    from {{ ref('budget_vs_actual') }}
    group by month_start
)
select
    *,
    comparable_actual_eur - comparable_budget_eur as comparable_variance_eur,
    round(100.0 * (comparable_actual_eur - comparable_budget_eur)
        / nullif(comparable_budget_eur, 0), 2) as comparable_variance_pct
from summary
