from PyQt5.QtCore import Qt, QAbstractTableModel, QModelIndex

from globals import TextAlignment
from utils import date_to_str

from datetime import datetime

# the base class of the QT table view's data model.  you *MUST* implement cellData() which is used
# to return the data for a given row or column
class BaseTableModel(QAbstractTableModel):
    def __init__(self, data, column_defs):
        super().__init__()

        # the underlying data
        self._data = data
        # definitions for the columns
        self.column_defs = column_defs

    def data(self, index, role):
        column = index.column()
        row = index.row()
        if role == Qt.TextAlignmentRole:
            # get the alignment for the cell - left, right, center
            # we also center the data vertically since it looks better
            align = self.column_defs[column].alignment
            if align == TextAlignment.RIGHT:
                return Qt.AlignRight | Qt.AlignVCenter
            elif align == TextAlignment.LEFT:
                return Qt.AlignLeft | Qt.AlignVCenter
            return Qt.AlignHCenter | Qt.AlignVCenter
        elif role == Qt.DisplayRole:
            # return the actual data
            return self.cellData(row, column)
        # ignore everything else
        return None

    def cellData(self, row, column):
        raise NotImplementedError("Cell Data Not implemented !!!")

    # return the heading for a column.  we don't care about orientation
    def headerData(self, column_num, orientation, role):
        if role == Qt.DisplayRole:
            # for reasons known only to QT, we can get a section equal to the number of columns which is a bad index
            if column_num < len(self.column_defs):
                return self.column_defs[column_num].heading

    # return the number of rows
    def rowCount(self, parent=QModelIndex()):
        return len(self._data)

    # same for the columns
    def columnCount(self, parent=QModelIndex()):
        return len(self.column_defs)

# abstraction of a table column.  it has a heading, width, and alignment.
class TableColumn(object):
    heading: str
    width: int
    alignment: TextAlignment

    def __init__(self, heading:str=None, width:int=1, alignment:TextAlignment=TextAlignment.CENTER):
        super().__init__()
        self.heading = heading
        self.width = width
        self.alignment = alignment

# abstraction of a table.  it has an optional title (or prolog), data (rows and columns), and optional footer
# (or legend/epilog).  ideally the header and footer are used when there are more than one table in the report,
# such as income vs expense.  you can control the inclusion of the table title and footer in the exports since
# it may be used to convey a message only for the GUI (ie, "click a row to show details")
class Table(object):
    title: str
    model: BaseTableModel
    footer: str
    name : str

    def __init__(self, model:BaseTableModel, title:str=None, footer:str=None, name="data-table"):
        super().__init__()
        self.title = title
        self.model = model
        self.footer = footer
        self.name = name

# an abstraction of a report.  a report has a title, optional date range, one or more tables, and a footer.
# in most cases the title identifies the report (detail by payee for <some-payee>), and the footer is the
# total
class Report(object):
    title: str
    start_date: datetime
    end_date: datetime
    table: Table|tuple|list
    footer: str

    def __init__(self, title:str, start_date: datetime, end_date: datetime, table:Table|tuple|list, footer:str=None):
        super().__init__()
        self.title = title
        self.start_date = start_date
        self.end_date = end_date
        self.table = table
        self.footer = footer

    def date_range_str(self):
        if self.start_date:
            start_date_str = date_to_str(self.start_date)
            end_date_str = date_to_str(self.end_date)
            date_range_str = f"{start_date_str} to {end_date_str}"
        else:
            date_range_str = "All Dates"
        return date_range_str