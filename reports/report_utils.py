from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (
    QHBoxLayout,
    QVBoxLayout,
    QHeaderView,
    QComboBox,
    QPushButton,
    QLabel,
    QTableView
)

import globals
from .report_classes import Report
from exporters import do_export

def _get_element_category(elem):
    elem_category = elem.get("category")
    if not elem_category:
        elem_info = elem.get("info")
        if elem_info in (globals.DEPOSIT_INFO, globals.TRANSFER_INFO):
            elem_category = elem_info
    return elem_category

def category_match(elem, category_id, start_date, end_date):
    start_date_ord = None if start_date is None else start_date.toordinal()
    end_date_ord = None if end_date is None else end_date.toordinal()
    elem_category = _get_element_category(elem)
    if elem_category == category_id:
        return date_match(elem, start_date_ord, end_date_ord)
    return False


def payee_match(elem, payee_id, start_date, end_date):
    start_date_ord = None if start_date is None else start_date.toordinal()
    end_date_ord = None if end_date is None else end_date.toordinal()
    if elem.get("payee") == payee_id:
        return date_match(elem, start_date_ord, end_date_ord)
    return False


def date_match(elem, start_date, end_date):
    # assumption - start date is None, end_date is None also and that means no date range
    if start_date is None or (start_date <= int(elem.get("date")) <= end_date):
        return True
    return False

def mk_title_label(title):
    label = QLabel(title)
    label.setAlignment(Qt.AlignHCenter)
    font = label.font()
    font.setPointSize(globals.TITLE_FONT_SIZE)
    label.setFont(font)
    return label

def mk_subtitle_label(txt):
    label = QLabel(txt)
    label.setAlignment(Qt.AlignHCenter)
    font = label.font()
    font.setPointSize(globals.SUBTITLE_FONT_SIZE)
    label.setFont(font)
    return label

def mk_no_data_label():
    label = QLabel("There is no data to display")
    label.setProperty("no-data", True)
    label.setAlignment(Qt.AlignHCenter)
    return label

def mk_table_view(model):
    table_view = QTableView()
    table_view.setModel(model)
    table_view.setSelectionMode(QTableView.SingleSelection)
    table_view.verticalHeader().setVisible(False)
    # makes the table readonly.  it is editable by default
    table_view.setEditTriggers(QTableView.NoEditTriggers)
    return table_view

def mk_export_panel(report:Report):
    hbox = QHBoxLayout()
    hbox.setObjectName("export_panel")
    export_btn = QPushButton("Export")
    export_btn.setProperty("small", True)
    hbox.addWidget(export_btn)
    lbl = QLabel("Export Type:")
    lbl.setAlignment(Qt.AlignRight|Qt.AlignVCenter)
    hbox.addWidget(lbl)
    export_type_cbox = QComboBox()
    export_types = ['PDF', "CSV", "XML", "JSON"]
    export_type_cbox.addItems(export_types)
    hbox.addWidget(export_type_cbox)
    # need this for the handler whether it is on the GUI or not
    export_delimiter_cbox = QComboBox()
    export_delimiter_cbox.addItems(("Comma","Tab","Space","Colon","Semicolon"))
    lbl = QLabel("CSV Delimiter:")
    lbl.setAlignment(Qt.AlignRight|Qt.AlignVCenter)
    hbox.addWidget(lbl)
    hbox.addWidget(export_delimiter_cbox)
    export_btn.clicked.connect(
        lambda: export_handler(export_type_cbox, export_delimiter_cbox, report))

    return hbox

def export_handler(export_type_cbox, export_delimiter_cbox, report):
    export_type = export_type_cbox.currentText()
    export_delim = export_delimiter_cbox.currentText()
    do_export(report, export_type, export_delim)

def create_table_view(model):
    table_view = mk_table_view(model)
    # stretch any row with a width > 1
    for idx,col in enumerate(model.column_defs):
        if col.width is not None and col.width > 1:
            table_view.horizontalHeader().setSectionResizeMode(idx, QHeaderView.Stretch)

    return table_view

def mk_gui_report(report, extra_info=None):
    layout = QVBoxLayout()
    layout.setSpacing(20)
    layout.setContentsMargins(20, 20, 20, 20)
    layout.addWidget(mk_title_label(report.date_range_str()))

    # add the table(s)
    if report.table:
        # table_layout will be the layout (vertical) for a single table
        # multi_table_layout will be the layout (horizontal) for all the tables
        table_layout = multi_table_layout = None
        if isinstance(report.table,list) or isinstance(report.table,tuple):
            tables = report.table
        else:
            tables = (report.table,)
        multiple_tables = len(tables) > 1
        if multiple_tables:
            multi_table_layout = QHBoxLayout()
            layout.addLayout(multi_table_layout)
        else:
            # one table, so use the current layout which assumed to be vertical
            table_layout = layout
        for table in tables:
            if multiple_tables:
                # new vertical layout for this table
                table_layout = QVBoxLayout()
                multi_table_layout.addLayout(table_layout)
            table_view = create_table_view(table.model)
            table_view.setObjectName(table.name)
            if table.title:
                table_layout.addWidget(mk_subtitle_label(table.title))
            table_layout.addWidget(table_view)
            if table.footer:
                table_layout.addWidget(mk_subtitle_label(table.footer))

        if extra_info:
            layout.addWidget(mk_subtitle_label(extra_info))
        layout.addWidget(mk_title_label(report.footer))
        export_panel = mk_export_panel(report)
        layout.addLayout(export_panel)
    else:
        layout.addWidget(mk_no_data_label())

    return layout
