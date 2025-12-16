from datetime import datetime
# import exporters

import globals
# import utils

def get_element_category(elem):
    elem_category = elem.get("category")
    if not elem_category:
        elem_info = elem.get("info")
        if elem_info in (globals.DEPOSIT_INFO, globals.TRANSFER_INFO):
            elem_category = elem_info
    return elem_category

class Transaction(object):
    def __init__(self, elem):
        self.date = datetime.fromordinal(int(elem.get("date")))
        self.amount = float(elem.get("amount",0))
        self.category = get_element_category(elem)
        self.payee = elem.get("payee")
        self.info = elem.get("info")
        self.comment = elem.get("wording")
        self.state = elem.get("st")

    def is_reconciled(self):
        return self.state == "2"

    def to_dict(self):
        return {"amount": self.amount,
                "date": self.date,
                "category_cd": self.category,
                "category": globals.categories_d.get(self.category,"Unknown"),
                "payee_cd": self.payee,
                "payee": globals.payees_d.get(self.payee,"Unknown"),
                "info": self.info,
                "comment": self.comment,
                "state": self.state,
                "reconciled": self.is_reconciled()}


# the idea is to have an object containing the id and name of an item (payee or category), the transactions
# which  belong to it, and calculate the sum of the transactions this SHOULD allow us to use ONE dict of
# item id -> summary item.  sort a list of the latter (dict values) by the name and you should be good to go
# as the SummaryItem contains the id, which we may not need to do details anyway.
class SummaryItem(object):
    def __init__(self, item_id=None, item_name=None):
        self.item_id = item_id
        self.item_name = item_name
        self.transactions = []
        self.item_total_amount = None

    @property
    def total_amount(self):
        if self.item_total_amount is None:
            total_amt = 0
            if self.transactions:
                for t in self.transactions:
                    total_amt += t.amount if t.amount else 0
            self.item_total_amount = total_amt
        return self.item_total_amount

    def to_dict(self):
        transactions = []
        d = {"item_name": self.item_name,
            "item_id": self.item_id,
            "item_total_amount": self.item_total_amount,
            "transactions": transactions
        }
        for t in self.transactions:
            transactions.append(t.to_dict())

        return d
