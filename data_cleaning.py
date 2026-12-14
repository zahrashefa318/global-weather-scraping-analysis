import pandas as pd
from thefuzz import process
import pycountry#pycountry contains its own reference database of standardized country and territory names and officially assigned 
                #country codes, based on the ISO 3166 standard.It does not guess country abbreviations from their first letters. Instead, it looks them up in its reference database.
import geonamescache
import re


africa_df=pd.read_csv("Africa.csv")
asia_df=pd.read_csv("Asia.csv")
australia_df=pd.read_csv("Australia.csv")
europe_df=pd.read_csv("Europe.csv")
north_america_df=pd.read_csv("North America.csv")
south_america_df=pd.read_csv("South America.csv")

#----Transformation by adding Continent and Temprature Category columns --------
africa_df["Continent"]="Africa"
asia_df["Continent"]="Asia"
australia_df["Continent"]="Australia"
europe_df["Continent"]="Europe"
north_america_df["Continent"]="North America"
south_america_df["Continent"]="South America"

#------------------------------------------Concating all data frames---------------------------------------------------
world_weather_df=pd.concat([africa_df,asia_df,australia_df,europe_df,north_america_df,south_america_df],ignore_index=True)


def cleaning_data(world_weather_df):
    for col in ["City","Country","Continent"]:
                world_weather_df[col]=world_weather_df[col].str.strip().str.replace(r"\s+"," ",regex=True).str.lower()
                
    #---------------------------------------Checking and Handling Missing Values -------------------------------------------
    print(world_weather_df.isna().sum())
    
    # -------Hundle text missing values-------------------
    place_holders=("", "null", "nan", "n/a","none", "missing", "not available", "unknown")

    def replace_placeholder(x):
        if isinstance(x,str) and x.lower().strip() in place_holders:
            return pd.NA
        return x

    world_weather_df=world_weather_df.map(replace_placeholder)
    world_weather_df=world_weather_df.dropna(subset=["City","Country","Continent"])

    
    #----------------------------------------Data Standardization and Consistency---------------------------------------
    #----------Country----------------
    valid_countries=[c.name for c in pycountry.countries]
    valid_countries.append("Kosovo")
    country_aliases = {"cote d'ivoire (ivory coast)": "CI","turkey": "TR","us minor outlying islands": "UM", "cocos islands": "CC"}
    def correct_country(country):
        if country.lower() in country_aliases:
            code = country_aliases[country.lower()]
            return pycountry.countries.lookup(code).name
        
        if not country in valid_countries:
            try:
                return pycountry.countries.lookup(country).name
            except LookupError:

                match=process.extractOne(country,valid_countries)
                if match and match[1]>=90:
                    return match[0]
        return country
    # apply the correct_country function on the dataset
    world_weather_df["Country"]=world_weather_df["Country"].map(correct_country)


    #---------City------------------
    gc = geonamescache.GeonamesCache()
    all_cities=gc.get_cities() # get_cities() retruns a dictionary of dictionaries that each inner dictionary represents a city.
    def correct_city(row):
        country=row["Country"]
        city=row["City"]
        if country.lower()=="kosovo":
            country_code="XK"
        # Try to get the country's ISO code to knwo what country the city belongs
        else:
            try:
                country_code=pycountry.countries.lookup(country).alpha_2
            except LookupError:
                print(f"No country code found for city:{city}")
                return city 
        cities_for_country=[c for c in all_cities.values() if c["countrycode"]==country_code]
        for c in cities_for_country:
            if city.lower() == c["name"].lower():
                return c["name"]
        # Check for abbreviations and alternatives , matches variable is a set.
        matches={c["name"] for c in cities_for_country if city.lower() in [alternate_names.lower() for alternate_names in  c["alternatenames"]]}
        if len(matches)==1:
            return next(iter(matches))
        if len(matches)> 1:
            print(f"There are theses matches :{matches} for city:{city}")
            return city
        # Now perform fuzz match for possible spelling mistakes if non of the above conditions met after having country code and valid cities for that country.
        city_names=[c["name"] for c in cities_for_country]
        if not city_names:
            return city
        fuzz_match=process.extractOne(city,city_names)
        if fuzz_match and fuzz_match[1]>=90:
            print(f"City corrected: {city} -> {fuzz_match[0]}")
            return fuzz_match[0]
    
        
        return city
    
    #apply the correct_city function on the dataset
    world_weather_df["City"]=world_weather_df.apply(correct_city,axis=1)


    #---------Temperature-------------------
    def correct_temperature(row):
        temp=row["Temperature"]
        if not re.fullmatch(r"-?\d+(\.\d+)?\s*°F",str(temp)):
            temp=pd.NA
            row["Temperature"]=temp
        return row
    
    #apply correct_temperature function on the dataset
    world_weather_df=world_weather_df.apply(correct_temperature,axis=1)


    #---------Wind-------------------
    def correct_wind(row):
        wind=row["Wind"]
        if not re.fullmatch(r"\d+(\.\d+)?\s*mph",str(wind)):
            wind=pd.NA
            row["Wind"]=wind
        return row

    #apply the correct_wind function on the dataset
    world_weather_df=world_weather_df.apply(correct_wind,axis=1)


    #--------------------------------------------Transormations-----------------------------------------------------

    #--------Transforming Temperature column from string to integer-------

    print(world_weather_df["Temperature"].dtype)
    def get_only_number(temp_string):
        if pd.isna(temp_string):
            return None
        tem_num=temp_string.replace("°F","").strip()
        tem_num=float(tem_num)
        return tem_num

    #apply the get_onlynumber function on the dataset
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
        win_num=float(win_num)
        return win_num

    #apply the get_only_number_wind function on the dataset
    world_weather_df["Wind"]=world_weather_df["Wind"].map(get_only_number_wind)
    print(world_weather_df.head())

    #------------Adding new transformed column:Wind_Speed_Level------------
    world_weather_df["Wind_Speed_Level"]=pd.cut(world_weather_df["Wind"], bins=[-float("inf"), 5, 15, 25, 40, float("inf")],labels=["Calm", "Light", "Moderate", "Strong", "Very Strong"])
    

#----------------------------------------------------Drop Duplicates------------------------------------------------------------------
    
    print(world_weather_df.count())
    duplicated_rows=world_weather_df[world_weather_df.duplicated(subset=["City","Country","Continent"],keep=False)]
    print(f"The duplicated rows:{duplicated_rows}")

    #check for data completeness of each duplicated row so the most completed ones should not be dropped
    world_weather_df["Data_completeness"]=world_weather_df[["Temperature","Wind"]].notna().sum(axis=1)
    world_weather_df=world_weather_df.sort_values("Data_completeness",ascending=False,kind="stable")
    world_weather_df=world_weather_df.drop_duplicates(["City","Country","Continent"])
    world_weather_df=world_weather_df.drop(columns=["Data_completeness"])

    #Reset the index
    world_weather_df=world_weather_df.reset_index(drop=True)

    #-------------------------------------------Post cleaning data validation-----------------------------------------------
    print("Total records:", len(world_weather_df))

    print("Missing values:")
    print(world_weather_df.isna().sum())

    print("Remaining duplicate city identities:")
    print(world_weather_df.duplicated(subset=["City", "Country", "Continent"]).sum())

    print("Unrecognized countries:")
    print(world_weather_df.loc[~world_weather_df["Country"].isin(valid_countries),"Country"].unique())


    return world_weather_df

if __name__=="__main__":
    print(world_weather_df.head(3))
    print(world_weather_df.tail(3))
    cleaned_df=cleaning_data(world_weather_df)
    print(cleaned_df.head())