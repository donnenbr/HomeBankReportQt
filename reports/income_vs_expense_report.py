from PyQt5.QtWidgets import (
    QDialog,
    QTableView
)

import utils
from .report_utils import (
    date_match,
    mk_gui_report
)
from .report_classes import BaseTableModel, Report, Table, TableColumn
from classes import Transaction, SummaryItem

import globals

from .summary_by_category_report import run as run_detail

class IncomeExpenseTableModel(BaseTableModel):
    def __init__(self, data, column_headers):
        super().__init__(data, column_headers)

    def cellData(self, row, column):
        summary_item = self._data[row]
        if column == 0:
            return summary_item.item_name
        elif column == 1:
            return utils.amount_to_str(summary_item.total_amount)

class IncomeVsExpenseReport(QDialog):
    _income_summary = _expense_summary = None
    _columns =  (TableColumn(heading="Category", width=4),
                 TableColumn(heading="Amount", width=1,alignment=globals.TextAlignment.RIGHT))
    report = None

    def __init__(self,  start_date, end_date):
        super().__init__()

        self.load_summary_data(start_date, end_date)

        # create the report object
        title = globals.INCOME_EXPENSE
        tables = []
        if self._income_summary:
            income_total = 0.0
            for si in self._income_summary:
                income_total += si.total_amount
            footer = f"Total : {utils.amount_to_str(income_total)}"
            income_model = IncomeExpenseTableModel(self._income_summary, self._columns)
            income_table = Table(model=income_model,
                          title="Income", footer=footer,
                          name="income_table")
            tables.append(income_table)
        if self._expense_summary:
            expense_total = 0.0
            for si in self._expense_summary:
                expense_total += si.total_amount
            footer = f"Total : {utils.amount_to_str(expense_total)}"
            expense_model = IncomeExpenseTableModel(self._expense_summary, self._columns)
            expense_table = Table(model=expense_model,
                          title="Expense", footer=footer,
                          name="expense_table")
            tables.append(expense_table)
        if self._expense_summary and self._income_summary:
            # note that expense is negative, so add them
            footer = f"Difference : {utils.amount_to_str(expense_total + income_total)}"
        self.report = Report(title=title, start_date=start_date, end_date=end_date, table=tables, footer=footer)

        self.setWindowTitle(self.report.title)
        self.setMinimumSize(650, 600)

        layout = mk_gui_report(self.report, "Click on a row for details")
        self.setLayout(layout)

        # add click handlers
        table_view = self.findChild(QTableView, "income_table")
        # we don't give a crap about deselected, just the selected row
        table_view.selectionModel().selectionChanged.connect(
            lambda selected, deselected : self.row_selected(selected,self._income_summary))
        table_view = self.findChild(QTableView, "expense_table")
        table_view.selectionModel().selectionChanged.connect(
            lambda selected, deselected: self.row_selected(selected, self._expense_summary))

    def load_summary_data(self, start_date, end_date):
        # convert start/end dates from datetime to ordinal for match
        start_date_ord = None if start_date is None else start_date.toordinal()
        end_date_ord = None if end_date is None else end_date.toordinal()
        # first load the transactions
        transactions = []
        for elem in globals.docRoot.findall(f"ope[@account='{globals.ACCOUNT_KEY}']"):
            if date_match(elem, start_date_ord, end_date_ord):
                transactions.append(Transaction(elem))
        # now split into categories
        income_d = {}
        expense_d = {}
        for t in transactions:
            d = expense_d if t.amount < 0 else income_d
            si = d.get(t.category)
            if si is None:
                category_name = globals.categories_d.get(t.category,"Unknown")
                si = SummaryItem(item_id=t.category, item_name=category_name)
                d[t.category] = si
            si.transactions.append(t)
        # now sort by payee, case insensitive
        self._income_summary = sorted(income_d.values(), key=lambda val: val.item_name.lower())
        self._expense_summary = sorted(expense_d.values(), key=lambda val: val.item_name.lower())

    def row_selected(self, selected, data):
        row = selected.first().top()
        summary_item = data[row]
        run_detail(summary_item.item_name, self.report.start_date, self.report.end_date)

def run(start_date, end_date):
    dlg = IncomeVsExpenseReport(start_date, end_date)
    if dlg.exec():
        print("Success!")
    else:
        print("Cancel!")