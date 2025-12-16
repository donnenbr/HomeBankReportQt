import sys
from datetime import datetime
from os import path

from PyQt5.QtWidgets import (
    QApplication,
    QComboBox,
    QDateEdit,
    QLabel,
    QMainWindow,
    QPushButton,
    QRadioButton,
    QButtonGroup,
    QHBoxLayout,
    QVBoxLayout,
    QGridLayout,
    QWidget,
    QMessageBox
)

from PyQt5.QtCore import Qt, QDate

import globals
import utils
import reports

from globals import report_types

class HbReportMainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.reportComboBox = None
        self.categoryComboBox = None
        self.payeeComboBox = None
        # the date section
        self.allDatesBtn = None
        self.yearToDateBtn = None
        self.lastYearBtn = None
        self.customDatesBtn = None
        self.startDate = None
        self.endDate = None

        self.generateReportBtn = None
        # start and end dates too

        self.setWindowTitle("Homebank Reports")

        layout = QVBoxLayout()
        layout.setSpacing(10)
        # l, t, r, b
        layout.setContentsMargins(20, 20, 20, 20)

        self.add_controls(layout)

        widget = QWidget()
        widget.setLayout(layout)

        self.setCentralWidget(widget)

    def add_controls(self, layout):
        grid = QGridLayout()
        layout.addLayout(grid)
        lbl = QLabel("Report :")
        lbl.setAlignment(Qt.AlignRight|Qt.AlignVCenter)
        self.reportComboBox = QComboBox()
        self.reportComboBox.setEditable(False)
        temp = [None]
        temp.extend(report_types)
        self.reportComboBox.addItems(temp)
        grid.addWidget(lbl, 0, 0)
        grid.addWidget(self.reportComboBox, 0, 1)
        self.reportComboBox.currentTextChanged.connect(self.report_selected)

        lbl = QLabel("Category :")
        lbl.setAlignment(Qt.AlignRight|Qt.AlignVCenter)
        self.categoryComboBox = QComboBox()
        self.categoryComboBox.setEditable(False)
        self.categoryComboBox.setDisabled(True)
        temp = utils.dict_to_sorted_list(globals.categories_d)
        temp.insert(0, None)
        self.categoryComboBox.addItems(temp)
        grid.addWidget(lbl, 1, 0)
        grid.addWidget(self.categoryComboBox, 1, 1)

        lbl = QLabel("Payee :")
        lbl.setAlignment(Qt.AlignRight|Qt.AlignVCenter)
        self.payeeComboBox = QComboBox()
        self.payeeComboBox.setEditable(False)
        self.payeeComboBox.setDisabled(True)
        temp = utils.dict_to_sorted_list(globals.payees_d)
        temp.insert(0, None)
        self.payeeComboBox.addItems(temp)
        grid.addWidget(lbl, 2, 0)
        grid.addWidget(self.payeeComboBox, 2, 1)

        vbox = QVBoxLayout()
        layout.addLayout(vbox)
        vbox.addWidget(QLabel("Date Range:"))
        hbox = QHBoxLayout()
        vbox.addLayout(hbox)
        btnGroup = QButtonGroup(self)
        self.allDatesBtn = QRadioButton("All dates")
        btnGroup.addButton(self.allDatesBtn)
        hbox.addWidget(self.allDatesBtn)
        self.yearToDateBtn = QRadioButton("Year to Date")
        btnGroup.addButton(self.yearToDateBtn)
        hbox.addWidget(self.yearToDateBtn)
        self.lastYearBtn = QRadioButton("Last Year")
        btnGroup.addButton(self.lastYearBtn)
        hbox.addWidget(self.lastYearBtn)
        self.customDatesBtn = QRadioButton("Custom Dates")
        btnGroup.addButton(self.customDatesBtn)
        hbox.addWidget(self.customDatesBtn)
        hbox = QHBoxLayout()
        vbox.addLayout(hbox)
        self.startDate = QDateEdit()
        self.startDate.setDisplayFormat("MM/dd/yyyy")
        self.startDate.setDate(QDate.currentDate())
        self.endDate = QDateEdit()
        self.endDate.setDisplayFormat("MM/dd/yyyy")
        self.endDate.setDate(QDate.currentDate())
        hbox.addWidget(QLabel("Start Date:"))
        hbox.addWidget(self.startDate,Qt.AlignLeft)
        hbox.addWidget(QLabel("End Date:"))
        hbox.addWidget(self.endDate, Qt.AlignLeft)

        # add some space before the button
        layout.addSpacing(30)
        hbox = QHBoxLayout()
        layout.addLayout(hbox)
        self.generateReportBtn = QPushButton("Generate Report")
        self.generateReportBtn.setEnabled(False)
        hbox.addWidget(self.generateReportBtn, stretch=0, alignment=Qt.AlignHCenter)
        self.generateReportBtn.clicked.connect(self.generate_report)

    def report_selected(self, report):
        self.categoryComboBox.setEnabled(globals.SUMMARY_BY_CATEGORY == report)
        self.payeeComboBox.setEnabled(globals.DETAIL_BY_PAYEE == report)
        # handle None or blank
        self.generateReportBtn.setEnabled(not (not report))

    def generate_report(self):
        report = None
        idx = self.reportComboBox.currentIndex()
        if idx is not None:
            report = self.reportComboBox.itemText(idx)
        if report is None:
            QMessageBox.critical(self, "Error !!!", "You must select a report")
            return
        try:
            start_date,end_date = self.get_date_range()
        except Exception as ex:
            QMessageBox.critical(self, "Error !!!", str(ex))
            return

        if report == globals.SUMMARY_BY_CATEGORY:
            category = self.categoryComboBox.currentText()
            if not category:
                QMessageBox.critical(self, "Error !!!", "Category not specified")
                return
            reports.summary_by_category(category, start_date, end_date)
        elif report == globals.DETAIL_BY_PAYEE:
            payee = self.payeeComboBox.currentText()
            if not payee:
                QMessageBox.critical(self, "Error !!!", "Payee not specified")
                return
            reports.detail_by_payee(payee, start_date, end_date)
        elif report == globals.INCOME_EXPENSE:
            reports.income_vs_expense(start_date, end_date)
        else:
            QMessageBox.critical(self, "Error !!!", f"UNKNOWN REPORT {report}")

    def get_date_range(self):
        if self.allDatesBtn.isChecked():
            return (None,None)
        elif self.yearToDateBtn.isChecked():
            now = datetime.now()
            year = now.year
            start_date = datetime(year, 1, 1, 0, 0, 0)
            end_date = datetime(year, now.month, now.day, 23, 59, 59)
            return (start_date,end_date)
        elif self.lastYearBtn.isChecked():
            now = datetime.now()
            year = now.year - 1
            start_date = datetime(year, 1, 1, 0, 0, 0)
            end_date = datetime(year, 12, 31, 23, 59, 59)
            return (start_date,end_date)
        elif self.customDatesBtn.isChecked():
            q_start = self.startDate.date()
            q_end = self.endDate.date()
            # it seems impossible to have no value, but we check any way
            if not (q_start and q_end):
                raise ValueError("Both start and end dates must be specified")
            if q_end < q_start:
                raise ValueError("End date cannot precede start date")
            start_date = datetime(q_start.year(), q_start.month(), q_start.day(), 0, 0, 0)
            end_date = datetime(q_end.year(), q_end.month(), q_end.day(), 23, 59, 29)
            return (start_date,end_date)
        raise RuntimeError("You must select a date option")

app = QApplication(sys.argv)
utils.load_data()
print(f"*** categories {len(globals.categories_d)}, payees {len(globals.payees_d)}")
css_fname = path.join(path.split(__file__)[0], "styles.css")
with open(css_fname,"r") as f:
    app.setStyleSheet(f.read())
window = HbReportMainWindow()
window.show()
app.exec()