import numpy as np
import streamlit as st
import streamlit.components.v1 as components
import pandas as pd 
import matplotlib.pyplot as plt
import time
from datetime import datetime
# personal class objects
from WarframeAPI.WarframeMarket import WarframeMarket
from WarframeAPI.WarframeAcquisition import WarframeAcquisition
from WarframeAPI.WarframeNews import WarframeNews

from datetime import datetime
from dateutil.relativedelta import relativedelta

today = datetime.today().date()
time_stopper = today - relativedelta(months=1)
Scanner = WarframeAcquisition()
Market = WarframeMarket()
WikiImage = 'https://wiki.warframe.com/images/'


def graphVisual(table_title, data):

    # Graph visual
    dataframe = pd.DataFrame(data)
    if 'createdAt' not in dataframe.columns:
        st.warning("No 'createdAt' column found in the data.")
        return plt  # Early exit if column not found
    dataframe['createdAt'] = pd.to_datetime(dataframe['createdAt'],errors='coerce')
    dataframe = dataframe[dataframe['createdAt'] >= '2024-01-01']
    dataframe.set_index('createdAt', inplace=True)

    plt.figure(figsize=(20, 12))
    plt.scatter(dataframe.index, dataframe['platinum'], label='Platinum', alpha=0.9)
    plt.xlabel('Month')
    plt.ylabel('Total')
    plt.plot(dataframe.index, dataframe['platinum'], label='Platinum', alpha=0.9, color ='red')
    plt.legend()
    plt.title(f'{table_title}')
    return plt
            
def generateMarketContainer(item_name):
    """ Populates the container for the Warframe Market """
    if str(item_name).split()[-1].lower()== 'chassis' or str(item_name).split()[-1].lower()== 'systems' or str(item_name).split()[-1].lower()== 'neuroptics':
        item_name = item_name.strip() +' blueprint' #this fixes the need to add blueprint everytime
    
    extraction =Market.getOrders(item_name=item_name)
    if extraction:
        #################### SELL ORDERS ####################
        df = pd.DataFrame(Market.sell_orders)
        df["status"] = df["user"].apply(lambda u: u["status"])
        df = df[df['createdAt'] >= str(time_stopper)] #cuttoff to only show details of previous year forward
        # Convert 'createdAt' to datetime
        df['createdAt'] = pd.to_datetime(df['createdAt'])
        # Sort by date
        df = df.sort_values('createdAt')

        df["messageContent"] = df.apply(
            lambda r: f"w/ {r['user']['ingameName']} Hi! I want to buy: "
            f"[{str(item_name).replace(' blueprint','')}] "
            f"for {r['platinum']} platinum (warframe.market)",
            axis=1
            )
            
        selling_df = df.drop(columns=['quantity','perTrade','visible','itemId','user','id'])

        sell_recurring_price = str(df['platinum'].mode()[0])
            
        st.header(f"Sell Orders for {item_name}")
        st.write('The most recurring price is: ',sell_recurring_price,' plat')

        st.dataframe(selling_df)

            # GRID DESIGN
        st.title(f'Year to Date graph for {item_name}')

        graph_title = f'Sell orders for {str(item_name).capitalize()}'
        plt2 = graphVisual(graph_title, df)
        st.pyplot(plt2)

        #################### BUY ORDERS ####################
   
        buying_df = pd.DataFrame(Market.buy_orders)
        buying_df["status"] = buying_df["user"].apply(lambda u: u["status"])

        buying_df = buying_df[buying_df['createdAt'] >= str(time_stopper)] #cuttoff to only show details of previous year forward
            # Convert 'createdAt' to datetime
        buying_df['createdAt'] = pd.to_datetime(buying_df['createdAt'])
        buying_df["messageContent"] = buying_df.apply(
        lambda r: f"w/ {r['user']['ingameName']} Hi! I want to sell: "
                f"[{str(item_name).replace(' blueprint','')}] "
                f"for {r['platinum']} platinum (warframe.market)",
                axis=1
        )
            

            # Sort by date
        buying_df = buying_df.sort_values('createdAt')

        st.header(f"Buy Orders for {item_name}")
        st.write('The most recurring price is: ',str(buying_df['platinum'].mode()[0]),' plat')
        buying_df = buying_df.drop(columns=['quantity','perTrade','visible','itemId','user','id'])
            
        st.dataframe(buying_df)

            # Graph visual
        st.title(f'Year to Date graph for {item_name}')
            
        graph_title = f'Buy orders for {str(item_name).capitalize()}'
        plt = graphVisual(graph_title, buying_df)
        plt.xlabel('Date')
        plt.ylabel('Platinum Value')
        plt.xticks(rotation=45)
        st.pyplot(plt)

def getRivenData(item_name):
    st.write('Pending at this time ')
    
def acquisitionData(item_name, item_type):

    
    if item_type == "Warframe":
        # Retrieve acquisition information
        results = Scanner.query_warframes(item_name)
        st.header('Description')
        st.write(results['description'])
        st.image(f"https://raw.githubusercontent.com/WFCD/warframe-items/master/data/img/{results['image']}", width=300)

        st.header('Health')
        st.write(results['health'])

        st.header('Armor')
        st.write(results['armor'])

        st.header('Shield')
        st.write(results['shield'])

        st.header('Mastery Requirement')
        st.write(results['masteryreq'])

        st.header('How to get!')

        with st.expander("Drops", expanded=False):
            sorted_drops = {}
            for component, data in results['drops'].items():
                sorted_drops[component] = {
                        **data,
                        'drops': sorted(
                            data['drops'],
                            key=lambda x: x['chance'],
                            reverse=True
                        )
                    }

                st.json(sorted_drops, expanded=1)

    elif item_type == "Weapons":
        item = Scanner.query_weapons(item_name)
        st.image(f"https://raw.githubusercontent.com/WFCD/warframe-items/master/data/img/{item['image']}", width=300)

        st.header('Category')
        st.write(item['category'])
        st.header('Tradable')
        st.write(item['tradable'])
        st.header('Wiki Link')
        st.write(item['wikiaUrl'])

        st.header('Introduced')
        st.write(item['introduced'])

        st.header('Is it Primed')
        st.write(item['isPrime'])
        
        with st.expander("Drops", expanded=False):

            sorted_drops = sorted(
                item['drops'],
                key=lambda x: float(x['chance']),
                reverse=True
            )

            st.dataframe(
                sorted_drops,
                width='stretch',
                hide_index=True
            )


    elif item_type == "Arcanes":
        st.write("Arcanes")

    elif item_type == "Mods":
        mod = Scanner.query_mods(item_name)
        try:
            st.image(f"https://wiki.warframe.com/images/{str(item_name).replace(' ','')}Mod.png")
        except:
            pass
        st.header('Tradable')
        st.write(mod['tradable']) 
        st.header('Primed?')
        st.write(mod['isPrime']) 
        st.header('Wiki Link')
        st.write(mod['wikiaUrl'])
        st.header('Introduced')
        st.write(mod['introduced'])
        st.header('How to get!')
        if mod['drops'] == []:
            st.write('No drop data available for this mod. Please see wiki link for more information.')
            st.write(mod['wikiaUrl'])
        else:
            with st.expander("Drops", expanded=False):
                sorted_drops = sorted(
                    mod['drops'],
                    key=lambda x: float(x['chance']),
                    reverse=True
                )

                st.dataframe(
                    sorted_drops,
                    width='stretch',
                    hide_index=True
                )

def gatherNews():



    api = WarframeNews()
    data = api.getNews()
    for i in data.keys():
        st.header(i)
        st.write(
            (datetime.strftime(
                datetime.strptime(
                    data[i]['postTime'],
                    '%Y-%m-%d %H:%M:%S'),
            '%B %d, %Y %I:%M %p')
            )
        )

        st.write(data[i]['description'])
        if len(data[i]['tags']) > 0:
            st.write(data[i]['tags'])
        st.write(data[i]['URL'])
        try:
            st.image(data[i]['image'])
        except:
            pass
        st.write('-----------------------------------')



@st.cache_data(ttl=3600) #optimization since it takes a while to load the data from the API
def get_item_catalogs():
    """Collect searchable items from the existing API datasets."""

    catalogs = {
        "Warframe": list(Scanner.get_warframes().keys()),
        "Weapons": list(Scanner.get_weapons().keys()),
        "Mods": list(Scanner.get_mods().keys()),
        "Arcanes": []
    }

    # Only populate Arcanes if your API class supports it.
    get_arcanes = getattr(Scanner, "get_arcanes", None)

    if get_arcanes:
        catalogs["Arcanes"] = list(get_arcanes().keys())

    return catalogs

def universal_search(query, category="All"):
    """Search across all available item categories."""

    catalogs = get_item_catalogs()
    results = []

    for item_type, items in catalogs.items():

        # Apply category filter
        if category != "All" and category != item_type:
            continue

        for item in items:

            if query.lower() in str(item).lower():
                results.append({
                    "name": item,
                    "type": item_type
                })

    return results


st.set_page_config(page_title='WebServer', layout='wide', initial_sidebar_state='expanded')
st.title("Warframe Intelligence")

# UNIVERSAL SEARCH INTERFACE

catalog_filter = st.selectbox(
    "Filter by category",
    ["All", "Warframe", "Weapons", "Mods", "Arcanes"]
)

search_query = st.text_input(
    "Search Warframe Database",
    placeholder="Search Warframes, weapons, mods, arcanes..."
)

item_name = None
item_type = None

if search_query:

    search_results = universal_search(
        search_query,
        catalog_filter
    )

    if search_results:

        selected_item = st.selectbox(
            "Matching items",
            options=search_results,
            format_func=lambda x: f"{x['name']} ({x['type']})"
        )

        if selected_item:
            item_name = selected_item["name"]
            item_type = selected_item["type"]

    else:
        st.warning("No matching items found.")
    

if item_name:
    marketComponent, acquisitionComponent = st.columns(2,gap="large",width=10000000)
    with marketComponent:
        st.header(f"Market Data for {item_name}")

        if item_type == "Warframe":
            
            with st.expander("Full Set", expanded=False):
                try:
                    generateMarketContainer(item_name)
                except:
                    st.write("Data not available for Full Set")

            with st.expander("Neuroptics", expanded=False):
                try:
                    generateMarketContainer(f'{str(item_name)} Neuroptics')
                except:
                    st.write("Data not available for Neuroptics")


            with st.expander("Chassis", expanded=False):
                try:
                    generateMarketContainer(f'{str(item_name)} Chassis')
                except:
                    st.write("Data not available for Chassis.")

            with st.expander("Systems", expanded=False):
                try:
                    generateMarketContainer(f'{str(item_name)} Systems')
                except:
                    st.write("Data not available for Systems.")
        
        if item_type == "Weapons":
            try:
                generateMarketContainer(item_name)
            except:
                st.write("Data not available for Weapons")

        if item_type == "Mods":
            try:
                generateMarketContainer(item_name)
            except:
                st.write("Data not available for Mods")

        if item_type == "Arcanes":
            st.write('pending')

    with acquisitionComponent:
        st.header(f"Acquisition Data for {item_name}")
        if item_type == "Warframe":
            acquisitionData(item_name, item_type)

        if item_type == "Weapons":
            acquisitionData(item_name, 'Weapons')
        
        if item_type == "Mods":
            acquisitionData(item_name, 'Mods')


        #TODO:show image from acquisition

