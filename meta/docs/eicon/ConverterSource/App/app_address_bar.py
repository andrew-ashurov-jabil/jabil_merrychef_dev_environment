from PySide2 import QtWidgets, QtCore
from app_constants import Constants
from os import path
import os


class AppAddressBarOutput(QtWidgets.QGroupBox):
    def __init__(self, main_app, box_label, def_address_text):
        super().__init__()
        self.setAlignment(QtCore.Qt.AlignHCenter)
        self.selection = ""
        self.app_main = main_app
        self.setTitle(box_label)
        # init all used widgets
        self.main_layout = QtWidgets.QHBoxLayout()
        self.label = QtWidgets.QLabel(def_address_text)
        self.button_primary = QtWidgets.QPushButton(Constants.str_button_browse_folders)
        # self.radio = QtWidgets.QRadioButton()
        self.setLayout(self.main_layout)
        self.main_layout.addWidget(self.label)
        self.main_layout.addWidget(self.button_primary)
        self.button_primary.clicked.connect(self.browse_folder)
        self.button_primary.setSizePolicy(QtWidgets.QSizePolicy.Maximum, QtWidgets.QSizePolicy.Maximum)
        self.setSizePolicy(QtWidgets.QSizePolicy.Minimum, QtWidgets.QSizePolicy.Maximum)

    @QtCore.Slot()
    def browse_folder(self):
        fdialog = Constants.str_output_window_title
        out = QtWidgets.QFileDialog.getExistingDirectory(self, fdialog)
        if not out:
            self.display_no_slection()
        else:
            self.display_output_info(out)

    def display_output_info(self, out):
        self.label.setText(Constants.str_folder_label_format.format(out))
        self.selection = out
        self.app_main.validate_selection(True, False)

    def display_no_slection(self):
        out = Constants.str_nothing_selected
        self.label.setText(Constants.str_folder_label_format.format(out))
        self.app_main.validate_selection(False, False)


class AppAddressBarInput(QtWidgets.QGroupBox):
    def __init__(self, main_app, box_label, def_address_text):
        super().__init__()
        self.setAlignment(QtCore.Qt.AlignHCenter)
        self.selection = []
        self.app_main = main_app
        self.setTitle(box_label)
        # init all used widgets
        self.main_layout = QtWidgets.QHBoxLayout()
        self.label = QtWidgets.QLabel(def_address_text)
        # self.label.setReadOnly(True)
        self.button_primary = QtWidgets.QPushButton(Constants.str_button_browse_folders)
        self.button_secondary = QtWidgets.QPushButton(Constants.str_button_browse_files)
        # self.radio = QtWidgets.QRadioButton()
        self.setLayout(self.main_layout)
        self.main_layout.addWidget(self.label)
        self.main_layout.addWidget(self.button_primary)
        self.main_layout.addWidget(self.button_secondary)
        self.button_primary.clicked.connect(self.browse_folder)
        self.button_secondary.clicked.connect(self.browse_files)
        self.button_primary.setSizePolicy(QtWidgets.QSizePolicy.Maximum, QtWidgets.QSizePolicy.Maximum)
        self.button_secondary.setSizePolicy(QtWidgets.QSizePolicy.Maximum, QtWidgets.QSizePolicy.Maximum)
        self.setSizePolicy(QtWidgets.QSizePolicy.Minimum, QtWidgets.QSizePolicy.Maximum)

    @QtCore.Slot()
    def browse_folder(self):
        fdialog = Constants.str_input_window_title
        out = QtWidgets.QFileDialog.getExistingDirectory(self, fdialog)
        if not out:
            self.display_no_slection()
        else:
            out = AppAddressBarInput.scan_for_cbr(out)
            if not out:
                self.display_no_slection()
            else:
                self.display_input_info(out)

    @staticmethod
    def scan_for_cbr(folder):
        files = os.listdir(folder)
        cbr_files_list = []
        for i in files:
            if not (i.endswith(".cbr") or i.endswith(".CBR")):
                continue
            file_path = "{}/{}".format(folder, i)
            if not os.path.isfile(file_path):
                continue
            cbr_files_list.append(file_path)
        return cbr_files_list

    def display_input_info(self, out):
        self.label.setText(Constants.str_input_label_format.format(len(out), path.dirname(out[0])))
        self.selection = out
        self.app_main.validate_selection(True, True)

    def display_no_slection(self):
        out = Constants.str_nothing_selected
        self.label.setText(Constants.str_folder_label_format.format(out))
        self.app_main.validate_selection(False, True)

    @QtCore.Slot()
    def browse_files(self):
        out = QtWidgets.QFileDialog.getOpenFileNames(self, Constants.str_input_window_title,
                                                     filter=Constants.str_input_filters)[0]
        # print("this is there:'{}'".format(out))
        if not out:
            self.display_no_slection()
        else:
            self.display_input_info(out)
