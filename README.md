# Global Weather Data Pipeline & Interactive Analytics Dashboard

An end-to-end Python project that collects weather data from approximately **50 pages** of [timeanddate.com/weather](https://www.timeanddate.com/weather/), cleans and transforms the data using Pandas, stores structured records in a relational SQLite database, and presents interactive weather insights through Streamlit and Plotly.

## Live Dashboard

**[Global Weather Snapshot Explorer](https://global-weather-snapshot-explorer.streamlit.app/)**

Deployed on Streamlit Community Cloud, the dashboard enables users to explore recorded weather conditions across continents, countries, and cities.

## Project Overview

This project implements a complete Extract, Transform, Load (ETL) and data visualization workflow:

1. **Web scraping:** Collect weather information using Selenium.
2. **CSV export:** Save extracted records into CSV files.
3. **Data cleaning:** Handle missing values, duplicates, and inconsistent geographical names.
4. **Transformation and feature engineering:** Standardize measurements and generate weather categories.
5. **Data analysis:** Summarize, aggregate, and wrangle the processed dataset.
6. **Relational database storage:** Store cleaned records in related SQLite tables.
7. **Interactive visualization:** Present weather insights through a Streamlit dashboard.

**Data source:** https://www.timeanddate.com/weather/

## Data Pipeline

```text
Weather website (~50 pages)
           |
           v
 Selenium web scraping
           |
           v
 Regional CSV files
           |
           v
 Pandas data cleaning
           |
           v
 Transformation and feature engineering
           |
           v
 SQLite relational database
           |
           v
 SQL queries and aggregation
           |
           v
 Streamlit & Plotly dashboard
           |
           v
 Streamlit Community Cloud
```

## Web Scraping and CSV Exports

The scraping process collects:

- City
- Country
- Temperature (°F)
- Wind speed (mph)
- Source region or category

The regional data-processing pipeline uses six CSV datasets:

```text
Africa.csv
Asia.csv
Australia.csv
Europe.csv
North America.csv
South America.csv
```

![Web scraping and CSV exports](image.png)

## Data Cleaning and Analysis

The CSV datasets are combined into a Pandas DataFrame and processed through the following operations:

- **Data inspection:** Examine record counts, data types, missing values, and duplicates.
- **Missing-value handling:** Identify placeholders and preserve unavailable weather measurements.
- **Geographical standardization:** Normalize country and city names using reference databases, country codes, alternative names, manual aliases, and fuzzy matching.
- **Data validation:** Validate weather measurement formats using regular expressions.
- **Numeric transformation:** Convert temperature and wind-speed strings into numerical values.
- **Feature engineering:** Generate `Temperature_Intensity` and `Wind_Speed_Level` categories using custom measurement ranges.
- **Completeness-based deduplication:** Prioritize records with more complete weather measurements.
- **Post-cleaning validation:** Check remaining missing values, duplicate geographical identities, and unrecognized country names.

![Data cleaning and analysis](image-1.png)

## Relational Database Design

The processed records are organized into four related SQLite tables:

| Table | Description | Key columns |
| --- | --- | --- |
| `continents` | Continent records | `continent_id`, `continent_name` |
| `countries` | Countries and continent relationships | `country_id`, `country_name`, `continent_id` |
| `cities` | Cities and geographical relationships | `city_id`, `city_name`, `country_id`, `continent_id` |
| `weathers` | Weather measurements and engineered categories | `weather_id`, `city_id`, `temperature`, `wind_speed`, `temperature_intensity`, `wind_speed_level` |

### Data Integrity

Primary keys, foreign keys, unique constraints, and required-field constraints maintain database relationships and data integrity.

Foreign key enforcement is enabled through:

```sql
PRAGMA foreign_keys = ON;
```

Composite-key mapping combines city names, country IDs, and continent IDs to correctly associate weather records with geographical locations, including cities that share identical names across different countries.

![Relational database design](image-2.png)

## Interactive Dashboard — Global Weather Snapshot Explorer

The dashboard retrieves data directly from the SQLite database and provides interactive geographical weather analysis using SQL, Streamlit, and Plotly.

### Dashboard Features

- **Global overview:** Compare average temperature and wind speed across six continents.
- **Hierarchical exploration:** Navigate through continents, countries, and cities using interactive dropdowns.
- **Dynamic weather filtering:** Explore warm, cold, moderate, and windy locations within selected geographical regions.
- **Interactive bar charts:** Compare weather conditions among continents, countries within a continent, and cities within a country.
- **Color-coded donut chart:** Visualize continental temperature levels using continent labels and a temperature-category legend.
- **City-level insights:** Explore individual temperature and wind-speed measurements.
- **Weather classification criteria:** Provide descriptive guidance for interpreting weather categories.

![Global Weather Snapshot Explorer Dashboard](image-3.png)

### Data Scope and Limitations

The dashboard represents a **weather snapshot collected during a scraping session**, not live weather information or historical climate trends.

Regional averages are based on available measurements from recorded cities. Weather classifications use custom analytical criteria, and missing measurements are preserved rather than artificially generated.

## Technologies Used

| Technology | Purpose |
| --- | --- |
| Python | Application and data pipeline development |
| Selenium | Browser automation and web scraping |
| Pandas | Data cleaning, transformation, and analysis |
| SQLite / `sqlite3` | Relational database management |
| SQL | Data retrieval, joins, aggregation, and filtering |
| Streamlit | Interactive dashboard development |
| Plotly | Interactive data visualization |
| thefuzz | Fuzzy text matching |
| pycountry | Country reference data and ISO codes |
| geonamescache | Geographical reference data |
| Regular expressions | Weather measurement validation |
| Streamlit Community Cloud | Application deployment |

## Setup and Execution

### 1. Clone the repository

```bash
git clone https://github.com/zahrashefa318/global-weather-scraping-analysis
cd  global-weather-scraping-analysis
```

### 2. Create a virtual environment

**Windows PowerShell:**

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**macOS / Linux:**

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Execute the data pipeline

```bash
python weather_scraper.py
python data_cleaning.py
python sql_quries.py
```

The pipeline collects, cleans, transforms, and loads weather records into the SQLite database.

### 5. Run the dashboard locally

```bash
streamlit run app.py
```

The application reads the populated `world_weather.db` database.

### 6. Access the deployed dashboard

[Launch Global Weather Snapshot Explorer](https://global-weather-snapshot-explorer.streamlit.app/)

## Project Outputs

- Regional CSV datasets containing scraped weather records.
- Cleaned and transformed weather dataset.
- Engineered temperature and wind-speed categories.
- Relational SQLite database (`world_weather.db`).
- SQL-based geographical weather summaries.
- Interactive weather analytics dashboard.
- Publicly deployed Streamlit application.

## Project Purpose

This project demonstrates practical skills in **web scraping, ETL pipeline development, data quality management, feature engineering, relational database design, SQL analysis, interactive data visualization, and cloud deployment**.

It showcases the complete data lifecycle, transforming raw web data into structured, accessible, and interactive analytical insights.