from enum import Enum

# global variables

# the xml document root
docRoot = None

# dicts of payees and categories, keyed by id
payees_d = categories_d = account_d = None

# constants for report types
SUMMARY_BY_CATEGORY = "Summary by Category"
DETAIL_BY_PAYEE = "Detail by Payee"
INCOME_EXPENSE = "Income vs. Expense"
# RECONCILIATION_REPORT = "Reconciliation Report"
report_types = [SUMMARY_BY_CATEGORY, DETAIL_BY_PAYEE, INCOME_EXPENSE]

REPORT_BACKGROUND_COLOR = "white"

AMOUNT_FORMAT = "%.2f"
DATE_FORMAT = "%d-%b-%Y"
TITLE_FONT_SIZE = 14
SUBTITLE_FONT_SIZE = 12

class TextAlignment(Enum):
    RIGHT = 1,
    LEFT = 2,
    CENTER = 3

# deposits and transfers between account do not have categories, so we'll make fake ones for them
# these match the info values in the transactions
DEPOSIT_INFO = 'DEP'
TRANSFER_INFO = 'TXFR'

# the transactions are for ALL accounts, so just use the one we want of things like funds transfers will cancel
# out.  maybe allow selection of account but didn't see much when switching to money market.  maybe in the future.
# or maybe pass as command line arg when the app starts.
# 2 = wf crown classic checking, 3 = wf money market, 4 = OLD cap account which contains NOTHING!!!
ACCOUNT_KEY = "2"   # wf crown classic checking