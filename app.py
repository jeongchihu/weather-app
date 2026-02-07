import streamlit as st
import requests
from datetime import datetime
import urllib.parse  # 한글 변환을 위한 표준 라이브러리

# 1. API 키 설정
API_KEY = st.secrets["WEATHER_API_KEY"]

# 2. 레이아웃 설정
st.set_page_config(page_title="Global Weather Dash", layout="wide")

# 세션 상태 초기화
if 'selected_data' not in st.session_state:
    st.session_state.selected_data = None

# CSS 설정 (기존 레이아웃 유지)
st.markdown("""
    <style>
    [data-testid="column"]:nth-child(1) { max-height: 500px; overflow-y: auto; }
    .main-card {
        height: 480px; padding: 40px; border-radius: 30px;
        background: rgba(255, 255, 255, 0.3); backdrop-filter: blur(15px);
        text-align: center; border: 1px solid rgba(255, 255, 255, 0.5);
        display: flex; flex-direction: column; justify-content: center; color: #01213c;
    }
    .stButton>button {
        background-color: rgba(255, 255, 255, 0.2) !important;
        border: 1px solid rgba(255, 255, 255, 0.4) !important;
        color: #01213c !important; margin-bottom: 8px; height: 50px; font-weight: bold;
    }
    </style>
    """, unsafe_allow_html=True)

st.title("🌍 글로벌 날씨 대시보드")
user_input = st.text_input("도시 이름을 입력하세요 (예: 서울, 런던, 도쿄)", "서울")

# --- 한글 강제 인코딩 및 데이터 호출 ---
def get_weather_fixed(query):
    try:
        search_url = "http://api.weatherapi.com/v1/search.json"
        search_res = requests.get(search_url, params={
            "key": API_KEY,
            "q": query
        }).json()

        if not search_res:
            return None

        lat = search_res[0]['lat']
        lon = search_res[0]['lon']

        forecast_url = "http://api.weatherapi.com/v1/forecast.json"
        return requests.get(forecast_url, params={
            "key": API_KEY,
            "q": f"{lat},{lon}",
            "days": 2,
            "aqi": "no",
            "lang": "ko"
        }).json()

    except Exception as e:
        st.error(f"API 오류: {e}")
        return None


res = get_weather_fixed(user_input)

# 4. 화면 출력
if res and "forecast" in res:
    all_hours = res['forecast']['forecastday'][0]['hour'] + res['forecast']['forecastday'][1]['hour']
    current_time = datetime.now()
    upcoming_hours = [h for h in all_hours if datetime.strptime(h['time'], '%Y-%m-%d %H:%M') > current_time][:6]

    col1, col2 = st.columns([1, 2])

    with col1:
        st.subheader("⏰ 향후 6시간 예보")
        for i, hour_data in enumerate(upcoming_hours):
            time_str = hour_data['time'].split(" ")[1]
            temp = hour_data['temp_c']
            cond = hour_data['condition']['text']
            rain_chance = hour_data.get('chance_of_rain', 0)
            
            if st.button(f"{time_str} | {cond} | {temp}°C (💧{rain_chance}%)", key=f"btn_{i}", use_container_width=True):
                st.session_state.selected_data = hour_data
                st.rerun()

    with col2:
        display_data = st.session_state.selected_data if st.session_state.selected_data else res['current']
        cond_text = display_data['condition']['text']
        
        bg_color = "#87CEEB"
        if "비" in cond_text: bg_color = "#455A64"
        elif "흐림" in cond_text or "구름" in cond_text: bg_color = "#90A4AE"
        
        st.markdown(f"""
            <style> .stApp {{ background: {bg_color}; transition: 0.6s; }} </style>
            <div class="main-card">
                <h2 style="margin:0;">{res['location']['name']}</h2>
                <p style="opacity:0.7;">{res['location']['country']} | {res['location']['region']}</p>
                <hr style="border:0.5px solid rgba(0,0,0,0.1); margin:20px 0;">
                <p>{display_data.get('time', '현재 실시간')} 기준</p>
                <h1 style="font-size: 5.5rem; margin:0;">{display_data['temp_c']}°C</h1>
                <h2>{cond_text}</h2>
                <div style="display: flex; justify-content: center; gap: 20px; margin-top: 15px;">
                    <div style="background:rgba(255,255,255,0.2); padding:10px 20px; border-radius:15px;">💧 습도: {display_data['humidity']}%</div>
                    <div style="background:rgba(255,255,255,0.2); padding:10px 20px; border-radius:15px;">💨 풍속: {display_data['wind_kph']}km/h</div>
                </div>
            </div>
            """, unsafe_allow_html=True)
        
        if st.session_state.selected_data:
            if st.button("⏪ 실시간 현재 날씨 보기", use_container_width=True):
                st.session_state.selected_data = None
                st.rerun()
else:
    st.error(f"'{user_input}' 정보를 찾을 수 없습니다. (인코딩 시도 완료)")