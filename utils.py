import sys
import xml.etree.ElementTree as ET
from datetime import datetime

from PyQt5.QtWidgets import QMessageBox, QFileDialog

import globals

def load_db(db_fname=None):
    if db_fname is None:
        file_dialog = QFileDialog(None)
        file_dialog.setWindowTitle("Open Homebank File")
        file_dialog.setFileMode(QFileDialog.FileMode.ExistingFile)
        file_dialog.setViewMode(QFileDialog.ViewMode.Detail)
        if file_dialog.exec():
            db_fname = file_dialog.selectedFiles()[0]
        else:
            return None
    try:
        return load_xml(db_fname)
    except Exception as ex:
        print(f"Error loading file - {ex}")
        return None

def load_data():
    print(f"*** args {len(sys.argv)}")
    db_fname = sys.argv[1] if len(sys.argv) > 1 else None
    globals.docRoot = load_db(db_fname)
    if globals.docRoot is None:
        return False
    globals.categories_d = load_categories()
    globals.payees_d = load_payees()
    return True

def load_xml(fname):
    try:
        tree = ET.parse(fname)
        if tree.getroot().tag == "homebank":
            return tree.getroot()
        raise RuntimeError("File is not a Home Bank file!!!")
    except Exception as ex:
        raise RuntimeError(f"File load failed - {ex}")

def load_categories():
    root = globals.docRoot
    # find all categories in use - there's alot of shit we don't use
    category_set = set([x.get("category") for x in root.findall(f"ope[@account='{globals.ACCOUNT_KEY}']")])
    category_d = { globals.DEPOSIT_INFO:"Deposit", globals.TRANSFER_INFO:"Funds Transfer" }
    temp_d = {}
    for e in root.findall("cat"):
        temp_d[e.get("key")] = (e.get("name"),e.get("parent"))
    for (k,(name,parent)) in temp_d.items():
        if k in category_set:
            while parent:
                v = temp_d[parent]
                if v:
                    name = v[0] + " > " + name
                    parent = v[1]
                else:
                    parent = None
            category_d[k] = name

    return category_d

def load_payees():
    root = globals.docRoot
    # filter to only those payees in use
    payee_set = set([x.get("payee") for x in root.findall(f"ope[@account='{globals.ACCOUNT_KEY}']")])
    payee_d = {}
    for e in root.findall("pay"):
        payee_key = e.get("key")
        if payee_key in payee_set:
            payee_d[payee_key] = e.get("name")
    return payee_d

def dict_to_sorted_list(d):
    temp = [x for x in d.values()]
    return sorted(temp, key=lambda val: val.lower())

def date_to_str(date):
    return date.strftime(globals.DATE_FORMAT)

def date_to_iso(date):
    return date.isoformat()

def amount_to_str(amount):
    return globals.AMOUNT_FORMAT % amount

def get_code_for_item(value, d):
    codes = []
    for x in d.items():
        if x[1] == value:
            codes.append(x[0])
    return codes

