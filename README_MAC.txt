WEATHER APPLICATION — MAC-FRIENDLY VERSION

This project is designed to run on macOS (Intel or Apple silicon) and keeps the weather forecasting + machine-learning workflow described in the supplied report. The interface uses a clean light appearance with rounded cards and readable spacing.

FEATURES
• Search for a city and view current weather
• Temperature, feels-like temperature, humidity, and wind speed
• Hourly forecast trends with selectable weather metrics
• Daily forecast table and CSV export
• Bundled 1,500-row sample weather dataset (no upload required)
• Optionally upload your own historical weather CSV data
• Preprocess Date_Time and Location columns as described in the report
• Train and compare Linear Regression, Decision Tree, and Random Forest models
• Compare R², MAE, MSE, and RMSE; show actual-vs-predicted plot and correlation heatmap

RUN ON YOUR MAC
1. Install Python 3.11 or newer from https://www.python.org/downloads/macos/
2. Extract this ZIP.
3. Open Terminal and move into the extracted folder, for example:
   cd ~/Downloads/weather_application_mac
4. Run the launcher:
   chmod +x Run_on_Mac.command
   ./Run_on_Mac.command
5. Streamlit will open the app in your browser, normally at http://localhost:8501.

If macOS blocks the launcher, right-click Run_on_Mac.command and choose Open, or run these commands in Terminal:
   python3 -m venv .venv
   source .venv/bin/activate
   python -m pip install --upgrade pip
   python -m pip install -r requirements.txt
   python -m streamlit run app.py

DATA INCLUDED
The folder data/weather_data.csv contains 1,500 rows of synthetic demonstration weather data across five Indian cities. The ML section loads it automatically, so you do not need to upload a dataset. These rows are synthetic and are intended to demonstrate preprocessing, model training, metrics, and charts; they are not official historical observations. You can optionally upload your own CSV to replace the sample data.

INTERNET NOTE
Machine-learning training works offline using the bundled CSV. Live city lookup and current/hourly/daily forecasts use Open-Meteo and OpenStreetMap and therefore require an internet connection.
