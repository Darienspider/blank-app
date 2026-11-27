import requests
import json
import os 


def check_data_folder_exists():
    if 'dump' not in os.listdir():
        os.makedirs('dump')

def get_all_data():
        
    item_types = ['Arcanes','Arch-Gun','Archwing','Components','Enemy',
                'Fish','Gear','Glyphs','Honoria','Melee','Misc','Misc','Mods','Node','Pets','Primary','Quests',
                'Railjack','Relics','Resources','Secondary','SentinelWeapons','Sentinels','Sigils','Skins','Warframes'
                ]

    for index,item in enumerate(item_types):
        url = f"https://raw.githubusercontent.com/WFCD/warframe-items/master/data/json/{item}.json"
        query = requests.get(url)
        context = query.content

        with open(f'dump/{item}.json','w', encoding="utf-8") as file:
            cleaned =context.decode('utf-8')
            obj = json.loads(cleaned)
            json.dump(obj, file, indent=4)

all_items = {}
with open('dump/Arcanes.json','r') as file:
    arcanes= json.load(file)
    print(arcanes[0]['drops'])


# TODO: Create a query for each item_type. Then combine them all into 1 main dictionary for easier search later. 
def query_arcanes():
    found_data = {}

    with open('dump/Arcanes.json', 'r') as file:
        arcanes = json.load(file)

        for arcane in arcanes:
            name = arcane['name']

            # Create the Arcane entry only once
            found_data.setdefault(name, {
                "tradable": arcane.get('tradable', False),
                "wiki": arcane.get('wikiaUrl', 'Item not found'),
                "released": arcane.get('releaseDate', 'Item not found'),
                "image": arcane.get('wikiaThumbnail', 'Item not found'),
                "drops": []
            })

            # Append all drops without overwriting previous ones
            found_data[name]['drops'].extend(
                arcane.get('drops', [])
            )

    return found_data


def download_image(Category,itemName):
    pass 



# MAIN 
# dict_keys(['uniqueName', 'name', 'codexSecret',
#          'rarity', 'levelStats', 'type', 'imageName',
#            'category', 'drops', 'tradable', 'wikiAvailable',
#              'wikiaThumbnail', 'wikiaUrl', 'introduced', 'releaseDate', 'masterable'])

# DROPS
# dict_keys(['location', 'type', 'chance', 'rarity'])
