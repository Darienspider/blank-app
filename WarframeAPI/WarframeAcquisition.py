from bs4 import BeautifulSoup
import requests as rq
import json 
import os
import string
import requests
import os 
import requests
import os 
class WarframeAcquisition():
    all_items = {}

    def __str__(self):
        return "Warframe Acquisition"
    
    def __init__(self):
        self.get_all_data()
        pass

    def check_data_folder_exists(self):
        if 'dump' not in os.listdir():
            os.makedirs('dump')

    def check_data_folder_exists(self):
        if 'dump' not in os.listdir():
            os.makedirs('dump')

    def get_all_data(self):
            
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

    def get_arcanes(self):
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
        
        self.arcanes = found_data

        return self.arcanes

    def get_mods(self):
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
        
        self.mods = found_data

        return self.mods
        
    def get_warframes(self):
        found_data = {}
        missing ='item not found'

        with open('dump/Warframes.json','r') as file:
            frames = json.load(file)

        for frame in frames:
            name = frame['name']
            if 'prime' in str(name).lower():
                tradable = True
            else:
                tradable = False
            found_data.setdefault(name,{
                'description':frame.get('description',missing),
                'health':frame.get('health',missing),
                'shield':frame.get('shield',missing),
                'armor':frame.get('armor',missing),
                'masteryreq':frame.get('masteryReq',missing),
                'drops' : self.query_warframe_components(name),
                "tradable": tradable,
                'image': frame.get('imageName')


                
            })

        self.warframes = found_data
        return self.warframes 

    def query_components(self,item_name):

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

    def query_warframe_components(self,item_name):

        search_term = item_name.strip().lower()


        with open('dump/Components.json', 'r') as file:
            context = json.load(file)

        results = {}

        for item in context:

            # Search multiple fields
            searchable_fields = [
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
                
                # i dont need the different variations, just need the main relics
                if str(drop.get('rarity')).lower() =='uncommon': 
                    results[component_name]['drops'].append({
                        'type': drop.get('type'),
                        'location': drop.get('location'),
                        'chance': drop.get('chance'),
                        'rarity': drop.get('rarity')
                    })

        return results

    def get_weapons(self):
        found_data = {}
        missing ='item not found'

        with open('dump/Primary.json','r') as file:
            primary = json.load(file)
            self.primarys= self.create_weapon_data(primary, 'Primary')

        with open('dump/Secondary.json','r') as file:
            secondary = json.load(file)
            self.secondarys = self.create_weapon_data(secondary, 'Secondary')

        with open('dump/Melee.json','r') as file:
            melee = json.load(file)
            self.melees=self.create_weapon_data(melee, 'Melee')

        self.weapons = {**self.primarys, **self.secondarys, **self.melees}
        return self.weapons


    def create_weapon_data(self,listed_items, weapon_type):
        found_data = {}
        missing = "Not Available"
        for weapon in listed_items:
            name = weapon['name']
            found_data.setdefault(name,{
                    'type':weapon.get('type',missing),
                    'category':weapon.get('category', missing),
                    'drops':[],
                    'tradable':weapon.get('tradable',False),
                    'wikiaUrl':weapon.get('wikiaUrl',missing),
                    'introduced':weapon.get('introduced'),
                    'isPrime': weapon.get('isPrimed',False),
                    'vaulted': weapon.get('vaulted',False),
                    'image': weapon.get('imageName',missing),
                    'released': weapon.get('releaseDate',missing),
                    'slot': weapon_type
                })

            if len(weapon.get('drops', [])) < 1:

                components = self.query_weapon_components(name)

                for component_name, data in components.items():

                    for drop in data['drops']:

                        found_data[name]['drops'].append({
                            'component': component_name,
                            **drop
                        })

            else:
                found_data[name]['drops'].extend(weapon.get('drops', []))
        return found_data
    
    def query_weapon_components(self, item_name):

        search_term = item_name.strip().lower()

        with open('dump/Components.json', 'r') as file:
            context = json.load(file)

        results = {}

        for item in context:

            component_name = item.get('name', 'Unknown')

            for drop in item.get('drops', []):

                drop_type = drop.get('type', '').lower()

                # Check whether this drop belongs to the requested weapon
                if drop_type.startswith(search_term + ' '):

                    results.setdefault(component_name, {
                        'name': component_name,
                        'drops': []
                    })

                    results[component_name]['drops'].append({
                        'type': drop.get('type'),
                        'location': drop.get('location'),
                        'chance': drop.get('chance'),
                        'rarity': drop.get('rarity'),
                        'uniqueName': drop.get('uniqueName')
                    })

        return results


    def query_weapons(self, item_name):
        self.get_weapons()  # Ensure weapons data is loaded
        return self.weapons[item_name]


    def query_warframes(self, warframe):
        self.get_warframes()  # Ensure warframes data is loaded
        return self.warframes[warframe]


    def get_mods(self):
        found_data = {}
        missing ='item not found'

        with open('dump/Mods.json','r') as file:
            mods = json.load(file)
            file.close()

        for mod in mods:
            if mod.get('tradable'):
                found_data.setdefault(mod.get('name'),{
                    'tradable': mod.get('tradable',False),
                    'primed': mod.get('isPrimed'),
                    'drops': mod.get('drops'),
                    'wiki': mod.get('wikiaUrl'),
                    'released': mod.get('releaseDate'),
                    'image': mod.get('imageName', missing),
                    })
        self.mods = found_data
        return self.mods

    def query_mods(self, mod_name):
        self.get_mods()  # Ensure mods data is loaded
        return self.mods[mod_name]

    def wiki_image_scan(itemWikiUrl):
        response = rq.get(itemWikiUrl)
        soup = BeautifulSoup(response.content, 'html.parser')
        image_tag = soup.find('img', class_='mw-file-element')
        if image_tag:
            return image_tag['src']
        else:
            return "Image not found"


        
if __name__ == "__main__":
    access = WarframeAcquisition()
    # access.get_weapons()
    data = access.query_weapons("Soma Prime")
    print(access.get_mods())