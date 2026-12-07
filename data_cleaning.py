import pandas as pd
from thefuzz import process
import pycountry
import geonamescache
import re


africa_df=pd.read_csv("Africa.csv")
asia_df=pd.read_csv("Asia.csv")
australia_df=pd.read_csv("Australia.csv")
capitals_df=pd.read_csv("Capitals.csv")
europe_df=pd.read_csv("Europe.csv")
north_america_df=pd.read_csv("North America.csv")
south_america_df=pd.read_csv("South America.csv")

#----Transformation by adding Continent and Temprature Category columns --------
africa_df["Continent"]="Africa"
asia_df["Continent"]="Asia"
australia_df["Continent"]="Australia"
capitals_df["Continent"]="Capitals"
europe_df["Continent"]="Europe"
north_america_df["Continent"]="North America"
south_america_df["Continent"]="South America"

#----Concating all data frames------------
world_weather_df=pd.concat([africa_df,asia_df,australia_df,capitals_df,europe_df,north_america_df,south_america_df])


def cleaning_data(world_weather_df):
    #------Drop Duplicates-------------------------------------
    print(world_weather_df.count())
    world_weather_df=world_weather_df.drop_duplicates(["City","Country","Continent"])
    print(world_weather_df.count())

    #--------Checking and Handling Missing Values and Data Consistency---------------
    print(world_weather_df.isna().sum())

    world_weather_df=world_weather_df.dropna(subset=["Continent","Country"])
    print(world_weather_df.shape)

    world_weather_df=world_weather_df[world_weather_df["Country"].str.contains(r"^[A-Za-z][A-Za-z\s'-]*[A-Za-z]$",regex=True,na=False)]
    print(world_weather_df.shape)

    # -------Hundle text missing values-------------------
    place_holders=("", "null", "nan", "n/a", "na","none", "missing", "not available", "unknown")

    def replace_placeholder(x):
        if isinstance(x,str) and x.lower().strip() in place_holders:
            return pd.NA
        return x

    world_weather_df=world_weather_df.map(replace_placeholder)

    #--------Handle actual missing values-------------------
    def handle_missing_values(row):
        country=row["Country"]
        city=row["City"]
        temperature=row["Temperature"]
        wind=row["Wind"]
        if pd.isna(city):
            city=world_weather_df[world_weather_df["Country"]==country]["City"].mode()
            if not city.empty:
                city=city.iloc[0]
        if pd.isna(temperature):
            temperature=world_weather_df[world_weather_df["Country"]==country]["Temperature"].mode()
            if not temperature.empty:
                temperature=temperature.iloc[0]
            
        if pd.isna(wind):
            wind=world_weather_df[world_weather_df["Country"]==country]["Wind"].mode()
            if not wind.empty:
                wind=wind.iloc[0]
        row=row.fillna({"City":city,"Temperature":temperature,"Wind":wind})
        return row
    world_weather_df=world_weather_df.apply(handle_missing_values,axis=1)
    print(world_weather_df.shape)

    #---Data Standardization and Consistency--------------------
    #----------Country----------------
    valid_countries=[c.name for c in pycountry.countries]
    def correct_country(country):
        if country not in valid_countries:
            match=process.extractOne(country,valid_countries)
            return match[0]
        return country
    world_weather_df["Country"]=world_weather_df["Country"].map(correct_country)
    #---------City------------------
    gc = geonamescache.GeonamesCache()
    valid_cities=[city["name"] for city in gc.get_cities().values()]
    def correct_city(city):
        if city not in valid_cities:
            match=process.extractOne(city,valid_cities)
            return match[0]
        return city
    world_weather_df["City"]=world_weather_df["City"].map(correct_city)

    #---------Temperature-------------------
    def correct_temperature(row):
        country=row["Country"]
        temp=row["Temperature"]
        if not re.fullmatch(r"-?\d+(\.\d+)?\s*°F",str(temp)):
            temperatures=world_weather_df[world_weather_df["Country"]==country]["Temperature"]
            valid_temperature=temperatures[temperatures.astype(str).str.fullmatch(r"-?\d+(\.\d+)?\s*°F",na=False)]
            if not valid_temperature.empty:
                temp=valid_temperature.mode().iloc[0]
            else:
                temp=pd.NA
            row["Temperature"]=temp
        return row
    world_weather_df=world_weather_df.apply(correct_temperature,axis=1)

    #---------Wind-------------------
    def correct_wind(row):
        country=row["Country"]
        wind=row["Wind"]
        if not re.fullmatch(r"-?\d+(\.\d+)?\s*mph",str(wind)):
            winds=world_weather_df[world_weather_df["Country"]==country]["Wind"]
            valid_wind=winds[winds.astype(str).str.fullmatch(r"\d+(\.\d+)?\s*mph",na=False)]
            if not valid_wind.empty:
                wind=valid_wind.mode().iloc[0]
            else:
                wind=pd.NA
            row["Wind"]=wind
        return row
    world_weather_df=world_weather_df.apply(correct_wind,axis=1)


    #------Transforming Temperature column from string to integer-------

    print(world_weather_df["Temperature"].dtype)
    def get_only_number(temp_string):
        if pd.isna(temp_string):
            return None
        tem_num=temp_string.replace("°F","").strip()
        tem_num=int(tem_num)
        return tem_num

    world_weather_df["Temperature"]=world_weather_df["Temperature"].map(get_only_number)
    print(world_weather_df.head())
    #------------Adding new transformed column:Temperature_Intensity------------
    world_weather_df["Temperature_Intensity"]=pd.cut(world_weather_df["Temperature"],bins=[-float("inf"),32,50,60,80,float("inf")],labels=["Extremely Cold","Cold","Mild","Warm","Hot"])
    print(world_weather_df.head(3))

    #------Transforming Wind column from string to integer-------
    def get_only_number_wind(wind_string):
        if pd.isna(wind_string):
            return None
        win_num=wind_string.replace("mph","").strip()
        win_num=int(win_num)
        return win_num

    world_weather_df["Wind"]=world_weather_df["Wind"].map(get_only_number_wind)
    print(world_weather_df.head())

    #------------Adding new transformed column:Wind_Speed_Level------------
    world_weather_df["Wind_Speed_Level"]=pd.cut(world_weather_df["Wind"], bins=[-float("inf"), 5, 15, 25, 40, float("inf")],labels=["Calm", "Light", "Moderate", "Strong", "Very Strong"])
    print(world_weather_df.head(3))
    return world_weather_df

if __name__=="__main__":
    print(world_weather_df.head(3))
    print(world_weather_df.tail(3))
    cleaned_df=cleaning_data(world_weather_df)
    print(cleaned_df.head())