import os

from PySide2 import QtCore
from cbr_to_connex import main_converter
from app_constants import Constants


class AppSignal(QtCore.QObject):
    completed_signal = QtCore.Signal(str)
    progress_signal = QtCore.Signal(int, str)


class AppThread(QtCore.QThread):
    def __init__(self, parent):
        super().__init__(parent)
        self.signal_obj = AppSignal()
        self.input_selection = []
        self.output_selection = ""

    def run(self):
        # my thread code goes here
        # use this signal to update progress
        progress_emitter = self.signal_obj.progress_signal.emit
        # print(self.input_selection is list)
        count = 0
        result = True
        for i in self.input_selection:
            # print(i)
            count += 1
            result &= main_converter(i, self.output_selection)
            progress_emitter(count, os.path.split(i)[1])
        if result:
            self.signal_obj.completed_signal.emit(Constants.str_msg_success)
        else:
            self.signal_obj.completed_signal.emit(Constants.str_msg_error)
