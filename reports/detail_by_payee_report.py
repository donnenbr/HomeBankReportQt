from PyQt5.QtWidgets import QDialog

import utils
import globals
from .report_utils import (
    payee_match,
    mk_gui_report
)
from .report_classes import BaseTableModel, Report, Table, TableColumn
from classes import Transaction

class PayeeTableModel(BaseTableModel):
    def __init__(self, data, column_headers):
        super().__init__(data, column_headers)

    def cellData(self, row, column):
        transaction = self._data[row]
        if column == 0:
            return utils.date_to_str(transaction.date)
        elif column == 1:
            return transaction.info
        elif column == 2:
            return utils.amount_to_str(transaction.amount)
        elif column == 3:
            return transaction.comment

class PayeeReport(QDialog):
    _transactions = None
    _columns =  (TableColumn(heading="Date", width=1),
                 TableColumn(heading="Check #", width=1),
                 TableColumn(heading="Amount", width=1,alignment=globals.TextAlignment.RIGHT),
                 TableColumn(heading="Comment",width=4))
    report = None

    def __init__(self, payee, start_date, end_date):
        super().__init__()

        self.load_transactions(payee, start_date, end_date)

        title = f"Details by Payee for {payee}"
        footer = table = model = None
        if self._transactions:
            model = PayeeTableModel(self._transactions, self._columns)
            table = Table(title=None, model=model, footer=None)
            total = 0.0
            for t in self._transactions:
                total += t.amount
            footer = f"Total : {utils.amount_to_str(total)}"
        self.report = Report(title=title, start_date=start_date, end_date=end_date, table=table, footer=footer)

        self.setWindowTitle(self.report.title)
        self.setMinimumSize(650, 600)

        layout = mk_gui_report(self.report)
        self.setLayout(layout)

    def load_transactions(self, payee, start_date, end_date):
        print("****** LOAD TRANS *****")
        x = utils.get_code_for_item(payee, globals.payees_d)
        if not x:
            raise RuntimeError(f"Payee {payee} not found")
        if len(x) > 1:
            print(f"*** more than one code for payee {payee}")
        payee_id = x[0]

        trans = []
        for elem in globals.docRoot.findall(f"ope[@account='{globals.ACCOUNT_KEY}']"):
            if payee_match(elem, payee_id, start_date, end_date):
                trans.append(Transaction(elem))
        # by default they should be in sorted date order because they are in the xml file that way
        # we'll sort them anyway to be sure
        self._transactions = sorted(trans, key=lambda val: val.date, reverse=False)

def run(payee, start_date, end_date):
    dlg = PayeeReport(payee, start_date, end_date)
    if dlg.exec():
        print("Success!")
    else:
        print("Cancel!")
