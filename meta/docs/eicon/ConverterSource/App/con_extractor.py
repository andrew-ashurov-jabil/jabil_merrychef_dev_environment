import os
import numpy as np
import cv2 as cv
from app_constants import paste


class Extractor:
    block_keys = ["Config",
                  "MenuCount",
                  "RecipeOrder",
                  "Recipes",
                  "Categories",
                  "Groups",
                  "UserIcons",
                  "AppIcons",
                  "Parameter",
                  "AppStrings",
                  "ScreenSaverIcon"]
    image_name_format = "OldImage{:03d}.png"
    # change the stings if you need a different path stucture
    to_images_addr = "/Resources/Images/"
    to_audio_addr = "/Resources/Audio/"
    to_resources = "Resources/"
    screensaver_file_name = "screensaver.jpg"
    product_id_name = [
        "MERRYCHEF_PRODUCT_E4 = 0",
        "MERRYCHEF_PRODUCT_E5",
        "MERRYCHEF_PRODUCT_E3",
        "MERRYCHEF_PRODUCT_SERVICE",
        "MERRYCHEF_PRODUCT_E2",
        "MERRYCHEF_PRODUCT_E6",
        "MERRYCHEF_PRODUCT_E8",
        "MERRYCHEF_PRODUCT_E4S",
        "MERRYCHEF_PRODUCT_LITE",
        "MERRYCHEF_PRODUCT_E2S",
        "MERRYCHEF_PRODUCT_E2SINV",
        "MERRYCHEF_PRODUCT_E2SSTAR",
        "MERRYCHEF_PRODUCT_E1S",
        "MERRYCHEF_PRODUCT_E3STAR",
        "MERRYCHEF_PRODUCT_E4STAR",
        "MERRYCHEF_PRODUCT_E4SSSTAR",
        "MERRYCHEF_PRODUCT_E5STAR"]
    language_id_name = [
        "en_GB",  # LID_ENGLISH,
        "es_es",  # LID_SPANISH,
        "pt_pt",  # LID_PORTUGUESE,
        "en_US",  # LID_FRENCH,
        "de_de",  # LID_GERMAN,
        "nl_nl",  # LID_DUTCH,
        "da_dk",  # LID_DANISH,
        "it_it",  # LID_ITALIAN,
        "ru_ru",  # LID_RUSSIAN,
        "pl_pl",  # LID_POLISH,
        "fi_fi",  # LID_FINNISH,
        "sv_se",  # LID_SWEDISH,
        "no_no",  # LID_NORWEGIAN, # if not "no", it could be "nn" or "nb"
        "ar",  # LID_ARABIC,
        "th_th",  # LID_THAI
        "ko_kr",  # LID_KOREAN
        "ja",  # LID_JAPANESE
        "zh_sim"   # LID_CHINESE,
    ]
    oven_use_modes = ["fs", "qsr"]
    # language_id = [
    #     "en_GB",  # LID_ENGLISH,
    #     "es",  # LID_SPANISH,
    #     "pt",  # LID_PORTUGUESE,
    #     "fr",  # LID_FRENCH,
    #     "de",  # LID_GERMAN,
    #     "nl",  # LID_DUTCH,
    #     "da",  # LID_DANISH,
    #     "it",  # LID_ITALIAN,
    #     "ru",  # LID_RUSSIAN,
    #     "pl",  # LID_POLISH,
    #     "fi",  # LID_FINNISH,
    #     "sv",  # LID_SWEDISH,
    #     "no",  # LID_NORWEGIAN, # if not "no", it could be "nn" or "nb"
    #     "ar",  # LID_ARABIC,
    #     "th",  # LID_THAI
    #     "ko",  # LID_KOREAN
    #     "ja",  # LID_JAPANESE
    #     "zh"  # LID_CHINESE,
    # ]

    def get_recipe_size(self):
        # 1470 size of new recipe struct
        # -24 to get to old recipe
        # +2 to add crc bytes
        size_of_recipe = 1470 + 2
        if self.product_id in [4]:
            return size_of_recipe
        else:
            return size_of_recipe - 24
        # other implementation as 1024 max recipes can be present
        # int((self.block_addrs["Categories"] - self.block_addrs["Recipes"]) / 1024)

    # can read four bytes data in big endian
    def read_address(self, address):
        return self.to_num_big(address, 4)

    def __init__(self, cbr_addr, output_dir):
        self.cbr_addrs = cbr_addr
        self.block_addrs = {}
        file = open(cbr_addr, 'rb')
        self.cbr_bytes = file.read()
        file.close()
        self.read_addrs_block()
        self.images_path = ""
        self.set_paths(output_dir)
        self.num_icons = 0
        self.num_categories = 0
        self.num_recipes = 0
        self.product_id = 0
        self.num_parameters = 0
        self.parameters = {}
        self.language_codes = []
        self.default_laguage_id = 0
        # self.languages = ["en_GB"]
        self.unit_is_f = False
        self.size_of_group = 0
        self.read_file()
        self.read_menu_counts()
        self.pre_heat_values = []
        self.pre_heats_needed = []
        self.recipes = []
        self.categories = []
        self.groups = []
        self.screensaver = ""
        # default is fullserve mode
        self.mode = Extractor.oven_use_modes[0]
        self.done_reading = False
        # max 64 recipes in each group
        # max 8 for starbucks
        # + 1 for crc for each category

    def read_addrs_block(self):
        # chosen by looking into the CBR
        ext_header_addr = 70
        bytes_for_addr = 4
        for i in range(len(Extractor.block_keys)):
            self.block_addrs[Extractor.block_keys[i]] = self.read_address(i * bytes_for_addr + ext_header_addr)

    def set_paths(self, output_dir):
        # ignore the first slash
        self.images_path = output_dir + Extractor.to_images_addr[1:]
        if not os.path.isdir(self.images_path):
            os.makedirs(self.images_path)
        # paste(test_path)

    def read_menu_counts(self):
        addrs_num_of_icons = self.block_addrs["MenuCount"]
        addrs_num_of_categories = addrs_num_of_icons + 2
        addrs_num_of_recipes = addrs_num_of_categories + 2
        # self.paste_block(self.block_addrs["MenuCount"], self.block_addrs["MenuCount"] + 10, "num")
        self.num_icons = self.read_short(addrs_num_of_icons)
        self.num_categories = self.read_byte(addrs_num_of_categories)
        self.num_recipes = self.read_short(addrs_num_of_recipes)
        # self.num_categories = self.cbr_bytes[self.block_addrs["MenuCount"] + 2]
        # + self.cbr_bytes[self.block_addrs["MenuCount"] + 2 + 1] * 256
        # if the struct is packed then below should be + 3
        paste("recipes: {}\ncategories: {}\nicons: {}".format(self.num_recipes, self.num_categories, self.num_icons))

    def read_byte(self, addrs):
        return self.to_num_big(addrs, 1)

    def read_short(self, addrs):
        return self.to_num_big(addrs, 2)

    def read_file(self):
        # reads the file and gets all the required address
        addrs_serial_number = 16
        len_serial_number = 20
        addrs_year = 12
        addrs_month = addrs_year + 2
        addrs_day = addrs_month + 1
        addrs_product_id = 8
        paste("number of bytes in file: {}".format(len(self.cbr_bytes)))
        paste("year: {}, month: {}, day: {}".format(self.read_short(addrs_year),
                                                    self.read_byte(addrs_month),
                                                    self.read_byte(addrs_day)))
        paste("serial:'{}'".format(self.read_string(addrs_serial_number, len_serial_number)))
        self.product_id = self.read_short(addrs_product_id)
        paste("product ID: {}".format(Extractor.product_id_name[self.product_id]))
        self.read_parameters()
        self.read_required_parameters()
        # self.paste_addrs()
        # Extractor.paste_addrs(addr_of_structs)

    def get_cbr_name(self):
        return os.path.split(self.cbr_addrs)[1]

    def read_required_parameters(self):
        # read the language parameter to know which decoder should be used
        self.read_languages()
        self.set_group_size()
        self.read_def_units()

    def read_def_units(self):
        self.unit_is_f = int.from_bytes(self.get_paramter(str(20)), "big") == 1

    def set_group_size(self):
        # self.size_of_group = (8 + 1) * 2
        # self.size_of_group = (64 + 1) * 2
        if self.is_starbucks():
            self.size_of_group = (8 + 1) * 2
        else:
            self.size_of_group = (64 + 1) * 2

    def paste_addrs(self):
        for i in Extractor.block_keys:
            paste("{0}:{1}".format(i, self.block_addrs[i]))
        return

    def read_recipes(self):
        paste("reading recipes...")
        start_addr = self.block_addrs['RecipeOrder']
        size_of_index = 2
        end_addr = self.block_addrs['RecipeOrder'] + size_of_index * self.num_recipes
        # self.paste_block(start_addr, end_addr, "num")
        for recipe_order in range(start_addr, end_addr, size_of_index):
            recipe_index = self.read_short(recipe_order)
            # paste(recipe_index)
            recipe = self.get_recipe(recipe_index)
            paste(recipe)
            self.recipes.append(recipe)
        paste("reading recipes completed")

    def get_recipe(self, recipe_index):
        addr_of_recipes = self.block_addrs["Recipes"]
        # 1470 size of new recipe struct
        # +2 to add crc bytes
        size_of_recipe = self.get_recipe_size()
        # if self.product_id == Extractor.product_id_name.index("MERRYCHEF_PRODUCT_E2"):
        #     # -24 for non e2 products
        #     size_of_recipe -= 24
        # change to 4 for all four languages
        # Name char[20 + 1 + 1]
        size_of_recipe_name = 22
        # recipe var contains the address of recipe_index struct
        recipe = addr_of_recipes + size_of_recipe * recipe_index
        # self.paste_block(recipe, recipe + size_of_recipe, "num")
        # char IconIndex, so add 1 to offset
        recipe_icon = self.read_byte(recipe)
        recipe_icon_addr = Extractor.to_images_addr + Extractor.image_name_format.format(recipe_icon)
        recipe_names_addr = recipe + 1
        recipe_names = self.read_string_block(recipe_names_addr, size_of_recipe_name)
        num_of_stages_offset = 89
        num_of_stages = self.read_byte(recipe + num_of_stages_offset)
        stages_addr_offset = 90
        stages_addr = recipe + stages_addr_offset
        stages = self.read_recipe_stage(stages_addr, num_of_stages)
        return recipe_names, stages, recipe_icon_addr

    def read_categories(self):
        paste("reading categories...")
        cat_addr = self.block_addrs["Categories"]
        # image index + 1
        # names of the categories + 4 * 22
        size_of_cat_name = 22
        # +1 for byte index
        # +88 for 4 * 22 for char names
        # +2 for word crc
        size_of_cat = 1 + 88 + 2
        categoris_list = []
        for category in range(cat_addr, cat_addr + self.num_categories * size_of_cat, size_of_cat):
            category_icon = self.read_byte(category)
            category_icon_addr = Extractor.to_images_addr + Extractor.image_name_format.format(category_icon)
            category_name = self.read_string_block(category + 1, size_of_cat_name)
            # paste(">", tmp[0], category_icon_addr)
            self.categories.append((category_name, category_icon_addr))
            categoris_list.append((category_name, category_icon_addr))
        paste("reading categories completed")
        return

    def read_groups(self):
        groups_addr = self.block_addrs["Groups"]
        # max 64 recipes in each group
        # max 8 for starbucks
        # + 1 for crc for each category
        # size_of_group = (8 + 1) * 2
        count = 0
        # self.paste_block(groups_addr, groups_addr + 2500)
        for group in range(groups_addr, groups_addr + self.num_categories * self.size_of_group, self.size_of_group):
            recipes_in_group = self.read_short(group)
            # paste('group:[{1}]\n"{0} {2}" '.format(self.categories[count][0][0].encode(),
            #                                        recipes_in_group,
            #                                        self.categories[count][1]))
            self.groups.append([])
            # self.paste_block(group, group + size_of_group, "num")
            size_of_recipe = 2
            recipes_addr = group + 2
            count += 1
            for recipe in range(recipes_addr, recipes_addr + recipes_in_group * size_of_recipe, size_of_recipe):
                # tmp_recipes = self.cbr_bytes[recipe] * 256 + self.cbr_bytes[recipe + 1]
                tmp_recipes = self.read_short(recipe)
                self.groups[-1].append(tmp_recipes)
                # paste('recipe:\n"{}\n{}" '.format(self.recipes[tmp_recipes][0][0].encode(),
                #                                   self.recipes[tmp_recipes][1:]))
                # paste(self.recipes[tmp_recipes][0][0])
                # self.paste_recipe(tmp_recipes)
            # paste()
        for i in self.groups:
            paste(i)
        return

    def read_recipe_stage(self, recipe_stage_addr, num_of_stages):
        # size calculated from struct
        size_of_stage = 226
        # below an exception
        if Extractor.product_id_name.index("MERRYCHEF_PRODUCT_E2") == self.product_id:
            size_of_stage += 4
        # 50 + 4 + 1 from struct
        size_of_stage_instructs = 55
        stages = []
        for stage in range(recipe_stage_addr, recipe_stage_addr + num_of_stages * size_of_stage, size_of_stage):
            stage_tmp_addr = stage
            temp_in_f = int(self.read_short(stage_tmp_addr) / 10)
            stage_temp = self.modify_temp(temp_in_f)
            if stage_temp not in self.pre_heats_needed:
                self.pre_heats_needed.append(stage_temp)
            # offset by 2
            stage_time_addr = stage + 2
            stage_time = self.read_short(stage_time_addr)
            # offset by 2 + 2
            stage_micro_addr = stage + 4
            stage_micro = self.read_byte(stage_micro_addr)
            # offset by 2 + 2 + 1
            stage_fan_addr = stage + 5
            stage_fan = self.read_byte(stage_fan_addr)
            # offset by 2 + 2 + 1 + 1
            stage_instructs_addr = stage + 6
            stage_instructs = self.read_string_block(stage_instructs_addr,
                                                     size_of_stage_instructs)
            # paste("temp:{}, time:{}, micro:{}, fan:{}".format(stage_temp, stage_time, stage_micro, stage_fan))
            # paste("stage instructs:", stage_instructs)
            tmp_stage = (stage_temp, stage_time, stage_micro, stage_fan, stage_instructs)
            stages.append(tmp_stage)
        # paste(stages)
        return stages

    @staticmethod
    def convert_temp_to_c(temp_c):
        return ((temp_c - 32) * 5) // 9

    def modify_temp(self, temp_in_f):
        if self.unit_is_f:
            return temp_in_f
        else:
            return Extractor.convert_temp_to_c(temp_in_f)

    def validate_recipe(self, recipe):
        recipe_names, recipe_stages, recipe_icon_adrs = recipe
        result = True
        result &= Extractor.validate_names(recipe_names)
        result &= self.validate_stages(recipe_stages)
        return result

    def validate_recipes(self):
        for recipe in self.recipes:
            if not self.validate_recipe(recipe):
                paste("error in recipe: {}".format(recipe))
        paste("done validating recipes")

    def validate_categories(self):
        for category in self.categories:
            if not Extractor.validate_category(category):
                paste("error in category: {}".format(category))
        paste("done validating categories")

    @staticmethod
    def validate_category(category):
        category_names, category_icon_adrs = category
        return Extractor.validate_names(category_names)

    def validate_stages(self, stages):
        result = True
        for stage in stages:
            result &= self.validate_stage(stage)
        return result

    def validate_stage(self, stage_values):
        stage_temp, stage_time, stage_micro, stage_fan, stage_instructs = stage_values
        result = True
        if self.unit_is_f:
            result &= (212 <= stage_temp <= 527)
        else:
            result &= (100 <= stage_temp <= 275)
        result &= (0 < stage_time <= 1800)
        result &= (0 <= stage_micro <= 100)
        result &= (10 <= stage_fan <= 100)
        result &= Extractor.validate_names(stage_instructs)
        return result

    @staticmethod
    def validate_name(text):
        if "\x00" in text:
            paste("warning a null character was found: {}".format(text))
            return False
        return True

    def is_starbucks(self):
        # all the below should be starbucks devices
        starbucks_devices = [11, 13, 14, 15, 16]
        return self.product_id in starbucks_devices

    @staticmethod
    def validate_names(multiple_texts):
        result = True
        for text in multiple_texts:
            result &= Extractor.validate_name(text)
        return result

    def read_string_block(self, string_addr, len_of_strings):
        tmp = []
        for i in range(len(self.language_codes)):
            decoder = Extractor.get_decoder(self.language_codes[i])
            tmp.append(self.read_string(string_addr + i * len_of_strings, len_of_strings, decoder))
        return tmp

    @staticmethod
    def get_decoder(lang):
        lang_index = Extractor.language_id_name.index(lang)
        if lang_index in [0, 1, 2, 3, 4, 5, 6, 7, 10, 11, 12]:
            return "cp1252"
        elif lang_index == 8:
            return "cp1251"
        elif lang_index == 9:
            return "cp1250"
        elif lang_index == 13:
            return "cp1256"
        else:
            return "utf-8"

    def read_string(self, string_addr, max_str_len, decoder="utf-8"):
        # paste(self.cbr_bytes[string_addr: string_addr + max_str_len].decode())
        count = 0
        for i in range(string_addr, string_addr + max_str_len):
            if self.cbr_bytes[i] == 0:
                break
            count += 1
        tmp = self.cbr_bytes[string_addr:string_addr + count].decode(decoder)
        # tmp += chr(self.cbr_bytes[i])
        # paste(tmp.strip(chr(0)))
        # paste(tmp)
        # tmp = "MY STRING"
        new_tmp = tmp.replace("\n", " ").strip()
        # if tmp:
        #     print("old>", tmp)
        #     print("new>", new_tmp)
        return new_tmp

    def to_num_big(self, p_index, n_bytes):
        # count = 0
        # for fi in range(n_bytes):
        #     count *= 256
        #     count += self.cbr_bytes[p_index + fi]
        new_count = int.from_bytes(self.cbr_bytes[p_index:p_index + n_bytes], "big")
        return new_count

    @staticmethod
    def to_char(single_byte):
        if ord('A') <= single_byte <= ord('Z') or \
                ord('a') <= single_byte <= ord('z') or \
                ord('0') <= single_byte <= ord('1'):
            return chr(single_byte)
        elif single_byte == 0:
            return "."
        elif single_byte == 255:
            return "-"
        else:
            return "*"

    def paste_block(self, start_index, end_index, req_format):
        sep1 = 16
        # sep2 = 10
        for fi in range(start_index, end_index):
            if (fi - start_index) % sep1 == 0:
                paste()
            # if (fi - start_index) % sep2 == 0:
            #     paste()
            if req_format == "num":
                paste("{:03d}".format(self.cbr_bytes[fi]), end=" ")
            elif req_format == "char":
                paste(Extractor.to_char(self.cbr_bytes[fi]), end="")
            elif req_format == "hex":
                # tmp = hex(self.cbr_bytes[fi])[2:]
                # tmp = "0" * (2 - len(tmp)) + tmp
                # paste(tmp, end=" ")
                paste("{:02x}".format(self.cbr_bytes[fi]), end=" ")
            elif req_format == "bin":
                paste("{:08b}".format(self.cbr_bytes[fi]), end=" ")
                # tmp = bin(self.cbr_bytes[fi])[2:]
                # tmp = "0" * (8 - len(tmp)) + tmp
                # paste(tmp, end=" ")
        paste()
        return

    def paste_recipe(self, index):
        paste('>Recipe:\n"{}"'.format(self.recipes[index][0]))
        for i in self.recipes[index][1]:
            paste(i)
        paste()

    def parse_values(self):
        # self.paste_block(0, 300, "num")
        self.read_recipes()
        self.validate_recipes()
        self.read_categories()
        self.validate_categories()
        self.read_groups()
        self.read_icons()
        self.read_pre_heat_values()
        self.read_mode()
        # self.paste_list(self.recipes)
        # self.paste_list(self.categories)
        # self.paste_list(self.groups)
        self.read_screen_saver()
        self.done_reading = True
        return

    @staticmethod
    def paste_list(array_to_paste):
        for i in array_to_paste:
            paste(i)

    @staticmethod
    def rgb565to888(value):
        bin_value = bin(value)[2:]
        bin_value = "0" * (16 - len(bin_value)) + bin_value
        # paste(bin_value)
        # *8 => mapping 0-31 to 0-255
        r = int(bin_value[:5], base=2) * 8
        # *4 => mapping 0-63 to 0-255
        g = int(bin_value[5:11], base=2) * 4
        # *8 => mapping 0-31 to 0-255
        b = int(bin_value[11:], base=2) * 8
        # r = (r * 527 + 23) >> 6
        # g = (g * 259 + 33) >> 6
        # b = (b * 527 + 23) >> 6

        return [r, g, b]

    def make_image(self, index):
        size_of_img = 43 * 43 * 2 + 4
        img_addr = self.block_addrs["UserIcons"] + size_of_img * index + 4
        # self.paste_block(img_addr, img_addr + size_of_img, "num")
        # img_width = self.read_short(img_addr - 2)
        # img_height = self.read_short(img_addr - 4)
        # paste(img_height, img_width)
        # self.paste_block(img_addr - 4, img_addr, 0)
        img = []
        # 43 pixels in each row, 2 bytes per pixel
        row_size = 43 * 2
        # 43 rows
        for i in range(43):
            img_row = []
            # 43 pixels in each row, 2 bytes per pixel
            for j in range(0, row_size, 2):
                pixel = img_addr + i * row_size + j
                rgb = self.read_short(pixel)
                img_row.append(Extractor.rgb565to888(rgb))
            img.append(img_row)
        np_img = np.array(img)
        tmp_path = self.images_path + self.image_name_format.format(index)
        # cv.namedWindow("image", cv.WINDOW_AUTOSIZE)
        # cv.imshow("image", np_img)
        # cv.waitKey(30)
        cv.imwrite(tmp_path, np_img)
        # paste(os.path.isfile(tmp_path))
        # paste(tmp_path)
        # paste(np_img.shape)
        return

    def read_icons(self):
        for i in range(self.num_icons):
            self.make_image(i)
        return

    def read_parameters(self):
        # +2 offset checksum and the next bytes 2 bytes tell the count
        num_para = self.read_short(self.block_addrs["Parameter"] + 2)
        # +2 +2 +2 +26 offsetting the parameters structure header
        self.num_parameters = num_para
        para_addr = self.block_addrs["Parameter"] + 32
        para_count = 0
        paste("parameters found : {}".format(num_para))
        while para_count < num_para:
            # +2 offset to ignore crc's
            para_id = self.read_short(para_addr + 2)
            # paste(para_id)
            # +2 +2 offset
            para_len = self.read_short(para_addr + 4)
            # un comment the below line for paramaeter version
            # +2 +2 +2 offset
            # para_ver = self.to_num_big(para_addr + 6, 2)
            # +2 +2 +2 +2 offset
            para_data_addr = para_addr + 8
            # paste("para_id:", para_id, "para_len:", para_len)
            self.parameters[str(para_id)] = self.cbr_bytes[para_data_addr: para_data_addr + para_len]
            # if para_len <= 2:
            #     paste("data:", self.to_num_big(para_data_addr, para_len))
            # else:
            #     self.paste_block(para_data_addr, para_len + para_data_addr, "char")
            para_addr = para_data_addr + para_len
            para_count += 1
        return

    def debug_info(self):
        pass
        # self.parse_values()
        # print(Extractor.product_id_name[self.product_id])
        # print(self.cbr_addrs)

    def to_num_little(self, index, num_bytes):
        # count = 0
        # for fi in range(num_bytes):
        #     count *= 256
        #     count += self.cbr_bytes[index + num_bytes - 1 - fi]
        count = int.from_bytes(self.cbr_bytes[index:index + num_bytes], "little")
        return count

    def get_paramter(self, para_id):
        if para_id in self.parameters:
            return self.parameters[para_id]
        else:
            return "*Not Present*"

    def read_pre_heat_values(self):
        # for para_id, value in self.parameters.items():
        #     paste(para_id, value)
        #  one option
        # other option
        pre_heat_list = []
        start_para_id = 28
        offset_para_id = 5
        max_preheats = 6
        preheat_count = 1
        preheat_count_id = "27"
        preheat_count_found = int.from_bytes(self.parameters[preheat_count_id], "big")
        # paste("pre heat found", preheat_count_found)
        if preheat_count_found != 0:
            max_preheats = preheat_count_found
        for i in range(start_para_id, start_para_id + offset_para_id * max_preheats, offset_para_id):
            temp_raw = self.parameters[str(i)]
            temp_value = int.from_bytes(temp_raw, "big")
            # if not default then add to list
            if temp_value == 0xffff:
                continue
            # divide by 10 to get temp in F
            temp_value //= 10
            # in cbr doc min=212 and max=527
            if not 212 <= temp_value <= 527:
                continue
            temp_value = self.modify_temp(temp_value)
            tmp_labels = self.get_preheat_labels(i, preheat_count)
            pre_heat_list.append((temp_value, tmp_labels))
            preheat_count += 1
        if len(pre_heat_list) == 0:
            paste("no pre heat values where found")
            paste("assigning best suitable values")
            self.pre_heat_values = self.get_needed_preheats()
        else:
            paste("num of pre heat values found: {}".format(len(pre_heat_list)))
            self.pre_heat_values = pre_heat_list
        paste(str(self.pre_heat_values))
        return

    def get_preheat_labels(self, index, def_count):
        # +1 as the next one contains the pre-heat label
        start_idx = index + 1
        num_of_labels = 4
        end_idx = start_idx + num_of_labels
        def_preheat_label = "Old_Preheat_{}"
        preheat_labels = []
        for id_num in range(start_idx, end_idx):
            # .rstrip(b"x\00") to remove the trailing null chars
            # .decode() to convert it to a string
            tmp_label = Extractor.get_string(self.parameters[str(id_num)])
            # paste(tmp_label)
            if "" == tmp_label:
                # if it is empty add default string
                tmp_label = def_preheat_label.format(def_count)
            preheat_labels.append(tmp_label)
        return preheat_labels

    def get_needed_preheats(self):
        preheat_str = "Req_Preheat_{}"
        preheats = []
        for i in range(len(self.pre_heats_needed)):
            # for all four languages same string
            tmp = [preheat_str.format(i + 1)] * 4
            preheats.append((self.pre_heats_needed[i], tmp))
        return preheats

    def paste_parameters(self):
        for i in self.parameters:
            paste("{}{}".format(i, self.parameters[i]))

    def read_languages(self):
        # start of language id
        start_para_id_lang = 3
        offset_para_id_lang = 4
        lang_count_para_id = 2
        def_lang_para_id = 1
        # it goes increasing by 4
        # +1 CBR_PARA_FONT_1_TABLE_ID,
        # +1 CBR_PARA_FONT_1_CHAR_WIDTH,
        # +1 CBR_PARA_FONT_1_CHAR_HEIGHT,
        # +1 for next start_para_lang
        # cbr file can save 4 language info
        num_of_langs = int.from_bytes(self.parameters[str(lang_count_para_id)], "big")
        # if num_of_langs > 1:
        #     print("more than one language in", self.cbr_addrs)
        for para_id_lang in range(start_para_id_lang,
                                  start_para_id_lang + offset_para_id_lang * num_of_langs,
                                  offset_para_id_lang):
            tmp_lang_id = int.from_bytes(self.parameters[str(para_id_lang)], "big")
            if tmp_lang_id < len(Extractor.language_id_name) and \
                    Extractor.language_id_name[tmp_lang_id] not in self.language_codes:
                self.language_codes.append(Extractor.language_id_name[tmp_lang_id])
        # the below implementation tis to set the default language at the start of the file
        default_lang_idx = int.from_bytes(self.parameters[str(def_lang_para_id)], "big")
        if default_lang_idx < len(self.language_codes):
            self.default_laguage_id = default_lang_idx
        paste(str(self.language_codes))

    @staticmethod
    def get_string(byte_ary):
        tmp_str = ""
        for i in byte_ary:
            if i == 0:
                break
            tmp_str += chr(i)
        return tmp_str

    def read_screen_saver(self):
        # crc = self.block_addrs["ScreenSaverIcon"]
        width = self.read_short(self.block_addrs["ScreenSaverIcon"] + 2)
        height = self.read_short(self.block_addrs["ScreenSaverIcon"] + 4)
        img_addr = self.block_addrs["ScreenSaverIcon"] + 6
        # self.paste_block(img_addr, img_addr + size_of_img, "num")
        # img_width = self.read_short(img_addr - 2)
        # img_height = self.read_short(img_addr - 4)
        # paste(img_height, img_width)
        # self.paste_block(img_addr - 4, img_addr, 0)
        img = []
        # 43 pixels in each row, 2 bytes per pixel
        row_size = width * 2
        # 43 cols
        for i in range(height):
            img_row = []
            # 43 pixels in each row, 2 bytes per pixel
            for j in range(0, row_size, 2):
                pixel = img_addr + i * row_size + j
                rgb = self.read_short(pixel)
                img_row.append(Extractor.rgb565to888(rgb))
            img.append(img_row)
        if not img:
            return
        np_img = np.array(img)
        tmp_path = self.images_path + Extractor.screensaver_file_name
        self.screensaver = Extractor.to_images_addr.lstrip("/") + Extractor.screensaver_file_name
        # cv.namedWindow("image", cv.WINDOW_AUTOSIZE)
        # cv.imshow("image", np_img)
        # cv.waitKey(30)
        cv.imwrite(tmp_path, np_img)
        # paste(os.path.isfile(tmp_path))
        # paste(tmp_path)
        # paste(np_img.shape)
        return

    def debugger(self):
        self.parse_values()
        # paste("mannul mode", self.parameters[str(143)])
        # paste("operation", self.parameters[str(0)])
        # paste("qs escape", self.parameters[str(19)])

    def read_mode(self):
        mode = int.from_bytes(self.parameters[str(0)], "big")
        paste("mode {}".format(Extractor.oven_use_modes[mode]))
