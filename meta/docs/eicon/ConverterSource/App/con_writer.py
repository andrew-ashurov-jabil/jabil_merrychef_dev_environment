from con_extractor import Extractor
import os
import shutil
from datetime import datetime as dt
from uuid import uuid4
from zipfile import ZipFile
import json
from app_constants import paste, Constants


class Writer:
    def __init__(self, cbr_path, output_path):
        self.extractor = Extractor(cbr_path, output_path)
        # set zip filename from the cbr file name
        self.zip_file_name = Writer.get_zip_file_name(cbr_path)
        # paste(self.zip_file_name)
        self.extractor.parse_values()
        self.cbr_recipes = []
        self.cbr_menus = []
        self.press_n_go = []
        self.json_ids = []
        self.output_folder = output_path
        self.json_file_name_custom = "custom.json"
        self.json_file_name_manifest = "manifest.json"
        self.json_file_name_settings = "settings.json"
        # paste(self.json_path)

    @staticmethod
    def get_zip_file_name(cbr_path):
        return os.path.split(cbr_path)[1].replace(" ", "_").replace(".", "_") + \
               dt.today().strftime("_%m_%d_%H_%M_%S") + ".zip"

    @staticmethod
    def get_time(st_time):
        seconds = st_time % 60
        minutes = (st_time - seconds) // 60
        return "PT{:02d}M{:02d}S".format(int(minutes), seconds)

    def get_stages(self, index):
        stages = []
        for stage in self.extractor.recipes[index][1]:
            st_temp = stage[0]
            st_time = stage[1]
            st_micro = stage[2]
            st_fan = stage[3]
            st_instruct = stage[4]
            stage = {"actions": self.get_action(st_fan=st_fan,
                                                st_micro=st_micro,
                                                st_tmep=st_temp,
                                                st_instruct=st_instruct),
                     "duration": Writer.get_time(st_time),
                     # remove the below line
                     "time_in_sec": st_time
                     }
            stages.append(stage)
        return stages

    def get_action(self, st_fan, st_micro, st_instruct, st_tmep):
        return {"fan": st_fan,
                "microwave": st_micro,
                "prompt": {"message": self.get_text_block(st_instruct)},
                "set_point": self.get_point(st_tmep)}

    def get_point(self, st_tmp):
        tmp_units = self.get_temp_unit_str()
        return {"units": tmp_units, "value": st_tmp}

    @staticmethod
    def get_date():
        return dt.today().strftime("%Y-%m-%dT%H:%M:%S")

    def get_image_name(self, index):
        return self.extractor.recipes[index][2]

    # old implementation
    def get_name(self, index):
        return {"en_GB": self.extractor.recipes[index][0][0]}

    def get_recipe(self, index):
        recipe = {"edit_date": Writer.get_date(),
                  "id": self.get_uuid(),
                  "image": self.get_image_name(index),
                  "name": self.get_text_block(self.extractor.recipes[index][0]),
                  "ordered_steps": self.get_stages(index),
                  "settings": {
                      "portion": 1,
                      "state": "ambient",
                      "weight": 50}
                  }
        return recipe

    def make_recipes_list(self):
        for i in range(len(self.extractor.recipes)):
            self.cbr_recipes.append(self.get_recipe(i))

    def get_uuid(self):
        tmp = str(uuid4())
        if tmp not in self.json_ids:
            return tmp
        else:
            paste("got a duplicate of an ID, regentrating it")
            return self.get_uuid()

    def make_press_n_go(self):
        for i in self.get_category(0)["recipe_items"]:
            self.press_n_go.append(i)

    def make_menus_list(self):
        self.make_press_n_go()
        for cat_num in range(2, len(self.extractor.groups)):
            self.cbr_menus.append(self.get_category(cat_num))

    def get_category(self, index):
        category = dict()
        category["edit_date"] = self.get_date()
        category["start_data"] = "Thu Jan 1 00:00:00 1970"
        category["end_date"] = "Thu Jan 1 00:00:00 1970"
        category["id"] = self.get_uuid()
        category["menu_items"] = []
        category["menu_level"] = "top"
        # paste(self.extractor.categories[index][1][0])
        category["image"] = self.extractor.categories[index][1]
        # old implementation
        # category["name"] = {"en_GB": self.extractor.categories[index][0][0]}
        category["name"] = self.get_text_block(self.extractor.categories[index][0])
        category["recipe_items"] = self.get_recipes_in_menu(index)
        return category

    def get_recipes_in_menu(self, cat_index):
        tmp_recpies_ids = []
        for recipe_index in self.extractor.groups[cat_index]:
            tmp_recpies_ids.append(self.cbr_recipes[recipe_index].get("id"))
            # paste(self.cbr_recipes[recipe_index]["id"])
        return tmp_recpies_ids

    def get_used_uuids(self, connex_file):
        self.json_ids.append(connex_file["id"])
        for i in connex_file["menus"]:
            self.json_ids.append(i["id"])
        for i in connex_file["recipes"]:
            self.json_ids.append(i["id"])

    def output_menu_file(self):
        if not self.extractor.done_reading:
            return False
        self.make_mainfest_file()
        self.make_settings_file()
        self.make_custom_file()
        self.add_sound_files()
        self.zip_contents()
        return True

    def add_sound_files(self):
        # print(self.output_folder)
        # audio path of the output resources folder
        dst_audio_folder = self.output_folder + Extractor.to_audio_addr
        # make that folder
        os.mkdir(dst_audio_folder)
        def_audio_folder = "../Audio" if Constants.bool_test else "Audio"
        for i in os.listdir(def_audio_folder):
            src_audio_file = os.path.join(def_audio_folder, i)
            # print(src_audio_file, os.path.isfile(src_audio_file))
            # move from source to destination
            shutil.copy(src_audio_file, dst_audio_folder)

    def make_custom_file(self):
        # cbr_recipes in json format
        self.make_recipes_list()
        self.make_menus_list()
        connex_menu = {
            "PressAndGoItems": self.press_n_go,
            "author": "",
            "edit_date": self.get_date(),
            "email": "",
            "id": self.get_uuid(),
            "name": self.extractor.get_cbr_name(),
            "version": "1.0.0",
            "recipes": self.cbr_recipes,
            "menus": self.cbr_menus
        }
        # paste(json.dumps(connex_menu, indent=4))
        json_path = self.output_folder + self.json_file_name_custom
        Writer.write_json_file(connex_menu, json_path)

    def append_to_json(self):
        # read connex json file to avoid uuid conflict
        json_path = self.output_folder + self.json_file_name_custom
        connex_menu = Writer.read_json_file(json_path)
        # cbr_recipes in json format
        self.get_used_uuids(connex_menu)
        self.make_recipes_list()
        self.make_menus_list()
        connex_menu = self.change_other_fields(connex_menu)
        connex_menu["recipes"] += self.cbr_recipes
        connex_menu["menus"] += self.cbr_menus
        # connex_menu["recipes"] = self.cbr_recipes
        # connex_menu["menus"] = self.cbr_menus
        paste(json.dumps(connex_menu, indent=4))
        Writer.write_json_file(connex_menu, json_path)

    def change_other_fields(self, json_menu):
        json_menu["edit_date"] = self.get_date()
        json_menu["id"] = self.get_uuid()
        return json_menu

    def make_mainfest_file(self):
        manifest_file = {
            "description": "Merrychef manifest file",
            "edit_date": self.get_date(),
            "author": {
                "name": "",
                "email": ""
            },
            "available_components": {
                "menus": [
                    {
                        "source": self.json_file_name_custom
                    }
                ],
                "resources": {
                    "images": "Resources/Images/",
                    # adding the default sound info
                    "audio": "Resources/Audio/"
                },
                "settings": [
                    {
                        "source": "settings.json"
                    }
                ]
            },
        }
        manifest_path = self.output_folder + self.json_file_name_manifest
        Writer.write_json_file(manifest_file, manifest_path)

    def generate(self):
        # self.append_to_json()
        self.output_menu_file()

    def get_text_block(self, text_list):
        temp_dict = {}
        for i in range(len(self.extractor.language_codes)):
            temp_dict[self.extractor.language_codes[i]] = text_list[i]
        return temp_dict

    @staticmethod
    def read_json_file(file_path):
        file = open(file_path, 'r')
        data = file.read()
        file.close()
        return json.loads(data)

    @staticmethod
    def write_json_file(json_data, file_path):
        file = open(file_path, 'w')
        print(json.dumps(json_data, indent=4), file=file)
        file.close()
        return

    def get_working_mode(self):
        return self.extractor.mode

    def make_settings_file(self):
        settings_file = {
            "all_recipes_enabled": "true",
            "audio_volume": 50,
            "author": "",
            "clean_ice_enabled": "false",
            "clean_protector_enabled": "false",
            "clean_signoff_enabled": "false",
            "date_format": "dd/mm/yyyy hh:mm 12h",
            "edit_date": self.get_date(),
            "email": "",
            "favorites_enabled": "true",
            "global_preheat_band": 50,
            "id": self.get_uuid(),
            "locked": "false",
            "mode": self.extractor.mode,
            "preheat_list": self.get_pre_heat_list(),
            "screen_saver": {
                "enabled": "true" if self.extractor.screensaver else "false",
                "picture": self.extractor.screensaver,
                "time": 1,
                "type": "Bounce"
            },
            "languages": {
                # this needs more work
                "default": self.extractor.language_codes[self.extractor.default_laguage_id]
            },
            "energy_save": "false",
            # enable the below line after a deciding what the fix should be
            # also enable or disable the sound info in the manifest file
            "sounds": {
                "door_open": "Resources/Audio/doorOpenTone.wav",
                "end_of_cycle": "Resources/Audio/endOfCookTone.wav",
                "error": "Resources/Audio/errorTone.wav",
                "pad_press": "Resources/Audio/screenTouchTone.wav"
            },
            # "sounds": {
            #     "door_open": "",
            #     "end_of_cycle": "",
            #     "error": "",
            #     "pad_press": ""
            # },
            "sound_keypress": "false",
            "units": self.get_temp_unit_str(),
            "version": "1.0.0",
            "visual_warning_enabled": "false"
        }
        settings_path = self.output_folder + self.json_file_name_settings
        Writer.write_json_file(settings_file, settings_path)

    def get_temp_unit_str(self):
        if self.extractor.unit_is_f:
            return "degF"
        else:
            return "degC"

    def get_pre_heat_list(self):
        pre_heat_list = []
        for temp, labels in self.extractor.pre_heat_values:
            tmp_dict = {"name": self.get_text_block(labels), "set_point": self.get_point(temp)}
            # paste(tmp_dict)
            pre_heat_list.append(tmp_dict)
        # paste(pre_heat_list)
        return pre_heat_list

    def zip_contents(self):
        current_dir = os.getcwd()
        # change current directory to this path and reveret back after zipping
        os.chdir(self.output_folder)
        zip_var = ZipFile(self.zip_file_name, "w")
        Writer.write_and_remove(zip_var, self.json_file_name_settings)
        Writer.write_and_remove(zip_var, self.json_file_name_custom)
        Writer.write_and_remove(zip_var, self.json_file_name_manifest)
        for i in os.walk(Extractor.to_resources):
            root_name, dir_list, file_list = i
            paste(i)
            for file in file_list:
                file_path = os.path.join(root_name, file)
                paste(file_path)
                Writer.write_and_remove(zip_var, file_path)
        # zip_var.write("Resources//Audio//")
        zip_var.close()
        os.removedirs(Extractor.to_images_addr[1:])
        os.removedirs(Extractor.to_audio_addr[1:])
        # os.removedirs(Extractor.to_resources)
        # reverting to the old working directory
        os.chdir(current_dir)

    @staticmethod
    def write_and_remove(zip_var, path):
        paste("this is getting added {}".format(path))
        zip_var.write(path)
        os.remove(path)

    # def get_eng_block(self, text_list):
    #     temp_dict = {}
    #     for i in range(len(self.extractor.languages)):
    #         temp_dict["eng_US"] = text_list[i]
    #     return temp_dict
