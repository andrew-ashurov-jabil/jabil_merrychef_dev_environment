import os
from con_writer import Writer
# from con_extractor import Extractor
from app_constants import Constants


def main_converter(cbr, output_path):
    if Constants.bool_debug:
        writer = Writer(cbr, output_path + "/")
        writer.output_menu_file()
        return True
    else:
        # noinspection PyBroadException
        try:
            # print(cbr)
            writer = Writer(cbr, output_path + "/")
            # return True
            return writer.output_menu_file()
        except Exception:
            return False


def debug_info(cbr, output_path):
    writer = Writer(cbr, output_path + "/")
    writer.output_menu_file()
    # ext = Extractor(cbr, output_path)
    # ext.debug_info()


if __name__ == "__main__":
    # test_input_folder = r"C:\Users\cc102120\Documents\Projects\Extractor\old\test\\"
    test_input_folder = r"C:\Users\cc102120\Documents\Projects\Extractor\old\converted\\"
    # test_input_folder = "C:\\Users\\cc102120\\Documents\\Projects\\Extractor\\old\\fromKiru\\"
    test_ouput_folder = r"C:\Users\cc102120\Documents\Projects\PythonStuff\menu_creator\testing\\"
    for file_name in os.listdir(test_input_folder):
        if not (file_name.endswith(".cbr") or file_name.endswith(".CBR")):
            continue
        cbr_file = test_input_folder + file_name
        debug_info(cbr_file, test_ouput_folder)

# old main()
# # paste("run example:")
#     # paste("start.py [.cbr file address] [custom.json file]")
#     # paste("or")
#     # paste("start.py path/to/cbr/eikon.cbr output/path/")
#     # paste("unzip the menu file and leave the contents as it is")
#     # paste("don't run the program twice, as it will append the CBR contents twice")
#     # paste("eikon to ConneX menu converter")
#     # cbr_file_addr = input("Enter cbr. address: ")
#     # output_folder = input("Enter output folder: ")
#     # cbr_file_addr = r"C:\Users\cc102120\Documents\Projects\Extractor\old\fromBen"
#     # output_folder = r"C:\Users\cc102120\Documents\Projects\Extractor\test"
#     # pendrive = r"D:\welbilt\menu"
#     # if os.path.isdir(pendrive):
#     #     output_folder = pendrive
#
#
# def debug():
#     cbr_file_addr = r"C:\Users\cc102120\Documents\Projects\Extractor\old\fromBen"
#     output_folder = r"C:\Users\cc102120\Documents\Projects\Extractor\test"
#     pendrive = r"D:\welbilt\menu"
#     if os.path.isdir(pendrive):
#         output_folder = pendrive
#     generate_for(cbr_file_addr, output_folder)
#
#
# def check_path(addrs):
#     if not os.path.isdir(addrs):
#         paste("error, check output path")
#         return ""
#     if not addrs.endswith("/") or addrs.endswith("\\"):
#         addrs += os.path.sep
#     paste(addrs)
#     return addrs
