from  PyQt5.QtWidgets import QFileDialog

import csv

import globals
import utils

from .export_utils import export_success, export_failure

# in the _mk_XXX functions below, we create a list of lists for the data to be put into the csv file
# the first row is the column headings and the subsequent rows are the data.  this lets us rename columns
# without resorting to dealing with dictionaries.
def _mk_payee_data(report):
    # we'll include the payee in the data so it is obvious
    # it should be the same for all rows.  we assume we have at least one row or we would not be exporting
    # anything
    payee = globals.payees_d.get(report.table.model._data[0].payee,"Unknown")
    data = [ ["Payee", "Category", "Date", "Check #", "Amount", "Comment"] ]
    for row in report.table.model._data:
        category = globals.categories_d.get(row.category,"Unknown")
        data.append([payee, category, utils.date_to_str(row.date), row.info, row.amount, row.comment])
    return data

def _mk_category_data(report):
    # we'll include the category as we did for the payee
    category = None
    data = [ ["Category", "Payee", "Total Amount"] ]
    for row in report.table.model._data:
        if not category:
            t = row.transactions[0]
            category = globals.categories_d.get(t.category,"Unknown")
        data.append([category,row.item_name,row.item_total_amount])
    return data

def _mk_income_vs_expense_data(report):
    # we assume we have two tables: one for income one for expense.  we take the table title as its "type" to be
    # included in the data
    data = [ ['Type', 'Category', "Amount"] ]
    for tbl in report.table:
        tbl_type = "Unknown" if tbl.title is None else tbl.title
        for row in tbl.model._data:
            data.append([tbl_type, row.item_name, row.item_total_amount])
    return data

def export_to_csv(report, delimiter=None):
    # convert the delimiter "name" (comma, tab, etc.) into a single character.
    delimiter_d = {"comma":',', "tab":'\t', "space":' ', "colon":':', "semicolon":';'}
    delim = delimiter_d.get(delimiter,',')
    print(f"*** delimiter [{delimiter}], delim [{delim}]")

    # determine which report to run based on the report title.  maybe the report object should have a type
    # as a better solution?????
    title = report.title
    # now get the data
    data = None
    if title.startswith("Details by Payee "):
        data = _mk_payee_data(report)
    elif title.startswith("Summary by Category "):
        data = _mk_category_data(report)
    elif title == globals.INCOME_EXPENSE:
        data = _mk_income_vs_expense_data(report)

    # and write the csv file
    file_dialog = QFileDialog(None)
    file_dialog.setWindowTitle("Save Data as CSV")
    file_dialog.setFileMode(QFileDialog.FileMode.AnyFile)
    file_dialog.setViewMode(QFileDialog.ViewMode.Detail)
    if file_dialog.exec():
        try:
            fname = file_dialog.selectedFiles()[0]
            with open(fname, "wt") as f_out:
                csv_out = csv.writer(f_out, delimiter=delim)
                csv_out.writerows(data)
            export_success()
        except Exception as ex:
            # print(traceback.format_exc())
            export_failure(ex)
