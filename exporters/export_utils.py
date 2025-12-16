from PyQt5.QtWidgets import QMessageBox

def export_success():
    QMessageBox.information(None, "Info", "Export file successfully written")

def export_failure(ex):
    QMessageBox.critical(None, "Error!!", f"Export failed - {ex}")