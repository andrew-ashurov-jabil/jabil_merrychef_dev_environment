from PySide2 import QtWidgets
from app_widget import AppMainWindow


def start():
    app = QtWidgets.QApplication([])
    widget = AppMainWindow()
    widget.show()
    widget.setMaximumHeight(widget.height())
    app.exec_()
# command used to buid the project
# cxFreeze -c App\main.py --target-dir build\ --target-name Converter --base-name=WIN32GUI --include-files Audio\
# test build command
# cxFreeze -c tkinter\test.py --target-dir testBuild\ --base-name=WIN32GUI --include-files Audio\


if __name__ == "__main__":
    start()

# start()
