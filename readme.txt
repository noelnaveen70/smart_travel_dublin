================================================================================
  SMART TRAVEL INSIGHTS FOR DUBLIN
  Integrating Transport, Weather, Bike-Share and Holidays
================================================================================
  NCI Masters in Science in Data Analytics
  Module  : Analytics Programming & Data Visualisation
  Type    : Team Project (70%)
  Semester: 1, 2026/27
  Due     : 6rd May 2026
================================================================================


--------------------------------------------------------------------------------
  WHAT IS THIS PROJECT?
--------------------------------------------------------------------------------

This project builds a complete data analytics pipeline for Dublin, Ireland,
integrating four real-world datasets to answer four research questions about
multimodal urban transport patterns.

DATASETS USED:
  1. GTFS Transit Feed     -- Bus, LUAS, DART schedules from Transport for Ireland
  2. Weather Data          -- Hourly weather for Dublin, full year 2026 (ERA5 API)
  3. Dublin Bikes          -- 116 bike-share stations (JCDecaux GBFS API)
  4. Public Holidays       -- Irish public holidays 2026 (Nager.Date API)

RESEARCH QUESTIONS:
  RQ1 -- How does bike-share station demand relate to transit stop activity?
  RQ2 -- Does weather impact multimodal travel patterns?
  RQ3 -- How do public holidays affect transport service availability?
  RQ4 -- Which areas of Dublin have the best multimodal transport coverage?

TECHNOLOGY STACK:
  - Python 3.10
  - MongoDB  (non-relational raw storage)
  - PostgreSQL (relational analytical storage)
  - Matplotlib / Seaborn (16 static visualisations)
  - Streamlit / Plotly (interactive dashboard)

KEY FINDINGS:
  - Bus dominates Dublin transit (96.9% of all scheduled trips)
  - 44.4% of Dublin Bike stations have "Excellent" multimodal coverage
  - Precipitation is the strongest weather variable (r = -0.77 with cycling score)
  - Public holidays record 13.6% MORE bike trips than normal days
  - O'Connell Street Upper is Dublin's busiest stop (14,588 scheduled trips)


--------------------------------------------------------------------------------
  PROJECT FOLDER STRUCTURE
--------------------------------------------------------------------------------

  smart_travel_dublin/
  |
  |
  |-- 01_data_collection_mongodb.ipynb    <-- Run FIRST
  |-- 02_etl_pipeline.ipynb               <-- Run SECOND
  |-- 03_analysis_visualisation.ipynb     <-- Run THIRD
  |-- 04_dashboard.ipynb                  <-- Run FOURTH (optional)
  |
  |-- data/
  |   |-- raw/                                <-- Put your 6 CSV files here
  |       |-- routes.csv
  |       |-- trips.csv
  |       |-- stop_times.csv
  |       |-- stops.csv
  |       |-- calendar.csv
  |       |-- calendar_dates.csv
  |
  |-- report_assets/                          <-- 16 figures saved here after Notebook 3
  |-- dashboard.py                            <-- Streamlit dashboard (run separately)
  |-- requirements.txt                        <-- All Python libraries
  |-- README.txt                              <-- This file


--------------------------------------------------------------------------------
  REQUIRED LIBRARIES
--------------------------------------------------------------------------------

  All libraries are listed in requirements.txt.
  Install everything with one command:

      pip install -r requirements.txt

  Full list:
  ----------
  pandas==2.2.0
  numpy==1.26.4
  pymongo==4.6.1
  psycopg2-binary==2.9.9
  sqlalchemy==2.0.27
  matplotlib==3.8.2
  seaborn==0.13.2
  scipy==1.12.0
  plotly==5.18.0
  streamlit==1.31.0
  requests==2.31.0
  jupyter==1.0.0
  notebook==7.0.7
  Pillow==10.2.0


--------------------------------------------------------------------------------
  SYSTEM REQUIREMENTS
--------------------------------------------------------------------------------

  - Ubuntu 20.04 / 22.04 / 24.04 (or any Linux/macOS/Windows)
  - Python 3.10 or higher
  - MongoDB 7.0 (must be running before Notebook 1)
  - PostgreSQL 15 (must be running before Notebook 2)
  - Minimum 4 GB RAM recommended (stop_times.csv is large)
  - Internet connection (for API calls in Notebook 1)


--------------------------------------------------------------------------------
  SETUP INSTRUCTIONS (Ubuntu)
--------------------------------------------------------------------------------

  STEP 1 -- Update system and install Python
  ------------------------------------------
      sudo apt update && sudo apt upgrade -y
      sudo apt install -y python3 python3-pip python3-venv python3-dev


  STEP 2 -- Install and start MongoDB
  ------------------------------------
      curl -fsSL https://www.mongodb.org/static/pgp/server-7.0.asc | \
        sudo gpg -o /usr/share/keyrings/mongodb-server-7.0.gpg --dearmor

      echo "deb [ arch=amd64,arm64 signed-by=/usr/share/keyrings/mongodb-server-7.0.gpg ] \
        https://repo.mongodb.org/apt/ubuntu jammy/mongodb-org/7.0 multiverse" | \
        sudo tee /etc/apt/sources.list.d/mongodb-org-7.0.list

      sudo apt update && sudo apt install -y mongodb-org
      sudo systemctl start mongod
      sudo systemctl enable mongod

      -- Verify MongoDB is running:
      sudo systemctl status mongod


  STEP 3 -- Install and start PostgreSQL
  ----------------------------------------
      sudo apt install -y postgresql postgresql-contrib
      sudo systemctl start postgresql
      sudo systemctl enable postgresql

      -- Set password to "postgres":
      sudo -u postgres psql -c "ALTER USER postgres PASSWORD 'postgres';"

      -- Create the project database:
      sudo -u postgres psql -c "CREATE DATABASE dublin_transit;"

      -- Verify:
      sudo -u postgres psql -c "\l"


  STEP 4 -- Create Python virtual environment
  --------------------------------------------
      cd smart_travel_dublin
      python3 -m venv venv
      source venv/bin/activate


  STEP 5 -- Install all Python libraries
  ----------------------------------------
      pip install -r requirements.txt


  STEP 6 -- Place your CSV files
  --------------------------------
      Copy all 6 GTFS CSV files into the data/raw/ folder:

      data/raw/routes.csv
      data/raw/trips.csv
      data/raw/stop_times.csv
      data/raw/stops.csv
      data/raw/calendar.csv
      data/raw/calendar_dates.csv

      Download from: https://www.transportforireland.ie/transitData/PT_Data.html


--------------------------------------------------------------------------------
  HOW TO RUN THE PROJECT
--------------------------------------------------------------------------------

  Every time you start a new session, activate the virtual environment first:

      cd smart_travel_dublin
      source venv/bin/activate


  STEP 1 -- Launch Jupyter
  -------------------------
      jupyter notebook

      This opens your browser at http://localhost:8888
      Navigate to the notebooks/ folder.


  STEP 2 -- Run Notebook 01 (Data Collection + MongoDB)
  -------------------------------------------------------
      File: notebooks/01_data_collection_mongodb.ipynb

      What it does:
        - Loads all 6 GTFS CSV files into MongoDB
        - Fetches full-year 2026 weather from Open-Meteo API
        - Fetches Dublin Bike station data from JCDecaux GBFS API
        - Fetches Irish public holidays from Nager.Date API
        - Stores everything in MongoDB database: smart_travel_dublin_raw

      How to run:
        Open the notebook -> Kernel -> Restart & Run All
        Wait for it to fully finish (~2-3 minutes)

      Expected output at the end:
        DATABASE: smart_travel_dublin_raw
        routes         :      411 documents
        trips          :  195,997 documents
        stop_times     :  7,071,601 documents
        ...
        Notebook 1 complete


  STEP 3 -- Run Notebook 02 (ETL Pipeline)
  -----------------------------------------
      File: notebooks/02_etl_pipeline.ipynb

      What it does:
        - Extracts all data from MongoDB
        - Cleans and transforms it (GTFS time parsing, Dublin bounding box filter,
          feature engineering, Haversine distance, cycling score, demand pressure)
        - Loads 12 structured tables into PostgreSQL (dublin_transit database)

      How to run:
        Open the notebook -> Kernel -> Restart & Run All
        Wait for it to fully finish (~5-15 minutes, stop_times is large)

      Expected output at the end:
        routes_clean              :      411
        trips_clean               :  195,997
        stops_clean               :    4,977
        stop_times_clean          :7,071,601
        ...
        All data loaded into PostgreSQL


  STEP 4 -- Run Notebook 03 (Analysis + Visualisations)
  -------------------------------------------------------
      File: notebooks/03_analysis_visualisation.ipynb

      What it does:
        - Runs all analysis answering RQ1, RQ2, RQ3, RQ4
        - Generates 16 static figures saved to report_assets/
        - Prints key findings summary

      How to run:
        Open the notebook -> Kernel -> Restart & Run All
        Wait for it to fully finish (~1-2 minutes)

      Expected output:
        16 PNG files saved in report_assets/
        fig01_network_composition_rq1.png
        fig02_top_stops_rq1.png
        ... (up to fig16)
        Notebook 3 complete -- 16 figures saved


  STEP 5 -- Run the Streamlit Dashboard
  ---------------------------------------
      Option A: Run from terminal (recommended)
      ------------------------------------------
          cd smart_travel_dublin
          source venv/bin/activate
          streamlit run dashboard.py

          Open browser at: http://localhost:8501

      Option B: Run from Notebook 04
      --------------------------------
          File: notebooks/04_dashboard.ipynb
          Open the notebook -> run all cells -> last cell launches the server
          Open browser at: http://127.0.0.1:8050

      Dashboard has 5 tabs:
        Tab 1: RQ1 -- Network & Bikes
        Tab 2: RQ2 -- Weather Impact
        Tab 3: RQ3 -- Holidays
        Tab 4: RQ4 -- Multimodal Coverage
        Tab 5: Maps (bike stations + transit stops)

      To stop the dashboard: press Ctrl+C in the terminal




--------------------------------------------------------------------------------
  API INFORMATION
--------------------------------------------------------------------------------

  Open-Meteo ERA5 (Weather)
    URL    : https://archive-api.open-meteo.com/v1/era5
    Key    : NOT REQUIRED -- completely free
    Docs   : https://open-meteo.com/en/docs/historical-weather-api

  JCDecaux GBFS (Dublin Bikes)
    URL    : https://api.cyclocity.fr/contracts/dublin/gbfs/gbfs.json
    Key    : NOT REQUIRED -- completely free
    Docs   : https://developer.jcdecaux.com/#/gbfs?page=usage

  Nager.Date (Public Holidays)
    URL    : https://date.nager.at/api/v3/PublicHolidays/2026/IE
    Key    : NOT REQUIRED -- completely free
    Docs   : https://date.nager.at/


--------------------------------------------------------------------------------
  DATABASE CREDENTIALS (default)
--------------------------------------------------------------------------------

  MongoDB:
    URI      : mongodb://localhost:27017/
    Database : smart_travel_dublin_raw

  PostgreSQL:
    Host     : localhost
    Port     : 5432
    Database : dublin_transit
    Username : postgres
    Password : postgres

  To change credentials: update the CONFIG cell at the top of each notebook.

