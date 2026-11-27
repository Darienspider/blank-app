from bs4 import BeautifulSoup
import requests as rq
import json 
import os
import string

class WarframeAcquisition():

    def __str__(self):
        return "Warframe Acquisition"
    
    def __init__(self):
        pass


    def check_data_folder_exists(self):
        if 'dump' not in os.listdir():
            os.makedirs('dump')

    def get_all_data(self):

        self.check_folder_exists()

        item_types = ['Arcanes','Arch-Gun','Archwing','Components','Enemy',
                    'Fish','Gear','Glyphs','Honoria','Melee','Misc','Misc','Mods','Node','Pets','Primary','Quests',
                    'Railjack','Relics','Resources','Secondary','SentinelWeapons','Sentinels','Sigils','Skins','Warframes'
                    ]

        for index,item in enumerate(item_types):
            url = f"https://raw.githubusercontent.com/WFCD/warframe-items/master/data/json/{item}.json"
            query = rq.get(url)
            context = query.content

            with open(f'dump/{item}.json','w', encoding="utf-8") as file:
                cleaned =context.decode('utf-8')
                obj = json.loads(cleaned)
                json.dump(obj, file, indent=4)

        
if __name__ == "__main__":
    access = WarframeAcquisition()
    access.queryItems('Wisp Prime')
    (access.parse_data('warframes'))
    access.getSubsections('warframes')
    print(access.subsections)
    (access.download_image)
    print(access.__str__())