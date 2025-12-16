from PyQt5.QtWidgets import (
    QDialog,
    QTableView
)

import utils
from .report_utils import (
    category_match,
    mk_gui_report
)
from .report_classes import BaseTableModel, Report, Table, TableColumn
from classes import Transaction, SummaryItem

import globals

from .detail_by_payee_report import run as run_details

class CategoryTableModel(BaseTableModel):
    def __init__(self, data, column_headers):
        super().__init__(data, column_headers)

    def cellData(self, row, column):
        summary_item = self._data[row]
        if column == 0:
            return summary_item.item_name
        elif column == 1:
            return utils.amount_to_str(summary_item.total_amount)

class CategoryReport(QDialog):
    _summary_items = None
    _columns =  (TableColumn(heading="Payee", width=4),
                 TableColumn(heading="Amount", width=1,alignment=globals.TextAlignment.RIGHT))
    report = None

    def __init__(self,  category, start_date, end_date):
        super().__init__()

        self.load_summary_data(category, start_date, end_date)

        # create the report object
        title = f"Summary by Category for {category}"
        footer = table = None
        if self._summary_items:
            model = CategoryTableModel(self._summary_items, self._columns)
            table = Table(model=model)
            total = 0.0
            for si in self._summary_items:
                total += si.total_amount
            footer = f"Total : {utils.amount_to_str(total)}"
        self.report = Report(title=title, start_date=start_date, end_date=end_date, table=table, footer=footer)

        self.setWindowTitle(self.report.title)
        self.setMinimumSize(650, 600)

        layout = mk_gui_report(self.report, "Click on a row for details")
        self.setLayout(layout)
        # define the row click handler
        # find the table_view object.  it's the only one, so we don't need the name
        table_view = self.findChild(QTableView)
        table_view.selectionModel().selectionChanged.connect(self.row_selected)

    def load_summary_data(self, category, start_date, end_date):
        x = utils.get_code_for_item(category, globals.categories_d)
        if not x:
            raise RuntimeError(f"Category {category} not found")
        if len(x) > 1:
            print(f"*** more than one code for payee {category}")
        category_id = x[0]

        # first load the transactions
        transactions = []
        for elem in globals.docRoot.findall(f"ope[@account='{globals.ACCOUNT_KEY}']"):
            if category_match(elem, category_id, start_date, end_date):
                transactions.append(Transaction(elem))
        # now split into categories
        summary_d = {}
        for t in transactions:
            si = summary_d.get(t.payee)
            if si is None:
                payee_name = globals.payees_d.get(t.payee)
                si = SummaryItem(item_id=t.payee, item_name=payee_name)
                summary_d[t.payee] = si
            si.transactions.append(t)
        # now sort by payee, case insensitive
        self._summary_items = sorted(summary_d.values(), key=lambda val: val.item_name.lower())

    def row_selected(self, selected, deselected):
        row = selected.first().top()
        summary_item = self._summary_items[row]
        run_details(summary_item.item_name, self.report.start_date, self.report.end_date)

def run(category, start_date, end_date):
    dlg = CategoryReport(category, start_date, end_date)
    if dlg.exec():
        print("Success!")
    else:
        print("Cancel!")