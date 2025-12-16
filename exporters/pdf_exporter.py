import pdfme as pdf
from PyQt5.QtCore import Qt
from  PyQt5.QtWidgets import QFileDialog

from enum import Enum
from datetime import datetime
import traceback

import csv
import json
import xml.etree.ElementTree as ET

from PyQt5.QtWidgets import QMessageBox

import globals
import utils

_MARGIN = 50

# default formats for different elements
formats = {
        "url": {"c": "blue", "u": 1},
        "heading1": {"b": 1, "s": 16, "text_align": "c"},
        "heading2": {"b": 1, "s": 12, "text_align": "c"},
        "heading3": {"b": 1, "s": 10, "text_align": "c"},
        "column_heading" : {"b": 1, "s": 10, "text_align": "c", "cell_fill": "#e6e6e6", "font_size": 24},
        "string_cell" : {"text_align": "l"},
        "number_cell" : {"text_align": "r"},
        "table" : {"s": 8, "border_width": 0.5, "border_color": "black", "border_style": "dotted", "cell_margin": 2},
        "table_group" : {"s": 8, "border_width": 0, "cell_margin": 1},
        # "outer_table" : {"s": 8, "border_width": 0, "margin_left": 0, "margin_right": 0}
    }

class ElementType(Enum):
    HEADING_1 = 1
    HEADING_2 = 2
    HEADING_3 = 3
    TABLE = 4
    TABLE_GROUP = 5
    OLD_TABLE_GROUP = 6

def export_success():
    QMessageBox.information(None, "Info", "Export file successfully written")

def export_failure(ex):
    QMessageBox.critical(None, "Error!!", f"Export failed - {ex}")

def get_column_names(data_model):
    col_names = []
    for i in range(data_model.columnCount()):
        col_names.append(data_model.headerData(i, None, Qt.DisplayRole))
    return col_names

def get_column_widths(data_model):
    col_widths = []
    for i in range(data_model.columnCount()):
        width = data_model.column_defs[i].width
        col_widths.append(1 if width is None or width < 1 else width)
    return col_widths

def get_column_alignments(data_model):
    col_alignments = []
    for i in range(data_model.columnCount()):
        al = data_model.column_defs[i].alignment
        col_alignments.append(globals.TextAlignment.LEFT if al is None else al)
    return col_alignments

def get_model_data(data_model):
    data = []
    for row in range(data_model.rowCount()):
        row_data = []
        for col in range(data_model.columnCount()):
            idx = data_model.index(row, col)
            row_data.append(data_model.data(idx, Qt.DisplayRole))
        data.append(row_data)
    return data

# used by csv exporter
def mk_data_field_names(column_headings):
    fld_names = []
    for h in column_headings:
        x = h.lower()
        fld_names.append("check_num" if x == "check #" else x)
    return fld_names

def mk_document_dict(report):
    elements = []

    elements.append({"type": ElementType.HEADING_1, "value": report.title})
    elements.append({"type": ElementType.HEADING_2, "value": report.date_range_str()})

    income_expense_rpt = report.title == globals.INCOME_EXPENSE
    table_dest = tables = None
    if isinstance(report.table,list) or isinstance(report.table,tuple):
        # more than one table, so create a table group and put the tables in it usaing the same
        # attributes as a single table.
        tables = report.table
        table_dest = []
        elements.append({"type": ElementType.TABLE_GROUP, "tables": table_dest})
    else:
        tables = (report.table,)
        # for single tables, the table will go right into the main elements list
        table_dest = elements
    for table in tables:
        table_dest.append({"type": ElementType.TABLE,
                           "title": table.title,
                           "footer": table.footer,
                           "column_headings": get_column_names(table.model),
                           "column_widths": get_column_widths(table.model),
                           "column_alignments": get_column_alignments(table.model),
                           "margin": _MARGIN,   # for now
                           "table_data": get_model_data(table.model)
                           })
    if report.footer:
        elements.append({"type": ElementType.HEADING_2, "value": report.footer})
    return elements

def mk_pdf_table(el):
    margin = el.get("margin")
    if margin:
        table_style = dict(formats['table'])
        table_style['margin_left'] = table_style['margin_right'] = margin
    else:
        table_style = "table"
    table_contents = [ [{"style": "column_heading", ".": h} for h in el['column_headings']] ]
    column_alignments = el['column_alignments']
    for row in el['table_data']:
        x = []
        for idx,val in enumerate(row):
            if val is None:
                x.append(None)
            else:
                cell_format = None
                if column_alignments is not None and column_alignments[idx] == globals.TextAlignment.RIGHT:
                    cell_format = "number_cell"
                else:
                    cell_format = "string_cell"
                x.append(None if val is None else {"style": cell_format, ".": val})
        table_contents.append(x)
    return {
        'widths': el['column_widths'],
        "style": table_style,
        "table": table_contents
    }

def add_content_to_pdf(content, elements):
    for el in elements:
        etype = el["type"]
        if etype == ElementType.HEADING_1:
            content.append({".": el['value'], "style": "heading1"})
        elif etype == ElementType.HEADING_2:
            content.append({".": el['value'], "style": "heading2"})
        elif etype == ElementType.HEADING_3:
            content.append({".": el['value'], "style": "heading3"})
        elif etype == ElementType.TABLE:
            # a single table
            # optional table header and footer
            title,footer = el.get('title'),el.get('footer')
            if title:
                content.append({".": title, "style": "heading3"})
            content.append(mk_pdf_table(el))
            if footer:
                content.append({".": footer, "style": "heading3"})
        elif etype == ElementType.TABLE_GROUP:
            # multiple tables in a group.  what this gets us is side by side tables with the titles aligned,
            # the top of the tables aligned, and the footers just below each table, like so:
            #       +-----------------+-----------------+
            #       |     title       |      title      |
            #       +-----------------+-----------------+
            #       |    table row    |     table row   |
            #       |    table row    |     table row   |
            #       |    table row    |     table row   |
            #       |    table row    +-----------------+
            #       |    table row    |      footer     |
            #       |    table row    +-----------------+
            #       |    table row    |
            #       |    table row    |
            #       +-----------------+
            #       |     footer      |
            #       +-----------------+
            # with no border aside from the "table row" data
            # this satisfies dr. bobby's obsession for a nice report.  he di NOT like the footers aligned at the
            # bottom of the longest table
            #
            table_group_style = dict(formats['table_group'])
            have_titles = have_footers = False
            # list to hold each of the "sections" of each column which contains a table: the options title and footer,
            # and the table itself
            table_title = []
            table_data = []
            table_footer = []
            for tbl in el['tables']:
                # default the title and footer to blank since None is NOT allowed in the pdf
                title, footer = tbl.get('title',''), tbl.get('footer','')
                # determine if we have a title or footer for any table
                have_titles |= (title != '')
                have_footers |= (footer != '')
                # now add the data to each section so column[x] is made up of table_title[x], table_data[x],
                # and table_footer[x].
                table_title.append({".": title, "style": "heading3"})
                table_data.append(mk_pdf_table(tbl))
                table_footer.append({".": footer, "style": "heading3"})
            # for the outer table
            outer_table_contents = []
            for idx,tbl in enumerate(el['tables']):
                inner_table_contents = []
                # add title and footer to ALL tables if at least one has a title or footer.  this lets all line up.
                if have_titles:
                    inner_table_contents.append([table_title[idx]])
                inner_table_contents.append([table_data[idx]])
                if have_footers:
                    inner_table_contents.append([table_footer[idx]])
                # and this comprises a one column table with the rows being the title, table data, and footer
                outer_table_contents.append(
                    {
                        'widths': [1],
                        "style": table_group_style,
                        "table": inner_table_contents
                    }
                )
            # calculate column widths based on 100%.  the cell margin of the table group format will leave a small
            # space between the tables !!!
            num_tables = len(el['tables'])
            column_widths = list([100.0 / num_tables] * num_tables)
            content.append({
                'widths': column_widths,
                "style": table_group_style,
                # outer contents is a list, so it will be interpreted as numerous rows, so wrap it in a list to
                # make it one row with several columns
                "table": [outer_table_contents]
            })
        elif etype == ElementType.OLD_TABLE_GROUP:
            # the original attempt, which had the table footers aligned under the longest table.
            # multiple tables in a group.  what this gets us is side by side tables with the titles aligned,
            # the top of the tables aligned, and the footers aligned UNDER THE LONGEST TABLE.
            # it looks like this:
            #       +-----------------+-----------------+
            #       |     title       |      title      |
            #       +-----------------+-----------------+
            #       |    table row    |     table row   |
            #       |    table row    |     table row   |
            #       |    table row    |     table row   |
            #       |    table row    |                 |
            #       |    table row    |                 |
            #       +-----------------+-----------------+
            #       |     footer      |     footer      |
            #       +-----------------+-----------------+
            # with no border aside from the "table row" data
            # good enough?  to get the footer directly under its table, we'd have to make the outer table have just
            # one row where each cell is a table.  each table then contains just one column of three rows: the title,
            # inner table data, and the footer
            #
            table_group_style = dict(formats['table_group'])
            have_titles = have_footers = False
            table_title = []
            table_data = []
            table_footer = []
            for idx,tbl in enumerate(el['tables']):
                if idx:
                    table_title.append({".": " "})
                    table_data.append({".": " "})
                    table_footer.append({".": " "})
                title, footer = tbl.get('title',''), tbl.get('footer','')
                have_titles |= (title != '')
                have_footers |= (footer != '')
                table_title.append({".": title, "style": "heading3"})
                table_data.append(mk_pdf_table(tbl))
                table_footer.append({".": footer, "style": "heading3"})
            table_contents = []
            if have_titles:
                table_contents.append(table_title)
            table_contents.append(table_data)
            if have_footers:
                table_contents.append(table_footer)
            content.append({
                'widths': [30, 1, 30],
                "style": table_group_style,
                "table": table_contents
            })
        else:
            raise ValueError(f"element type {etype} is invalid")

def create_pdf(fname, elements):
    today_str = utils.date_to_str(datetime.now())

    content = []
    add_content_to_pdf(content, elements)

    document = {
        "style": {
            "margin_bottom": 15, "text_align": "j",
            "page_size": "letter", "margin": [60, 50]
        },
        "formats": formats,
        "running_sections": {
            "header": {
                "x": "left", "y": 20, "height": "top", "style": {"text_align": "r"},
                "content": [{".": today_str}]
            },
            "footer": {
                "x": "left", "y": 740, "height": "bottom", "style": {"text_align": "c"},
                "content": [{".": ["Page ", {"var": "$page"}]}]
            }
        },
        "sections": [
            {
                # "style": {"page_numbering_style": "roman"},
                "running_sections": ["header", "footer"],
                "content": content
            }
        ]
    }

    try:
        with open(fname, "wb") as f:
            pdf.build_pdf(document, f)
        export_success()
    except Exception as ex:
        # print(traceback.format_exc())
        export_failure(ex)

def export_to_pdf(report):
    # construct the document using our shorthand method
    elements = mk_document_dict(report)

    file_dialog = QFileDialog(None)
    file_dialog.setWindowTitle("Save Report as PDF")
    file_dialog.setFileMode(QFileDialog.FileMode.AnyFile)
    file_dialog.setViewMode(QFileDialog.ViewMode.Detail)
    if file_dialog.exec():
        fname = file_dialog.selectedFiles()[0]
        create_pdf(fname, elements)