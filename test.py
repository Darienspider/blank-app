import requests
import json
import os 

all_items = {}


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

def get_arcanes():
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

def get_mods():
    found_data = {}
    missing ='item not found'

    with open('dump/Mods.json','r') as file:
        mods = json.load(file)

    for mod in mods:
        name = mod['name']
        found_data.setdefault(name,{
            'type':mod.get('type',missing),
            'category':mod.get('category', missing),
            'drops':[],
            'tradable':mod.get('tradable',False),
            'wikiaUrl':mod.get('wikiaUrl',missing),
            'introduced':mod.get('introduced'),
            'isPrime': mod.get('isPrimed',False),
            
        })

        found_data[name]['drops'].extend(mod.get('drops',[]))

    return found_data
    
def get_warframes():
    found_data = {}
    missing ='item not found'

    with open('dump/Warframes.json','r') as file:
        frames = json.load(file)

    for frame in frames:
        name = frame['name']
        try:
            drops = query_components(name)
        except:
            drops = []

        found_data.setdefault(name,{
            'description':frame.get('description',missing),
            'health':frame.get('health',missing),
            'shield':frame.get('shield',missing),
            'armor':frame.get('armor',missing),
            'masteryreq':frame.get('masteryReq',missing),
            'drops' : drops

            
        })

    #     found_data[name]['drops'].extend(mod.get('drops',[]))
    return found_data

def query_warframe_components(item_name):

    search_term = item_name.strip().lower()


    with open('dump/Components.json', 'r') as file:
        context = json.load(file)

    results = {}

    for item in context:

        # Search multiple fields
        searchable_fields = [
            item.get('uniqueName', ''),
            item.get('name', ''),
            item.get('description', '')
        ]

        # Check if search term matches any field
        matched = any(
            search_term in str(field).lower()
            for field in searchable_fields
        )

        if not matched:
            continue

        component_name = item.get('name', 'Unknown')

        results.setdefault(component_name, {
            'name': item.get('name'),
            'uniqueName': component_name,
            'primeSellingPrice': item.get('primeSellingPrice'),
            'drops': []
        })

        # Collect all drop information
        for drop in item.get('drops', []):

            results[component_name]['drops'].append({
                'type': drop.get('type'),
                'location': drop.get('location'),
                'chance': drop.get('chance'),
                'rarity': drop.get('rarity'),
                'uniqueName': drop.get('uniqueName')
            })

    return results

def query_warframes(warframe):
    frames = get_warframes()
    print(frames[warframe])







data = query_warframes('Ash Prime')
