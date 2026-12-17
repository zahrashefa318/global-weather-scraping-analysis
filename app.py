import streamlit as st
import plotly.express as px
import sqlite3
import pandas as pd
import plotly.graph_objects as go

# ------------------------Loading data functions----------------------------------------------------
with sqlite3.connect("world_weather.db") as conn:
    cursor=conn.cursor()

    # Function for exporting data from DB table 
    def load_data(table_name):
            data=cursor.execute(f"SELECT * FROM {table_name}").fetchall()
            return data
        
    # Function for Filtering data based on selected continent/country and weather condition  
    def filter_data(table_name,temp_win_col,condition,foreign_id):
            if table_name=="countries":
                query=f"""SELECT country_name,AVG(w.{temp_win_col}) AS avg_val FROM weathers as w
                        JOIN cities as c ON w.city_id=c.city_id
                        JOIN countries as co ON c.country_id=co.country_id
                        WHERE co.continent_id=?
                        GROUP BY co.country_id,co.country_name
                        HAVING AVG({temp_win_col}) {condition} 

                    """
            elif table_name=="cities":
                query=f"""SELECT c.city_name,AVG(w.{temp_win_col}) AS avg_val FROM weathers as w
                        JOIN cities AS c ON w.city_id=c.city_id
                        WHERE c.country_id=?
                        GROUP BY c.city_id,c.city_name
                        HAVING AVG({temp_win_col}) {condition}

                    """ 
            else:
                raise ValueError("Invalid table name")

        
            data=cursor.execute(query,(foreign_id,)).fetchall()
            return data

        
    # Function for filtering the general weather(temperature and wind speed) of a selected city
    def filter_city_weather(city_id):
        query="""SELECT temperature,wind_speed FROM weathers  WHERE city_id=?"""
        result=cursor.execute(query,(int(city_id),)).fetchone()
        return result

    # Function for continents_weather from warmest and widest to coldest and less windy
    def continents_weather():
         result=cursor.execute("""SELECT con.continent_name,AVG(w.temperature) AS temperature,AVG(w.wind_speed) AS wind
                                  FROM weathers as w
                                  JOIN cities as ci ON w.city_id=ci.city_id
                                  JOIN countries as co ON ci.country_id=co.country_id
                                  JOIN continents as con ON co.continent_id=con.continent_id
                                  GROUP BY con.continent_id
                                  ORDER BY temperature DESC,wind DESC """).fetchall()
         return result

# -----------Creating data frames for continents, countries,cities and weathers tables-------------

continents_data=load_data("continents")
continents_df=pd.DataFrame(continents_data,columns=["continent_id","continent_name"])
continents_df["continent_name"]=continents_df["continent_name"].str.title()

countries_data=load_data("countries")
countries_df=pd.DataFrame(countries_data,columns=["country_id","country_name","continent_id"])
countries_df=countries_df.sort_values(by="country_name",ascending=True).reset_index(drop=True)

cities_data=load_data("cities")
cities_df=pd.DataFrame(cities_data,columns=["city_id","city_name","country_id","continent_id"])
cities_df=cities_df.sort_values(by="city_name",ascending=True).reset_index(drop=True)

weathers_data=load_data("weathers")
weathers_df=pd.DataFrame(weathers_data,columns=["weather_id","temperature","wind_speed","temperature_intensity","wind_speed_level","city_id"])

con_weather_data=continents_weather()
con_weather_df=pd.DataFrame(con_weather_data,columns=["Continent Name","Temperature","Wind Speed"])
con_weather_df["Continent Name"]=con_weather_df["Continent Name"].str.title()
#--------------------------- Creating streamlit dashboard---------------------------------------

# Dashboard Title
st.markdown("""
            <h1 style="
                    color: #1565C0;
                    font-size: 40px;
                    font-family: Arial;
                    text-align: center;
                    font-weight: bold;">
                    🌍 Global Weather Snapshot Explorer
                    </h1>

                    """,unsafe_allow_html=True)

# A short explanation about the dashboard
st.write("Explore a snapshot of weather conditions across cities, "
"countries, and continents. Use interactive filters and charts "
"to compare temperatures and wind speeds across locations.")

st.caption("Source: Timeanddate.com | One-time collection | Not live weather data")

# Creating drop down boxes for continents,countries,and cities to be selected 
st.write("See the weather of your selected city")

col1,col2,col3=st.columns(3)
selected_continent=""
selected_country=""
selected_city=""
with col1:
     st.header("Continent")
     selected_continent=st.selectbox("Select Continent",continents_df["continent_name"])
     continent_id=continents_df[continents_df["continent_name"]==selected_continent]["continent_id"].iloc[0]
with col2:
     st.header("Country")
     selected_country=st.selectbox("Select Country",countries_df[countries_df["continent_id"]==continent_id]["country_name"])
     country_id=countries_df[countries_df["country_name"]==selected_country]["country_id"].iloc[0]


with col3:
     st.header("City")
     selected_city=st.selectbox("Select City",cities_df[cities_df["country_id"]==country_id]["city_name"])
     city_id=cities_df[cities_df["city_name"]==selected_city]["city_id"].iloc[0]
     city_weather=filter_city_weather(city_id)
temperature=""
wind_speed=""
wind_speed=""
if city_weather is None or city_weather[0] is None or city_weather[1] is None:
     temperature="None"
     wind_speed="None"
else:
     temperature=f"{city_weather[0]} °F"
     wind_speed=f"{city_weather[1]}  mph"

try:  
     st.write(f"The weather of {selected_city}:Temperature degree is: {temperature} and wind speed is {wind_speed}")
except Exception:
     st.write(f"An error occured") 


# Creating bar chart for continents' weather comparison
fig=px.bar(con_weather_df,x="Continent Name",y=["Temperature","Wind Speed"],barmode="group",title="Continents Temperature and Wind Speed")
st.plotly_chart(fig)

# Creating a donut chart for continents' weather(temperature distribution)

con_weather_df["temp_level"] = pd.cut(
    con_weather_df["Temperature"],
    bins=[-float("inf"), 32, 50, 60, 80, float("inf")],
    labels=["Extremely Cold", "Cold", "Mild", "Warm", "Hot"]
)
fig = px.pie(
    con_weather_df,
    names="Continent Name",
    color="temp_level",
    hole=0.5,
    title="Continental Temperature Levels",
    color_discrete_map={
        "Extremely Cold": "blue",
        "Cold": "lightblue",
        "Mild": "green",
        "Warm": "orange",
        "Hot": "red"
    },
    hover_data=["Temperature", "temp_level"]
)
# The text inside each portion of circle
fig.update_traces(
    textinfo="label",
    textposition="inside"
)

# Hide the default continent legend
fig.update_traces(showlegend=False)

# Define temperature colors
weather_colors = {
    "Extremely Cold": "blue",
    "Cold": "lightblue",
    "Mild": "green",
    "Warm": "orange",
    "Hot": "red"
}

# Create a custom temperature legend
for level, color in weather_colors.items():
    fig.add_trace(go.Scatter(
        x=[None],
        y=[None],
        mode="markers",
        marker=dict(color=color, size=12, symbol="square"),
        name=level,
        showlegend=True
    ))

# Hide unnecessary axes
fig.update_layout(xaxis=dict(visible=False), yaxis=dict(visible=False),legend_title_text="Temperature Level")

st.plotly_chart(fig)

# Creating side bar for region based weather declaration and clearifying the weather criteria

with st.sidebar.expander("Weather Classification Criteria"):

    st.markdown("""
        - ☀️ **Warm:** Temperature ≥ 70°F
        - ❄️ **Cold:** Temperature ≤ 40°F
        - 🌤️ **Moderate:** Temperature > 40°F and < 70°F
        - 💨 **Windy:** Wind speed ≥ 20 mph
    """)

    st.caption("""
        These thresholds are specific to this dashboard.
        Some regions may return no results because their
        available weather data does not meet the selected
        criteria. Results reflect a one-time weather
        snapshot, not live weather conditions.
    """)

selected_side_continent=""
selected_side_country=""
selected_side_weather=""
ave_temp_per_region=0
ave_wind_per_region=0
with st.sidebar:
     st.sidebar.title("Explore Weather by Region")
     st.sidebar.write("Select a region and weather condition then see their sub-regions's weather graph.")
     # Checking what region has been selected
     
     selected_region=st.sidebar.selectbox("Select Continent or Country",["Continent","Country"],index=None,placeholder="Chose a region type")
     if selected_region=="Continent":
          selected_side_continent=st.sidebar.selectbox("Select Continent",continents_df["continent_name"])
          region_weather_df=continents_df.merge(countries_df,on="continent_id").merge(cities_df,on="country_id").merge(weathers_df,on="city_id")
          ave_temp_per_region=region_weather_df[region_weather_df["continent_name"]==selected_side_continent]["temperature"].mean()
          ave_wind_per_region=region_weather_df[region_weather_df["continent_name"]==selected_side_continent]["wind_speed"].mean()

     elif selected_region =="Country":
          selected_side_country=st.sidebar.selectbox("Select Country",countries_df["country_name"].sort_values())
          region_weather_df=countries_df.merge(cities_df, on="country_id").merge(weathers_df,on="city_id")
          ave_temp_per_region=region_weather_df[region_weather_df["country_name"]==selected_side_country]["temperature"].mean()
          ave_wind_per_region=region_weather_df[region_weather_df["country_name"]==selected_side_country]["wind_speed"].mean()

     selected_side_weather=st.sidebar.selectbox("Select weather condition",["Warmest","Coldest","Windiest","Moderate"])

     # Creating bar charts for sub-regions of selected region

     def get_weather_condition(weather_selected):
        weather="" 
        condition=""
        if weather_selected =="Warmest":
                weather="temperature"
                condition=f">{ave_temp_per_region}"
        elif weather_selected == "Coldest":
                weather="temperature"
                condition=f"<{ave_temp_per_region}"
        elif weather_selected == "Moderate":
                weather="temperature"
                lower_limit=ave_temp_per_region - 10
                upper_limit=ave_temp_per_region + 10
                condition=f"BETWEEN {lower_limit} AND {upper_limit}"
        elif weather_selected == "Windiest":
                weather="wind_speed"
                condition=f">{ave_wind_per_region}"
        return weather,condition
        
# Writing filtered countries for selected continent based on selected weather condition
if selected_side_continent:
        con_key=continents_df[continents_df["continent_name"]==selected_side_continent]["continent_id"].iloc[0]
        con_key=int(con_key)
        weather_col,weather_condition=get_weather_condition(selected_side_weather)
        continent_filtered_countries=filter_data("countries",weather_col,weather_condition,con_key)
        con_filtered_count_df=pd.DataFrame(continent_filtered_countries,columns=["Country Name","Average Weather"])
        if con_filtered_count_df.empty:
              st.info(f"No available locations in {selected_side_continent} "
                      f"meet the selected {selected_side_weather.lower()} "
                      f"weather criteria.")
        fig=px.bar(con_filtered_count_df,x="Country Name",y="Average Weather",title=f"{selected_side_weather} countries in {selected_side_continent}")
        st.plotly_chart(fig)

# Writing filtered cities for selected country based on selected weather condition       
elif selected_side_country:
      count_key=countries_df[countries_df["country_name"]==selected_side_country]["country_id"].iloc[0]
      count_key=int(count_key)
      weather_col,weather_condition=get_weather_condition(selected_side_weather)
      country_filtered_cities=filter_data("cities",weather_col,weather_condition,count_key)
      coun_filtered_cits_df=pd.DataFrame(country_filtered_cities,columns=["City Name","Average Weather"])
      coun_filtered_cits_df["City Name"]=coun_filtered_cits_df["City Name"].str.title()

      if coun_filtered_cits_df.empty:
        st.info(f"No available locations in {selected_side_country} "
                f"meet the selected {selected_side_weather.lower()} "
                f"weather criteria.")
      fig=px.bar(coun_filtered_cits_df,x="City Name",y="Average Weather",title=f"{selected_side_weather} cities in {selected_side_country}")
      st.plotly_chart(fig)

                
                
          


conn.close()