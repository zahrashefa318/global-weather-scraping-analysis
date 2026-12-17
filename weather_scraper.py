from selenium import webdriver
from selenium.webdriver.chrome.service import Service as chromeService
from selenium.webdriver.common.by import By
from webdriver_manager.chrome import ChromeDriverManager
from selenium.common.exceptions import WebDriverException,TimeoutException
import time
import csv

driver=webdriver.Chrome(service=chromeService(ChromeDriverManager().install()))

url="https://www.timeanddate.com/weather/"

#  Retry loading a URL with increasing delays and return False if all attempts fail.
def retry_delay(driver,url,max_attempts=3):
    for attempt in range(1, max_attempts+1):
        try:
            driver.get(url)
            return True
        except (TimeoutException,WebDriverException) as e:
            if attempt< max_attempts:
                wait=2 * attempt
                time.sleep(wait)
            else:
                print(f"Giving up on url: {url} because of :{e}")
                return False


retry_delay(driver,url)

regions = ("Africa", "Asia", "Australia", "Capitals", "Europe", "North America", "South America")

# Extract URLs for regional and category-based weather pages.
continents=driver.find_elements(By.XPATH,"//li[@class='tad-link-list-item']//a")
continent_urls=[]
for c in continents:
    continent_urls.append(c.get_attribute("href"))

# Track visited URLs to avoid scraping the same page multiple times.
visited_urls=[]
for link,region in zip(continent_urls,regions):
    if  link in visited_urls:
        continue
    # Skip pages that cannot be loaded after multiple attempts.
    if not retry_delay(driver,link):
        continue
    visited_urls.append(link)
    continent_country_list=[]
    # Locate weather table rows containing city information.
    rows=driver.find_elements(By.XPATH,"//tr[td[contains(@class,'tad-weather-table__city-cell')]/a]")
    seen_cities=set()
    for r in rows:
        city=r.find_element(By.CSS_SELECTOR,'td.tad-weather-table__city-cell a').text
        country=r.find_element(By.CSS_SELECTOR,'td.tad-weather-table__country-cell').text
        # Use a composite key to avoid duplicate cities while preserving
        # cities with identical names in different countries.
        city_key=(city,country)
        if city_key in seen_cities:
            continue
        seen_cities.add(city_key)
         # Extract temperature and preserve unavailable measurements as empty values.
        temperature_element=r.find_elements(By.CSS_SELECTOR,'td.tad-weather-table__temperature-cell')
        if temperature_element:
            temperature = temperature_element[0].text
        else:
            temperature = ""
        # Extract wind speed and handle missing elements safely.
        wind_element=r.find_elements(By.CSS_SELECTOR,'td.tad-weather-table__wind-cell div.tad-weather-table__wind-cell-inner')
        if wind_element:
            wind=wind_element[0].text
        else:
            wind=""
         # Store the extracted weather information as a structured record.
        weather_dic={}
        weather_dic["City"]=city
        weather_dic["Country"]=country
        weather_dic["Temperature"]=temperature
        weather_dic["Wind"]=wind
        continent_country_list.append(weather_dic)
     # Introduce a delay between page requests to reduce server load.
    time.sleep(2)
    # Export the collected weather records into a separate CSV file for each region.
    with open(f"{region}.csv","w",newline="",encoding="utf-8") as file:
        writer=csv.DictWriter(file, fieldnames=["City","Country","Temperature","Wind"])
        writer.writeheader()
        writer.writerows(continent_country_list)

# Close the browser and release WebDriver resources.
driver.quit()
