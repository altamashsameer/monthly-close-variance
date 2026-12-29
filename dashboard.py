"""Render a local close dashboard from the dbt DuckDB database.

Usage: python dashboard.py [finance_close.duckdb] [dashboard.html]
Requires the duckdb Python package, which dbt-duckdb already installs.
"""
import argparse
from html import escape
from pathlib import Path

MONTHS = ('January', 'February', 'March', 'April', 'May', 'June', 'July',
          'August', 'September', 'October', 'November', 'December')


def money(value):
    return 'n/a' if value is None else f'{value:,.2f}'


def signed(value):
    if value is None:
        return 'n/a'
    return f'{value:+,.2f}'


def month_label(day):
    return f'{MONTHS[day.month - 1]} {day.year}'


def coverage(month):
    comparable, total = month['comparable_lines'], month['close_lines']
    if comparable == total:
        return f'All {total} lines comparable'
    return f'{comparable} of {total} lines comparable'


def gaps(month):
    parts = []
    if month['actual_without_budget_eur'] is not None:
        parts.append(f"{money(month['actual_without_budget_eur'])} actual with no budget line")
    if month['budget_without_actual_eur'] is not None:
        parts.append(f"{money(month['budget_without_actual_eur'])} budget with no actual")
    if month['zero_budget_spend_eur'] is not None:
        parts.append(f"{money(month['zero_budget_spend_eur'])} spent against a zero budget")
    return parts or ['No missing pairs or zero-budget spend']


def render(months, exceptions):
    months = sorted(months, key=lambda row: row['month_start'])
    by_month = {}
    for row in exceptions:
        by_month.setdefault(row['month_start'], []).append(row)
    cards = []
    for month in months:
        direction = 'over' if (month['comparable_variance_eur'] or 0) > 0 else 'under'
        pct = 'n/a' if month['comparable_variance_pct'] is None else f"{month['comparable_variance_pct']:+.2f}%"
        items = ''.join(
            f'<tr><td>{row["rank_in_month"]}</td>'
            f'<td>{escape(row["department"])} · {escape(row["expense_category"])}</td>'
            f'<td class="num">{signed(row["variance_eur"])}</td>'
            f'<td class="num">{row["share_of_month_unfavorable_pct"]:.2f}%</td>'
            f'<td>{"unbudgeted" if row["exception_type"] == "zero_budget_spend" else "over budget"}</td></tr>'
            for row in sorted(by_month.get(month['month_start'], []), key=lambda r: r['rank_in_month'])
        ) or '<tr><td colspan="5">No unfavorable lines.</td></tr>'
        cards.append(f'''<section class="card">
<h2>{month_label(month['month_start'])}</h2>
<p class="big {direction}">{signed(month['comparable_variance_eur'])} EUR <span>{pct}</span></p>
<p class="meta">{coverage(month)} · comparable budget {money(month['comparable_budget_eur'])}</p>
<ul class="gaps">{''.join(f'<li>{escape(item)}</li>' for item in gaps(month))}</ul>
<table><thead><tr><th>#</th><th>Line</th><th class="num">Variance</th><th class="num">Share</th><th>Type</th></tr></thead>
<tbody>{items}</tbody></table>
</section>''')
    return f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Monthly close review | Fictional demo</title>
<style>
*{{box-sizing:border-box}}body{{margin:0;background:#f1f4f2;color:#1c2b26;font:16px/1.5 system-ui,sans-serif}}
main{{max-width:1000px;margin:auto;padding:clamp(14px,4vw,44px)}}
header{{background:#153b31;color:#fff;border-radius:16px;padding:clamp(18px,4vw,36px)}}
h1{{margin:.2em 0;font-size:clamp(1.7rem,5vw,2.6rem);line-height:1.1}}header p{{margin:.3em 0;color:#dcefe4}}
.tag{{display:inline-block;background:#d5ebd9;color:#12402f;padding:3px 8px;border-radius:5px;font-size:.75rem;font-weight:700;letter-spacing:.06em}}
.grid{{display:grid;gap:16px;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));margin-top:16px}}
.card{{background:#fff;border:1px solid #d7e2dc;border-radius:14px;padding:clamp(12px,3vw,22px)}}
h2{{margin:.1em 0;font-size:1.15rem}}.big{{font-size:1.6rem;font-weight:700;margin:.35em 0 .1em}}
.big span{{font-size:1rem;font-weight:600}}.over{{color:#a33a12}}.under{{color:#12604a}}
.meta{{margin:0;color:#456052;font-size:.9rem}}.gaps{{margin:.6em 0 .9em;padding-left:1.1em;font-size:.88rem;color:#4a5f55}}
table{{width:100%;border-collapse:collapse;font-size:.85rem}}th,td{{text-align:left;padding:7px 4px;border-bottom:1px solid #e2ebe6}}
.num{{text-align:right;white-space:nowrap}}footer{{margin-top:18px;font-size:.85rem;color:#4a5f55}}
</style>
<main><header><span class="tag">FICTIONAL DATA</span><h1>Monthly close review</h1>
<p>Comparable spend against budget, with missing pairs and unbudgeted spend called out rather than folded into a total.</p></header>
<div class="grid">{''.join(cards)}</div>
<footer>Built from the project's own dbt models and seed data. Amounts are EUR, expenses only, and every row is fictional. AI-assisted.</footer>
</main></html>'''


def load(db_path):
    import duckdb

    with duckdb.connect(str(db_path), read_only=True) as db:
        months = db.execute(
            'select month_start, close_lines, comparable_lines, comparable_budget_eur,'
            ' comparable_variance_eur, comparable_variance_pct, actual_without_budget_eur,'
            ' budget_without_actual_eur, zero_budget_spend_eur from monthly_close_review'
        ).fetchall()
        exceptions = db.execute(
            'select month_start, rank_in_month, department, expense_category,'
            ' variance_eur, share_of_month_unfavorable_pct, exception_type from variance_exceptions'
        ).fetchall()
    columns = ('month_start', 'close_lines', 'comparable_lines', 'comparable_budget_eur',
               'comparable_variance_eur', 'comparable_variance_pct', 'actual_without_budget_eur',
               'budget_without_actual_eur', 'zero_budget_spend_eur')
    exception_columns = ('month_start', 'rank_in_month', 'department', 'expense_category',
                         'variance_eur', 'share_of_month_unfavorable_pct', 'exception_type')
    return ([dict(zip(columns, row)) for row in months],
            [dict(zip(exception_columns, row)) for row in exceptions])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('database', nargs='?', default='finance_close.duckdb', type=Path)
    parser.add_argument('output', nargs='?', default='dashboard.html', type=Path)
    args = parser.parse_args()
    if not args.database.exists():
        parser.error(f'{args.database} not found; run dbt build first')
    months, exceptions = load(args.database)
    if not months:
        parser.error('no rows in monthly_close_review; run dbt build first')
    args.output.write_text(render(months, exceptions), encoding='utf-8')
    print(f'Wrote {len(months)} months to {args.output}')


if __name__ == '__main__':
    main()
