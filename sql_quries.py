#Splitting the cleaned world_weather_df into appropriate data frames so they can be directly saved into DB tables------------
import sqlite3
import pandas as pd
from data_cleaning import world_weather_df,cleaning_data

cleaned_df=cleaning_data(world_weather_df)

#Creating a data frame for continents and extracting them from main cleaned_df.
continent_series=cleaned_df.loc[:,"Continent"].dropna().drop_duplicates().reset_index(drop=True)
continent_series=continent_series[continent_series != "Capitals"]
continent_df=pd.DataFrame({"continent_name":continent_series})
continent_df["continent_name"]=continent_df["continent_name"].str.strip()


#Creating a data frame for countries and extracting them from main cleaned_df.
countries_df=cleaned_df.loc[:,["Country","Continent"]].dropna().drop_duplicates()
countries_df=countries_df[countries_df["Continent"] != "Capitals"]

#Creating a data frame for cities and extracing them from main cleaned_df.
cities_df=cleaned_df.loc[:,["City","Country","Continent"]].dropna().drop_duplicates()
cities_df=cities_df[cities_df["Continent"] != "Capitals"]

#Creating a data frame for weathers and extracting temperature and wind values from main cleaned_df.
weather_df=pd.DataFrame({"city_id":cleaned_df["City"],"temperature":cleaned_df["Temperature"],"wind_speed":cleaned_df["Wind"],"temperature_intensity":cleaned_df["Temperature_Intensity"],"wind_speed_level":cleaned_df["Wind_Speed_Level"]})


import os
os.remove("world_weather.db")
with sqlite3.connect("world_weather.db") as conn:
    cursor=conn.cursor()
    cursor.execute("PRAGMA foreign_keys=1")

    cursor.execute("""CREATE TABLE IF NOT EXISTS continents (continent_id INTEGER PRIMARY KEY,
                                                            continent_name TEXT UNIQUE NOT NULL)""")
    cursor.execute("""CREATE TABLE IF NOT EXISTS countries (country_id INTEGER PRIMARY KEY,
                                                            country_name TEXT NOT NULL,
                                                            continent_id INTEGER,
                                                            FOREIGN KEY (continent_id) REFERENCES continents(continent_id))""")
    cursor.execute("""CREATE TABLE IF NOT EXISTS cities (city_id INTEGER PRIMARY KEY,
                                                        city_name TEXT NOT NULL,
                                                        country_id INTEGER,
                                                        continent_id INTEGER,
                                                        UNIQUE(city_name,continent_id,country_id),
                                                        FOREIGN KEY (continent_id) REFERENCES continents(continent_id),
                                                        FOREIGN KEY (country_id) REFERENCES countries(country_id))""")
    cursor.execute("""CREATE TABLE IF NOT EXISTS weathers (weather_id INTEGER PRIMARY KEY,
                                                           temperature NUMERIC,
                                                           wind_speed NUMERIC,
                                                           temperature_intensity TEXT,
                                                           wind_speed_level TEXT,
                                                           city_id INTEGER,
                                                           FOREIGN KEY (city_id) REFERENCES cities(city_id))""")
    # Steps for inserting Foreign keys for continent_id column inside country table
    # 1:Populate continent table first
    continent_df.to_sql("continents",conn, if_exists="append",index=False)
    # Get the the continent_id and continent names
    con_name_id=cursor.execute("SELECT continent_id,continent_name FROM continents;").fetchall()
    print(con_name_id)
    # Change the list of tuples of continent_id and continent_names into Dict 
    con_name_id=dict(con_name_id)
    # Replace the continent_name and continent_id with each other so that the continent_names become keys
    con_name_id={name:id for id,name in con_name_id.items()}
    # Map the Continent column of data frame with continent_name_id dictionary  so that each continent name becomes its corresponding ids inside database.
    countries_df["Continent"]=countries_df["Continent"].map(con_name_id)
    # Renaming data frames columns to column names inside data base 
    countries_df=countries_df.rename(columns={"Country":"country_name","Continent":"continent_id"})
    # Saving the data frame into countries table of data base
    countries_df.to_sql("countries",conn,if_exists="append",index=False)
    
    # The same process as above is done to populate cities and weathers tables
    country_id_name=cursor.execute("SELECT country_id,country_name FROM countries;").fetchall()
    country_id_name=dict(country_id_name)
    country_name_id={name:id for id,name in country_id_name.items()}
    cities_df["Country"]=cities_df["Country"].map(country_name_id)
    cities_df["Continent"]=cities_df["Continent"].map(con_name_id)
    
    cities_df=cities_df.rename(columns={"City":"city_name","Country":"country_id","Continent":"continent_id"})

    cities_df.to_sql("cities",conn,if_exists="append",index=False)
    #populating weathers table
    city_id_name=cursor.execute("SELECT city_id,city_name,country_id,continent_id FROM cities;").fetchall()
    city_name_id={(name,country_id,continent_id):id for id,name,country_id,continent_id in city_id_name}

    # Adding these cols tempprary
    weather_df["country_id"] = cleaned_df["Country"].map(country_name_id)
    weather_df["continent_id"] = cleaned_df["Continent"].map(con_name_id)

    # Defining a function to get the corresponding city_id
    def get_city_id(row):
        key=(row["city_id"],row["country_id"],row["continent_id"])
        return city_name_id.get(key)

    # Now set the city_id that belongs to specific country and continent
    weather_df["city_id"]=weather_df.apply(get_city_id,axis=1)

    # Drop those two temporary cols
    weather_df=weather_df.drop(columns=["country_id","continent_id"])

    weather_df.to_sql("weathers",conn,if_exists="append",index=False)

    
conn.commit()
conn.close()
