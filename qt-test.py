import sys

from PyQt5.QtWidgets import (
    QApplication,
    QCheckBox,
    QComboBox,
    QDateEdit,
    QLabel,
    QLCDNumber,
    QLineEdit,
    QMainWindow,
    QPushButton,
    QRadioButton,
    QButtonGroup,
    QVBoxLayout,
    QGridLayout,
    QTableWidget,
    QTableWidgetItem,
    # wraps models
    QTableView,
    QWidget,
)

from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont

# Subclass QMainWindow to customize your application's main window
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Homebank Reports")

        layout = QGridLayout()
        # layout.setVerticalSpacing(5)
        layout.addWidget(QLabel("Check Me"),0,0)
        cbox = QCheckBox()
        layout.addWidget(cbox,0,1)
        lbl = QLabel("the label")
        lbl.setAlignment(Qt.AlignRight)
        layout.addWidget(lbl,1,0)
        # layout.addWidget(QLabel("Select one"),1,0)
        cmbBox = QComboBox()
        cmbBox.addItems(["one", "two", "three"])
        layout.addWidget(cmbBox,1,1)
        grp1 = QButtonGroup(self)
        rb1 = QRadioButton("option 1")
        rb2 = QRadioButton("option 2")
        grp1.addButton(rb1, 1)
        grp1.addButton(rb2, 2)
        grp2 = QButtonGroup(self)
        rb3 = QRadioButton("option 3")
        rb4 = QRadioButton("option 4")
        grp2.addButton(rb3, 1)
        grp2.addButton(rb4, 2)
        layout.addWidget(rb1, 2,0)
        layout.addWidget(rb2, 2, 1)
        layout.addWidget(rb3, 3, 0)
        layout.addWidget(rb4, 3, 1)

        tableWidget = QTableWidget(50,2)  # 3 rows, 2 columns
        # makes the table readonly.  it is editable by default
        tableWidget.setEditTriggers(QTableWidget.NoEditTriggers)
        tableWidget.setHorizontalHeaderLabels(["Name", "Age"])
        tableWidget.horizontalHeader().setStretchLastSection(True)
        # hide the row numbers
        tableWidget.verticalHeader().setVisible(False)

        for i in range(50):
            tableWidget.setItem(i, 0, QTableWidgetItem(f"Person_{i}"))
            tableWidget.setItem(i, 1, QTableWidgetItem(f"{30+i}"))

        # Apply stylesheet to the horizontal header
        '''
        tableWidget.horizontalHeader().setStyleSheet("""
            QHeaderView::section {
                background-color: #3f51b5; /* Dark blue background */
                color: white; /* White text */
                font-weight: bold;
                padding: 5px;
                border: 1px solid #283593; /* Slightly darker border */
                border-radius: 3px;
            }
            QHeaderView::section:hover {
                background-color: #5c6bc0; /* Lighter blue on hover */
            }
        """)
        '''

        # a central style sheet!!!
        self.setStyleSheet("""
            QHeaderView::section {
                background-color: DarkCyan;
                color: white; /* White text */
                font-weight: bold;
                padding: 5px;
            }
            QHeaderView::section:hover {
                background-color: cyan;
            }
        """)

        layout.addWidget(tableWidget, 4,0, 1,2)

        widget = QWidget()
        font = widget.font()
        print(f"*** font {font.__module__}")
        font.setPointSize(12)
        font.setStyle(QFont.StyleItalic)
        widget.setFont(font)
        widget.setLayout(layout)

        # Set the central widget of the Window. Widget will expand
        # to take up all the space in the window by default.
        self.setCentralWidget(widget)
        self.setFixedWidth(600)

app = QApplication(sys.argv)
window = MainWindow()
window.show()
app.exec()