# Global Weather Data Pipeline: Web Scraping, Data Analysis & SQLite

A Python-based data pipeline that collects weather data from approximately **50 pages** of [timeanddate.com/weather](https://www.timeanddate.com/weather/), saves the extracted records in CSV files, performs data cleaning and analysis using Pandas, and stores the processed information in related SQLite tables.

## Project overview

This project implements an extract, transform, and load (ETL) workflow:

1. **Web scraping:** Collect weather information using Selenium.
2. **CSV export:** Save the extracted information into separate regional and category-based CSV files.
3. **Data cleaning:** Identify and handle missing values, duplicates, and inconsistent data.
4. **Transformation and feature engineering:** Standardize measurements and generate new weather categories.
5. **Data analysis:** Summarize and wrangle the processed dataset.
6. **Relational database storage:** Organize the cleaned data into related SQLite tables with data-integrity constraints.

**Data source:** https://www.timeanddate.com/weather/

## Data pipeline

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
 Transformation, feature engineering,
 summarization and data wrangling
           |
           v
 SQLite relational database
           |
           v
 continents -> countries -> cities -> weathers
```

## Web scraping and CSV exports

The scraping process collects the following information from weather listings:

- City
- Country
- Temperature (°F)
- Wind speed (mph)
- Source region or category

Data is saved into seven CSV files:

```text
Africa.csv
Asia.csv
Australia.csv
Capitals.csv
Europe.csv
North America.csv
South America.csv
```
![alt text](image.png)

## Data cleaning and analysis

The CSV datasets are combined into a Pandas DataFrame and processed through these operations:

- **Data inspection:** Examine record counts, sample rows, data types, and missing values.
- **Duplicate removal:** Remove duplicate weather records based on geographic fields.
- **Missing-value handling:** Identify missing and placeholder values and handle incomplete measurements.
- **Data standardization:** Normalize country and city names using reference data and fuzzy matching.
- **Numeric transformation:** Convert temperature and wind-speed strings into numeric measurements.
- **Feature engineering:** Create `Temperature_Intensity` and `Wind_Speed_Level` columns using measurement ranges.
- **Summarization and wrangling:** Review data quality, select relevant fields, and prepare distinct entities for database loading.

![alt text](image-1.png)

## Relational database design

The processed records are organized in four related SQLite tables:

| Table | Description | Key columns |
| --- | --- | --- |
| `continents` | Stores continent records | `continent_id`, `continent_name` |
| `countries` | Stores countries and their continent relationships | `country_id`, `country_name`, `continent_id` |
| `cities` | Stores cities and their geographic relationships | `city_id`, `city_name`, `country_id` |
| `weathers` | Stores weather measurements and engineered categories | `weather_id`, `city_id`, `temperature`, `wind_speed`, `temperature_intensity`, `wind_speed_level` |

### Data integrity

SQLite tables use primary keys, foreign keys, unique constraints, and required-field constraints to maintain relationships and prevent unwanted duplicate records.

Foreign key enforcement is enabled through:

```sql
PRAGMA foreign_keys = ON;
```

Geographic names are mapped to their corresponding database IDs when records are prepared for insertion into related tables.

![alt text](image-2.png)

## Technologies used

- **Python** — data pipeline development
- **Selenium** — browser automation and web scraping
- **Pandas** — cleaning, transformation, analysis, and DataFrame operations
- **SQLite / `sqlite3`** — relational database management
- **thefuzz** — fuzzy text matching
- **pycountry** — country reference data
- **geonamescache** — geographic reference data
- **CSV** — exported scraped datasets

## Setup and execution

### 1. Clone the repository

```bash
git clone <repository-url>
cd <repository-folder>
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

### 4. Execute the pipeline

Run the web scraping script to generate the CSV files, followed by the data-cleaning and database-loading scripts. The known processing script names are:

```bash
python data_cleaning.py
python sql_quries.py
```

The database-loading script uses the cleaned data to populate the SQLite tables.

## Project outputs

- Seven CSV datasets containing scraped weather records
- Cleaned and transformed Pandas weather dataset
- Temperature-intensity and wind-speed-level categories
- SQLite database (`world_weather_db`) with related geographic and weather tables


## Project purpose

This project demonstrates practical skills in **web scraping, ETL pipelines, data cleaning, data transformation, feature engineering, data summarization, data wrangling, relational database design, and SQL data integrity**.
