from . import summary_by_category_report, detail_by_payee_report, income_vs_expense_report, reconciliation_report
def summary_by_category(category, start_date, end_date):
    summary_by_category_report.run(category, start_date, end_date)

def detail_by_payee(payee, start_date, end_date):
    detail_by_payee_report.run(payee, start_date, end_date)

def income_vs_expense(start_date, end_date):
    income_vs_expense_report.run(start_date, end_date)
