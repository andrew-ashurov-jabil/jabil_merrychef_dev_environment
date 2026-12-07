from PySide2 import QtWidgets, QtCore
from app_thread import AppThread
from app_address_bar import AppAddressBarOutput, AppAddressBarInput
from app_constants import Constants
import time


class AppMainWindow(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()
        self.app_thread = AppThread(self)
        self.main_layout = QtWidgets.QVBoxLayout(self)
        self.valid_input = False
        self.valid_output = False
        self.setWindowTitle(Constants.str_main_window_title)
        # self.setMinimumWidth(450)
        # self.setMinimumHeight(290)
        # self.setMaximumWidth(600)
        # two boxes
        self.input_address_box = AppAddressBarInput(self, Constants.str_input_box_title,
                                                    Constants.str_nothing_selected)
        self.output_address_box = AppAddressBarOutput(self, Constants.str_output_box_title,
                                                      Constants.str_nothing_selected)
        self.convert_button = QtWidgets.QPushButton(Constants.str_button_convert)
        self.exit_button = QtWidgets.QPushButton(Constants.str_button_exit)
        self.output_progress_box = QtWidgets.QGroupBox(Constants.str_progress_box_title)
        self.output_progress_box.setAlignment(QtCore.Qt.AlignHCenter)
        self.progress_box_layout = QtWidgets.QVBoxLayout()
        self.output_progress_box.setLayout(self.progress_box_layout)
        self.output_label = QtWidgets.QLabel(Constants.str_output_log_txt)
        self.controls_box = QtWidgets.QWidget(self)
        self.controls_button_layout = QtWidgets.QHBoxLayout(self)
        self.controls_box.setLayout(self.controls_button_layout)
        self.main_layout.addWidget(self.input_address_box)
        self.main_layout.addWidget(self.output_address_box)
        self.main_layout.addWidget(self.controls_box, alignment=QtCore.Qt.AlignCenter)
        self.main_layout.addWidget(self.output_progress_box)
        self.__add_control_buttons()
        self.app_thread.signal_obj.completed_signal.connect(self.thread_complete)
        self.app_thread.signal_obj.progress_signal.connect(self.thread_progress)
        self.progress_bar = QtWidgets.QProgressBar()
        # self.main_layout.addWidget(self.progress_bar)
        self.progress_box_layout.addWidget(self.output_label)
        self.progress_box_layout.addWidget(self.progress_bar)
        self.setLayout(self.main_layout)

    def __add_control_buttons(self):
        self.exit_button.setSizePolicy(QtWidgets.QSizePolicy.Fixed, QtWidgets.QSizePolicy.Fixed)
        self.convert_button.setSizePolicy(QtWidgets.QSizePolicy.Fixed, QtWidgets.QSizePolicy.Fixed)
        self.controls_button_layout.addWidget(self.convert_button)
        self.controls_button_layout.addWidget(self.exit_button)
        self.convert_button.setEnabled(False)
        self.convert_button.clicked.connect(self.start_thread)
        self.exit_button.clicked.connect(self.app_exit)
        # self.main_layout

    @QtCore.Slot(int, str)
    def thread_progress(self, num, txt):
        self.progress_bar.setValue(num)
        self.output_label.setText(txt)

    @QtCore.Slot(str)
    def thread_complete(self, txt):
        # print(txt)
        self.__enable_buttons(True)
        self.output_label.setText(txt)
        # self.convert_button.setText("Exit")
        # self.convert_button.clicked.connect(self.app_exit)

    def app_exit(self):
        # print(self.size())
        self.close()

    def start_thread(self):
        self.__enable_buttons(False)
        input_selection = self.input_address_box.selection
        self.app_thread.input_selection = input_selection
        self.app_thread.output_selection = self.output_address_box.selection
        self.progress_bar.setMaximum(len(input_selection))
        # print(self.app_thread.input_selection, self.app_thread.output_selection)
        self.app_thread.start()

    def __enable_buttons(self, is_enable):
        self.convert_button.setEnabled(is_enable)
        self.exit_button.setEnabled(is_enable)
        self.input_address_box.button_primary.setEnabled(is_enable)
        self.input_address_box.button_secondary.setEnabled(is_enable)
        self.output_address_box.button_primary.setEnabled(is_enable)

    def validate_selection(self, is_valid, is_input):
        if is_input:
            self.valid_input = is_valid
        else:
            self.valid_output = is_valid
        if self.valid_input and self.valid_output:
            self.convert_button.setEnabled(True)
        else:
            self.convert_button.setEnabled(False)
