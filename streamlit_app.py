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



# from . import WarframeNews

#the "css" of the site is found in .streamlit/config.toml 
st.set_page_config(page_title='WebServer')

add_selectbox = st.sidebar.selectbox(
    "What App are we using today",
    ("Warframe Market", "Warframe Acquisition","Warframe News", 'Warframe Riven Market'),
    key='appSelection'
)
app_chosen = st.session_state['appSelection']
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
    if st.button("Generate Market data", key='generateMarketdata'): #if button is clicked
        extraction =api.getOrders(item_name=item_name)
        if extraction:
            #################### SELL ORDERS ####################
            df = pd.DataFrame(api.sell_orders)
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
   
            buying_df = pd.DataFrame(api.buy_orders)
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
    

def acquisitionData():

    api = WarframeAcquisition()
    category = st.radio(
        "Select your favorite programming language:",
        ("Warframe", "Mods", "Arcanes","Weapons [Pending]"),
        index=0  # Default selection (optional)
        )
    if category == "Warframe":

        frames = api.get_warframes()

        selected_option = st.selectbox(
            "Search for a Warframe",
            options=list(frames.keys()),
            index=None,
            placeholder="Start typing a Warframe name...",
            key="warframe_selection"
        )

        if selected_option:

            # Retrieve acquisition information
            results = api.query_warframes(selected_option)
            st.header('Description')
            st.write(results['description'])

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
            # st.json(results[])

    elif category == "Weapons":
        st.write("Weapons")

    elif category == "Arcanes":
        st.write("Arcanes")

    elif category == "Mods":
        st.write("Mods")


    category = st.radio(
        "Select your favorite programming language:",
        ("Warframe", "Mods", "Arcanes","Weapons [Pending]"),
        index=0  # Default selection (optional)
        )
    if category == "Warframe":

        frames = api.get_warframes()

        selected_option = st.selectbox(
            "Search for a Warframe",
            options=list(frames.keys()),
            index=None,
            placeholder="Start typing a Warframe name...",
            key="warframe_selection"
        )

        if selected_option:

            # Retrieve acquisition information
            results = api.query_warframes(selected_option)
            st.header('Description')
            st.write(results['description'])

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
            # st.json(results[])

    elif category == "Weapons":
        st.write("Weapons")

    elif category == "Arcanes":
        st.write("Arcanes")

    elif category == "Mods":
        st.write("Mods")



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
    

if app_chosen =='Warframe News':
    st.title('Warframe News')
    st.write('This page provides a list of the latest news from Warframe')
    api = WarframeNews
    gatherNews()


# WARFRAME MARKET SECTION
if app_chosen =='Warframe Market':


    st.title("Warframe Market")
    st.write("This screen allows users to dynamically scan warframes market for pricing based on data entered in Item name field below: ")
    st.write("If you do not see a button after entering an item name, hit the enter key on your keyboard :smile: ")
    api = WarframeMarket()
    with st.container():
        acquisition = WarframeAcquisition()
        
        acquisition.get_warframes()
        all_frames = acquisition.warframes.keys()
        
        tradable_frames = []

        for frame in all_frames:
            if acquisition.warframes[frame]['tradable']:  
                tradable_frames.append(str(frame))



        selected_option = st.selectbox(
        "Search for a Warframe",
        options=list(tradable_frames),
        index=None,
        placeholder="Start typing a Warframe name...",
        key="warframeMarketInput"
        )

        item_name = str(st.session_state['warframeMarketInput']).lower()
        item_name = str(item_name).replace("'",'’')
        if item_name:
            try:
                generateMarketContainer(item_name)
            except Exception as e:
                st.write(e)

        else:
            pass            
            
        # CHATBOT SECTION

# WARFRAME WIKI / Acquisition Section
if app_chosen =='Warframe Acquisition':
    st.title('Acquisition Screen')
    st.write('This will be a wiki page personally designed by me. It will allow users to dynamically populate this page with content from whatever item')
    api = WarframeAcquisition()
    with st.container():
        acquisitionData()

# WARFRAME MARKET SECTION
if app_chosen =='Warframe Riven Market':
    st.title("Warframe Riven Market")
    st.write("This screen allows users to dynamically scan warframes riven market for pricing based on data entered in the past week for the Item name in the field below: ")
    st.write("If you do not see a button after entering an item name, hit the enter key on your keyboard :smile: ")
    api = WarframeMarket()
    with st.container():
        st.text_input("Insert Item Name: ", placeholder="Item Name here",key='warframeMarketInput')
        item_name = str(st.session_state['warframeMarketInput']).lower()
        item_name = str(item_name).replace("'",'’')
        if item_name:
            try:
                riven_data = api.rivenMarket(item_name)
                st.write(riven_data)
            except:
                st.write('Item not found')

        else:
            pass            
            
        # CHATBOT SECTION