import streamlit as st
import pandas as pd
import numpy as np
import requests
import plotly.express as px
from datetime import date

st.set_page_config(page_title="Tomorrow's Weather Forecast ML App", page_icon="☀️", layout="wide", initial_sidebar_state="expanded")

# macOS-friendly light appearance: clean spacing, rounded cards, and native-looking controls.
st.markdown("""
<style>
:root { color-scheme: light; }
.stApp { background: #f5f7fb; color: #1d2433; }
[data-testid="stHeader"] { background: rgba(245,247,251,.92); }
.block-container { max-width: 1440px; padding-top: 2rem; padding-bottom: 3rem; }
[data-testid="stSidebar"] { background: #ffffff; border-right: 1px solid #e5e9f2; }
[data-testid="stSidebar"] section { padding-top: 1.2rem; }
[data-testid="stMetric"] { background: #ffffff; border: 1px solid #e7ebf3; padding: 1.1rem 1.2rem; border-radius: 16px; box-shadow: 0 3px 14px rgba(27,39,70,.04); }
[data-testid="stMetricLabel"] { color: #68738a; }
[data-testid="stMetricValue"] { color: #17233b; }
.stButton > button, .stDownloadButton > button { border-radius: 10px; font-weight: 600; min-height: 2.65rem; }
.stTextInput input, .stSelectbox [data-baseweb="select"], .stFileUploader section { border-radius: 10px; }
[data-testid="stAlert"] { border-radius: 12px; }
[data-testid="stDataFrame"], [data-testid="stTable"] { border: 1px solid #e7ebf3; border-radius: 12px; overflow: hidden; }
h1 { letter-spacing: -0.035em; color: #17233b; }
h2, h3 { letter-spacing: -0.02em; color: #263653; }
small, .stCaption { color: #68738a; }
@media (prefers-color-scheme: dark) { .stApp { background: #f5f7fb; } }
</style>
""", unsafe_allow_html=True)

st.title("☀️ Tomorrow's Weather Forecast")
st.markdown("A clean, Mac-friendly dashboard for current conditions, forecasts, and machine-learning model analysis.")
st.caption("Powered by Open-Meteo weather data and OpenStreetMap geocoding. An internet connection is required.")

with st.sidebar:
    st.header("⚙️ Configuration")
    city = st.text_input("Enter a city", value="Delhi")
    forecast_days = st.slider("Forecast days", min_value=1, max_value=7, value=5)
    st.markdown("---")
    st.subheader("Machine Learning")
    st.write("A sample historical dataset is included, so the ML section works without uploading a file.")
    uploaded = st.file_uploader("Optional: use your own weather CSV", type=["csv"])

@st.cache_data(ttl=1800, show_spinner=False)
def geocode(place):
    response = requests.get(
        "https://nominatim.openstreetmap.org/search",
        params={"q": place, "format": "jsonv2", "limit": 1},
        headers={"User-Agent": "WeatherApplicationStudentProject/1.0"},
        timeout=15,
    )
    response.raise_for_status()
    result = response.json()
    if not result:
        return None
    return {"name": result[0].get("display_name", place), "lat": float(result[0]["lat"]), "lon": float(result[0]["lon"])}

@st.cache_data(ttl=900, show_spinner=False)
def get_weather(lat, lon, days):
    response = requests.get(
        "https://api.open-meteo.com/v1/forecast",
        params={
            "latitude": lat, "longitude": lon,
            "current": "temperature_2m,relative_humidity_2m,apparent_temperature,precipitation,weather_code,wind_speed_10m",
            "hourly": "temperature_2m,relative_humidity_2m,precipitation_probability,wind_speed_10m",
            "daily": "weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max,wind_speed_10m_max",
            "forecast_days": days, "timezone": "auto"
        }, timeout=20
    )
    response.raise_for_status()
    return response.json()

def describe_code(code):
    codes = {
        0:"Clear sky", 1:"Mainly clear", 2:"Partly cloudy", 3:"Overcast",
        45:"Fog", 48:"Depositing rime fog", 51:"Light drizzle", 53:"Moderate drizzle",
        55:"Dense drizzle", 61:"Slight rain", 63:"Moderate rain", 65:"Heavy rain",
        71:"Slight snow", 73:"Moderate snow", 75:"Heavy snow", 80:"Rain showers",
        81:"Moderate rain showers", 82:"Violent rain showers", 95:"Thunderstorm",
        96:"Thunderstorm with hail", 99:"Thunderstorm with heavy hail"
    }
    try:
        return codes.get(int(code), "Weather conditions")
    except (TypeError, ValueError):
        return "Weather conditions"

if st.button("Get Weather", type="primary") or "weather_payload" not in st.session_state:
    if not city.strip():
        st.warning("Please enter a city name.")
    else:
        try:
            with st.spinner("Finding location and retrieving forecast..."):
                place = geocode(city.strip())
                if not place:
                    st.session_state.pop("weather_payload", None)
                    st.error("City not found. Please check the spelling and try again.")
                else:
                    payload = get_weather(place["lat"], place["lon"], forecast_days)
                    st.session_state["weather_payload"] = {"place": place, "payload": payload, "city": city.strip()}
        except requests.RequestException as exc:
            st.error(f"Could not retrieve weather data. Check your internet connection and try again. Details: {exc}")

if "weather_payload" in st.session_state:
    saved = st.session_state["weather_payload"]
    place, data = saved["place"], saved["payload"]
    current = data.get("current", {})
    st.subheader(f"📍 Weather in {saved['city']}")
    st.caption(place["name"])
    c1,c2,c3,c4 = st.columns(4)
    c1.metric("Temperature", f"{current.get('temperature_2m','—')} °C")
    c2.metric("Feels like", f"{current.get('apparent_temperature','—')} °C")
    c3.metric("Humidity", f"{current.get('relative_humidity_2m','—')}%")
    c4.metric("Wind speed", f"{current.get('wind_speed_10m','—')} km/h")
    st.info(f"Current conditions: **{describe_code(current.get('weather_code'))}**  ·  Updated: {current.get('time','—')}")
    hourly = data.get("hourly", {})
    if hourly.get("time"):
        hourly_df = pd.DataFrame({
            "Time": pd.to_datetime(hourly["time"]),
            "Temperature (°C)": hourly.get("temperature_2m", []),
            "Humidity (%)": hourly.get("relative_humidity_2m", []),
            "Precipitation probability (%)": hourly.get("precipitation_probability", []),
            "Wind speed (km/h)": hourly.get("wind_speed_10m", [])
        })
        st.subheader("📈 Forecast trends")
        parameter = st.selectbox("Choose a weather parameter", ["Temperature (°C)", "Humidity (%)", "Precipitation probability (%)", "Wind speed (km/h)"])
        chart = px.line(hourly_df, x="Time", y=parameter, markers=True, title=f"{parameter} over the forecast period")
        chart.update_layout(margin=dict(l=10,r=10,t=50,b=10))
        st.plotly_chart(chart, use_container_width=True)
    daily = data.get("daily", {})
    if daily.get("time"):
        daily_df = pd.DataFrame({
            "Date": daily["time"],
            "Weather": [describe_code(x) for x in daily.get("weather_code", [])],
            "Maximum temperature (°C)": daily.get("temperature_2m_max", []),
            "Minimum temperature (°C)": daily.get("temperature_2m_min", []),
            "Max precipitation probability (%)": daily.get("precipitation_probability_max", []),
            "Maximum wind speed (km/h)": daily.get("wind_speed_10m_max", [])
        })
        st.subheader("🗓️ Daily forecast")
        st.dataframe(daily_df, use_container_width=True, hide_index=True)
        st.download_button("Download forecast CSV", daily_df.to_csv(index=False).encode("utf-8"), file_name="weather_forecast.csv", mime="text/csv")

st.markdown("---")
st.header("🤖 Machine Learning Model Evaluation")
st.write("This section follows the report's Linear Regression, Decision Tree, and Random Forest comparison workflow. A bundled sample dataset is loaded automatically; upload your own CSV only if you want to replace it.")
try:
    if uploaded is not None:
        df = pd.read_csv(uploaded)
        dataset_label = "Your uploaded dataset"
    else:
        df = pd.read_csv("data/weather_data.csv")
        dataset_label = "Bundled sample dataset — synthetic demonstration data, not official observations"
    st.caption(dataset_label)
    st.subheader("Dataset preview")
    st.dataframe(df.head(8), use_container_width=True, hide_index=True)
    if "Date_Time" in df.columns:
        df["Date_Time"] = pd.to_datetime(df["Date_Time"], errors="coerce")
        df["Hour"] = df["Date_Time"].dt.hour
        df["DayOfWeek"] = df["Date_Time"].dt.dayofweek
        df["Month"] = df["Date_Time"].dt.month
        df = df.drop(columns=["Date_Time"])
    if "Location" in df.columns:
        df = pd.get_dummies(df, columns=["Location"], drop_first=True, dtype=int)
    df = df.replace([np.inf, -np.inf], np.nan).dropna()
    numeric_cols = df.select_dtypes(include=np.number).columns.tolist()
    default_target = "Temperature_C" if "Temperature_C" in numeric_cols else (numeric_cols[0] if numeric_cols else None)
    if default_target:
        target = st.selectbox("Select target variable (Y)", numeric_cols, index=numeric_cols.index(default_target))
        features = [x for x in numeric_cols if x != target]
        if features and len(df) >= 10:
            chosen = st.multiselect("Models to train", ["Linear Regression", "Decision Tree", "Random Forest"], default=["Linear Regression", "Decision Tree", "Random Forest"])
            if st.button("Train and compare models", type="primary"):
                if not chosen:
                    st.warning("Select at least one model to train.")
                else:
                    from sklearn.model_selection import train_test_split
                    from sklearn.linear_model import LinearRegression
                    from sklearn.tree import DecisionTreeRegressor
                    from sklearn.ensemble import RandomForestRegressor
                    from sklearn.metrics import r2_score, mean_absolute_error, mean_squared_error
                    X_train, X_test, y_train, y_test = train_test_split(df[features], df[target], test_size=0.2, random_state=42)
                    models = {
                        "Linear Regression": LinearRegression(),
                        "Decision Tree": DecisionTreeRegressor(random_state=42),
                        "Random Forest": RandomForestRegressor(random_state=42, n_estimators=50, n_jobs=-1)
                    }
                    results = []
                    best_name, best_model, best_r2 = None, None, -np.inf
                    for name in chosen:
                        model = models[name]
                        model.fit(X_train, y_train)
                        pred = model.predict(X_test)
                        r2 = r2_score(y_test, pred) if len(y_test) > 1 else float("nan")
                        mse = mean_squared_error(y_test, pred)
                        results.append({"Model":name, "R2 Score":r2, "MAE":mean_absolute_error(y_test,pred), "MSE":mse, "RMSE":float(np.sqrt(mse))})
                        if np.isfinite(r2) and r2 > best_r2:
                            best_name, best_model, best_r2 = name, model, r2
                    st.dataframe(pd.DataFrame(results).sort_values("R2 Score", ascending=False), use_container_width=True, hide_index=True)
                    if best_model is not None:
                        st.success(f"Best model by R² score: {best_name}")
                        pred = best_model.predict(X_test)
                        scatter = px.scatter(x=y_test, y=pred, labels={"x":f"Actual {target}", "y":f"Predicted {target}"}, title="Actual vs. predicted")
                        st.plotly_chart(scatter, use_container_width=True)
                    corr = df[numeric_cols].corr(numeric_only=True)
                    st.plotly_chart(px.imshow(corr, text_auto=False, title="Feature correlation heatmap"), use_container_width=True)
        else:
            st.warning("The dataset needs at least 10 complete rows and at least one numeric feature besides the target.")
    else:
        st.error("No numeric columns found in the dataset.")
except Exception as exc:
    st.error(f"Could not process the dataset: {exc}")

st.caption("Note: Forecast data comes from Open-Meteo. Weather conditions are informational and may change.")
