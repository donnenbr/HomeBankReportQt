from PyQt5.QtWidgets import QMessageBox

from reports.report_classes import Report
from .pdf_exporter import export_to_pdf
from .csv_exporter import export_to_csv
from .dict_exporter import export_to_json, export_to_xml

def do_export(report:Report, export_type:str="PDF", delimiter:str=None):
    export_type = export_type.strip().lower()
    delimiter = delimiter.strip().lower()

    if export_type == 'pdf':
        export_to_pdf(report)
    elif export_type == 'csv':
        export_to_csv(report, delimiter)
    elif export_type == 'json':
        export_to_json(report)
    elif export_type == 'xml':
        export_to_xml(report)
    else:
        QMessageBox.critical(None, "Error!!", f"Export to {export_type} not implemented!!!")