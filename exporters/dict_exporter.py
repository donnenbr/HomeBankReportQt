# export the report data in either xml or json format.  named this way (for lack of anything else)
# because both formats start out by converting the report data to a dictionary.  this is serialized
# as is to JSON or XML.
#
# the original code was written using the XMP api which is bundled with python by default.  there is
# the xmltodioct library which will convert a dict to and from an xml document.  easy tpo use BUT:
#   - the data held within the HomeBank xml file uses annotations to hold the values for a record.
#     and these come thru as "@key".
#   - the result of parsing from the built in api is a "doc root" object with its own methods for
#     finding and getting the data.
# converting the load and fetch code to use dictionaries and the different key names would have
# been more work than simply writing 2 methods here to correctly build the xml doc from a
# diot using the built in api.  so we stuck with the built in api.
#

from  PyQt5.QtWidgets import QFileDialog

from io import BytesIO
import json
import xml.etree.ElementTree as ET

import globals
from .export_utils import export_success, export_failure

# serialize a date object for inclusion in the json or xml data  iso is the best choice
def _mk_serializable_date(date):
    return None if date is None else date.isoformat()

# create the text to be included in an xml node.  this MUST be a string and cannot be a numeric.  None is OK.
def _mk_xml_text(val):
    if val is not None:
        if isinstance(val,str):
            val = val.strip()
        else:
            val = str(val)
    return val

# fixup the transaction instance for serialization.  for now just format the data to iso format
# question: bounce out the category and payee codes????
def _massage_transaction(trans):
    dt = trans.get('date')
    trans['date'] = _mk_serializable_date(dt)
    return trans

# convert a list of transaction objects to a list of dicts
def _transactions_to_dict(transaction_l):
    transactions = []
    for t in transaction_l:
        # category = globals.categories_d.get(row.category, "Unknown")
        transactions.append(_massage_transaction(t.to_dict()))
    return transactions

# convert a single summary item to a dict, with transactions includes as a list of dicts
def _summary_item_to_dict(summary_item):
    return { "name": summary_item.item_name, "amount": summary_item.item_total_amount,
             "transactions": _transactions_to_dict(summary_item.transactions) }

# create a dict representing the details by payee data
def _mk_payee_data(report):
    data = { "type": report.title,
             "start_date": _mk_serializable_date(report.start_date),
             "end_date": _mk_serializable_date(report.end_date),
             "transactions": _transactions_to_dict(report.table.model._data) }
    return data

# create a dict representing the summary by category data
def _mk_category_data(report):
    details = []
    data = { "type": report.title,
             "start_date": _mk_serializable_date(report.start_date),
             "end_date": _mk_serializable_date(report.end_date),
             "details": details }
    for row in report.table.model._data:
        details.append(_summary_item_to_dict(row))
    return data

# create a dict representing the income vs expense data.  the same as above, except the details block is
# replaced by individual blocks for the tables involved.
def _mk_income_vs_expense_data(report):
    data = { "type": report.title,
             "start_date": _mk_serializable_date(report.start_date),
             "end_date": _mk_serializable_date(report.end_date) }
    for tbl in report.table:
        details = []
        for row in tbl.model._data:
            details.append(_summary_item_to_dict(row))
        data[tbl.title.lower()] = details
    return data

# save the json or xml data to a file.  it is assumed that the data has been serialized to a string beforehand.
# should not be a big deal (vs having the documents written directly to the file) since the data should not be THAT big.
# given that we have the file type, we COULD do that if we want.
def _save_file(file_type, data):
    file_dialog = QFileDialog(None)
    file_dialog.setWindowTitle(f"Save Data as {file_type}")
    file_dialog.setFileMode(QFileDialog.FileMode.ExistingFile)
    file_dialog.setViewMode(QFileDialog.ViewMode.Detail)
    if file_dialog.exec():
        try:
            fname = file_dialog.selectedFiles()[0]
            with open(fname, "wt") as f_out:
                f_out.write(data)
                f_out.flush()
            export_success()
        except Exception as ex:
            # print(traceback.format_exc())
            export_failure(ex)

# make the nodes for the transactions in the xml document
def _mk_xml_transaction_nodes(parent_node, trans_l):
    for t in trans_l:
        trans_e = ET.SubElement(parent_node, "transactions")
        for k, v in t.items():
            e = ET.SubElement(trans_e, k)
            e.text = _mk_xml_text(v)

# same as above, except for summary data.  the to be applied to the top node is passed in
def _mk_xml_summary_nodes(parent_node, node_name, summary_l):
    for summary_item in summary_l:
        summary_e = ET.SubElement(parent_node, node_name)
        for k, v in summary_item.items():
            if k == "transactions":
                _mk_xml_transaction_nodes(summary_e, v)
            else:
                e = ET.SubElement(summary_e, k)
                e.text = _mk_xml_text(v)

# create the xml document
def _mk_xml_document(data):
    root = ET.Element("hb_report")
    # serialize the top level data - anything which is not a list
    for k,v in data.items():
        if not isinstance(v,list):
            e = ET.SubElement(root, k)
            e.text = _mk_xml_text(v)

    # now the lists
    if "transactions" in data:
        _mk_xml_transaction_nodes(root, data['transactions'])
    elif "details" in data:
        _mk_xml_summary_nodes(root, "details", data['details'])
    elif data.get("type","") == globals.INCOME_EXPENSE:
        # should be all top level values which ARE lists.
        for k, v in data.items():
            if isinstance(v, list):
                # the node will be named after the key.  ie, "income", "expense"
                _mk_xml_summary_nodes(root, k, v)
    else:
        raise RuntimeError("Do not know how to convert data to XML")

    # convert to xml document object
    tree = ET.ElementTree(root)
    return tree

def _export_report(report, file_type):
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

    if file_type == "json":
        print(json.dumps(data))
        _save_file("JSON", json.dumps(data))
    else:
        xml_doc = _mk_xml_document(data)
        # convert to string
        with BytesIO() as bio:
            xml_doc.write(bio)
            bio.flush()
            # the file write method wants a string, not bytes object, so convert
            # maybe it's the "wt" mode of the open???
            _save_file("XML", bio.getvalue().decode("utf8"))

        # xmldoc = xmltodict.unparse({"hb_report": data})
        # _save_file("XML", xmldoc)

def export_to_json(report):
    _export_report(report, "json")

def export_to_xml(report):
    _export_report(report, "xml")
