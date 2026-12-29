from datetime import date
from pathlib import Path
import unittest

from dashboard import gaps, load, render

DB = Path(__file__).with_name('finance_close.duckdb')


def month(**changes):
    row = dict(month_start=date(2026, 12, 1), close_lines=6, comparable_lines=4,
               comparable_budget_eur=1950, comparable_variance_eur=280,
               comparable_variance_pct=14.36, actual_without_budget_eur=95,
               budget_without_actual_eur=300, zero_budget_spend_eur=50)
    row.update(changes)
    return row


def exception(**changes):
    row = dict(month_start=date(2026, 12, 1), rank_in_month=1, department='Operations',
               expense_category='Hosting', variance_eur=300,
               share_of_month_unfavorable_pct=85.71, exception_type='over_budget')
    row.update(changes)
    return row


class RenderTest(unittest.TestCase):
    def test_marks_overspend_and_formats_signed_amounts(self):
        html = render([month()], [])
        self.assertIn('+280.00 EUR', html)
        self.assertIn('+14.36%', html)
        self.assertIn('class="big over"', html)
        under = render([month(comparable_variance_eur=-25.5, comparable_variance_pct=-1.28)], [])
        self.assertIn('-25.50 EUR', under)
        self.assertIn('-1.28%', under)
        self.assertIn('class="big under"', under)

    def test_lists_coverage_gaps_and_says_so_when_there_are_none(self):
        self.assertEqual(gaps(month()), ['95.00 actual with no budget line',
                                         '300.00 budget with no actual',
                                         '50.00 spent against a zero budget'])
        self.assertEqual(gaps(month(actual_without_budget_eur=None, budget_without_actual_eur=None,
                                    zero_budget_spend_eur=None)),
                         ['No missing pairs or zero-budget spend'])

    def test_orders_months_and_ranks_and_escapes_labels(self):
        html = render([month(month_start=date(2026, 12, 1)),
                       month(month_start=date(2026, 11, 1), close_lines=2, comparable_lines=2,
                             comparable_variance_eur=25.5, comparable_variance_pct=1.5,
                             actual_without_budget_eur=None, budget_without_actual_eur=None,
                             zero_budget_spend_eur=None)],
                      [exception(rank_in_month=2, department='Sales', expense_category='Events',
                                 variance_eur=50, share_of_month_unfavorable_pct=14.29,
                                 exception_type='zero_budget_spend'),
                       exception(department='Ops <b>', expense_category='Hosting')])
        self.assertLess(html.index('November 2026'), html.index('December 2026'))
        self.assertLess(html.index('Ops &lt;b&gt;'), html.index('Sales · Events'))
        self.assertIn('unbudgeted', html)
        self.assertIn('All 2 lines comparable', html)

    def test_renders_without_any_exception_rows(self):
        html = render([month()], [])
        self.assertIn('No unfavorable lines.', html)


class DatabaseTest(unittest.TestCase):
    def test_reads_the_built_models_when_the_database_exists(self):
        if not DB.exists():
            self.skipTest('run dbt build to create finance_close.duckdb')
        months, exceptions = load(DB)
        self.assertEqual([row['month_start'] for row in months],
                         [date(2026, 11, 1), date(2026, 12, 1)])
        self.assertEqual(len(exceptions), 3)
        self.assertIn('December 2026', render(months, exceptions))
