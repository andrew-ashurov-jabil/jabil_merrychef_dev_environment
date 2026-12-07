class Constants:
    str_button_browse_files = "Browse File(s)"
    str_button_browse_folders = "Browse Folder"
    str_input_window_title = "Browse Input File(s)/Folder"
    str_output_window_title = "Browse Output Folder"
    str_input_filters = "eikon menu (*.cbr, *.CBR)"
    str_input_label_format = '"{1}" [{0} file(s)]'
    str_folder_label_format = '"{0}"'
    str_input_box_title = "Input Location"
    str_output_box_title = "Output Location"
    str_nothing_selected = "*nothing is selected*"
    str_button_convert = "Convert"
    str_button_exit = "Exit"
    str_progress_box_title = "Output/Progress"
    str_msg_success = "All files Converted successfully"
    str_msg_error = "Error, please contact Welbilt Support"
    str_main_window_title = "Eikon to Connex Menu Converter"
    str_output_log_txt = ":Output"
    bool_debug = False
    bool_test = False


def paste(to_paste="\n", end="\n"):
    if Constants.bool_debug:
        print(to_paste, end=end)
