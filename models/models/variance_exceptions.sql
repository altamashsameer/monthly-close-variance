-- Triage ranking of unfavorable lines within each close month.
-- Only comparable lines (both budget and actual present) can be ranked, because
-- a missing pair has no variance. Unbudgeted spend is kept and tagged, not hidden.
with unfavorable as (
    select *
    from {{ ref('budget_vs_actual') }}
    where variance_eur is not null
      and variance_eur > 0
),
month_totals as (
    select
        month_start,
        sum(variance_eur) as month_unfavorable_eur,
        count(*) as month_unfavorable_lines
    from unfavorable
    group by month_start
)
select
    f.month_start,
    f.department,
    f.expense_category,
    f.budget_eur,
    f.actual_eur,
    f.variance_eur,
    f.variance_pct,
    case
        when f.review_status = 'zero_budget_with_spend' then 'zero_budget_spend'
        else 'over_budget'
    end as exception_type,
    row_number() over (
        partition by f.month_start
        order by f.variance_eur desc, f.department, f.expense_category
    ) as rank_in_month,
    round(100.0 * f.variance_eur / nullif(t.month_unfavorable_eur, 0), 2)
        as share_of_month_unfavorable_pct,
    t.month_unfavorable_eur,
    t.month_unfavorable_lines
from unfavorable as f
join month_totals as t on t.month_start = f.month_start
