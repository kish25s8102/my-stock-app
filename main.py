
import streamlit as st
import yfinance as yf
import plotly.graph_objects as go
from datetime import datetime, timedelta

# ==========================================
# 1. 페이지 기본 설정
# ==========================================

st.set_page_config(
    page_title="오늘의 주식 탐험",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ==========================================
# 2. 따뜻한 톤의 CSS 디자인
# ==========================================

st.markdown("""
<style>
    /* 전체 배경 */
    .stApp {
        background-color: #FFF9F2;
        color: #49382D;
    }

    /* 기본 컨테이너 */
    .block-container {
        padding-top: 2.5rem;
        padding-bottom: 3rem;
        max-width: 1100px;
    }

    /* 제목 */
    h1 {
        color: #593D2B !important;
        font-weight: 800 !important;
        letter-spacing: -1.5px;
    }

    h2, h3 {
        color: #704C35 !important;
    }

    /* 설명 문구 */
    .subtitle {
        color: #967B68;
        font-size: 16px;
        margin-bottom: 25px;
    }

    /* 지표 카드 */
    div[data-testid="stMetric"] {
        background-color: #FFFFFF;
        border: 1px solid #F0E2D3;
        border-radius: 16px;
        padding: 22px 24px;
        box-shadow: 0 4px 12px rgba(100, 70, 40, 0.04);
    }

    div[data-testid="stMetricLabel"] {
        color: #967B68;
        font-size: 14px;
        font-weight: 600;
    }

    div[data-testid="stMetricValue"] {
        color: #593D2B;
        font-weight: 800;
    }

    /* 입력창 */
    div[data-testid="stTextInput"] input {
        background-color: #FFFFFF;
        border: 1px solid #EAD8C5;
        border-radius: 10px;
        padding: 12px;
        color: #593D2B;
    }

    /* 버튼 */
    div.stButton > button {
        background-color: #D98250;
        color: white;
        border: none;
        border-radius: 10px;
        padding: 10px 25px;
        font-weight: 700;
    }

    div.stButton > button:hover {
        background-color: #BD693D;
        color: white;
        border: none;
    }

    /* 안내 문구 */
    .info-box {
        background-color: #FFF0E2;
        border-left: 4px solid #D98250;
        border-radius: 8px;
        padding: 15px 18px;
        color: #79543C;
        margin: 15px 0;
    }

    /* 하단 안내 */
    .footer {
        text-align: center;
        color: #B39B87;
        font-size: 13px;
        margin-top: 45px;
    }

    /* 구분선 */
    hr {
        border-color: #F0E2D3;
    }
</style>
""", unsafe_allow_html=True)


# ==========================================
# 3. 데이터 조회 함수
# ==========================================

@st.cache_data(ttl=600)
def get_stock_data(ticker):
    """
    yfinance를 사용하여 최근 1년 주가 데이터를 가져옵니다.
    10분 동안 같은 종목을 다시 조회하면 캐시된 데이터를 사용합니다.
    """

    # 입력받은 종목 코드로 주식 객체 생성
    stock = yf.Ticker(ticker)

    # 최근 1년간의 주가 데이터 조회
    data = stock.history(period="1y", auto_adjust=True)

    # 데이터가 없는 경우 오류 반환
    if data.empty:
        return None, None

    # 종목 기본 정보 가져오기
    try:
        info = stock.info
        stock_name = info.get("longName") or info.get("shortName") or ticker
    except Exception:
        stock_name = ticker

    return data, stock_name


# ==========================================
# 4. 상단 제목 및 설명
# ==========================================

st.markdown(
    "<h1>📈 오늘의 주식 탐험</h1>",
    unsafe_allow_html=True
)

st.markdown(
    '<p class="subtitle">'
    '궁금한 주식의 지난 1년을 한눈에 살펴보세요. '
    '종목 코드를 입력하면 주가 흐름을 보여드려요 ☕'
    '</p>',
    unsafe_allow_html=True
)

st.markdown("---")


# ==========================================
# 5. 종목 코드 입력
# ==========================================

st.markdown("### 🔍 어떤 주식이 궁금하신가요?")

col1, col2 = st.columns([4, 1])

with col1:
    ticker = st.text_input(
        "종목 코드",
        value="005930.KS",
        placeholder="예: 005930.KS 또는 AAPL",
        label_visibility="collapsed"
    ).strip().upper()

with col2:
    search_button = st.button(
        "주식 조회하기",
        use_container_width=True
    )

# 처음 실행하거나 조회 버튼을 누른 경우 데이터 조회
if "last_ticker" not in st.session_state:
    st.session_state.last_ticker = ticker

if search_button:
    st.session_state.last_ticker = ticker

# 현재 조회할 종목 코드
current_ticker = st.session_state.last_ticker

st.markdown(
    '<div class="info-box">'
    '💡 <b>종목 코드 입력 팁</b><br>'
    '삼성전자: 005930.KS &nbsp; | &nbsp; '
    '애플: AAPL &nbsp; | &nbsp; '
    '마이크로소프트: MSFT'
    '</div>',
    unsafe_allow_html=True
)


# ==========================================
# 6. 주식 데이터 불러오기
# ==========================================

if not current_ticker:

    st.warning("종목 코드를 입력해주세요.")

else:

    with st.spinner("주식 데이터를 가져오고 있어요... ☕"):

        try:
            data, stock_name = get_stock_data(current_ticker)

            if data is None or data.empty:

                st.error(
                    "주가 데이터를 찾을 수 없습니다. "
                    "종목 코드를 다시 확인해주세요."
                )

            else:

                # ==========================================
                # 7. 현재가 및 1년 등락률 계산
                # ==========================================

                # 가장 최근 거래일 종가
                current_price = float(data["Close"].iloc[-1])

                # 1년 전 첫 거래일 종가
                first_price = float(data["Close"].iloc[0])

                # 1년 등락률 계산
                change_rate = (
                    (current_price - first_price) / first_price
                ) * 100

                # 전일 대비 등락액 계산
                if len(data) >= 2:
                    previous_price = float(data["Close"].iloc[-2])
                    daily_change = current_price - previous_price
                    daily_change_rate = (
                        daily_change / previous_price
                    ) * 100
                else:
                    daily_change = 0
                    daily_change_rate = 0

                # 통화 단위 확인
                currency = "원"

                if current_ticker.endswith((".KS", ".KQ")):
                    currency = "원"
                elif current_ticker.endswith(".T"):
                    currency = "엔"
                else:
                    currency = "USD"

                # 숫자 표시 형식
                if currency == "원":
                    price_text = f"{current_price:,.0f}원"
                    change_text = f"{daily_change:+,.0f}원"
                else:
                    price_text = f"{current_price:,.2f} {currency}"
                    change_text = f"{daily_change:+,.2f} {currency}"

                # ==========================================
                # 8. 종목명 및 지표 카드
                # ==========================================

                st.markdown("---")

                st.markdown(
                    f"### 🏢 {stock_name}"
                )

                st.caption(
                    f"종목 코드: {current_ticker} "
                    f"| 최근 거래일: {data.index[-1].strftime('%Y-%m-%d')}"
                )

                metric1, metric2, metric3 = st.columns(3)

                with metric1:
                    st.metric(
                        label="💰 현재가",
                        value=price_text,
                        delta=change_text
                    )

                with metric2:
                    st.metric(
                        label="📊 1년 등락률",
                        value=f"{change_rate:+.2f}%",
                        delta=f"{change_rate:+.2f}%"
                    )

                with metric3:
                    st.metric(
                        label="📅 조회 기간",
                        value="최근 1년",
                        delta=f"{len(data):,} 거래일"
                    )

                # ==========================================
                # 9. Plotly 주가 꺾은선 그래프
                # ==========================================

                st.markdown("---")
                st.markdown("### 📈 지난 1년간 주가 흐름")

                # 주가 그래프 생성
                fig = go.Figure()

                fig.add_trace(
                    go.Scatter(
                        x=data.index,
                        y=data["Close"],
                        mode="lines",
                        name="종가",
                        line=dict(
                            color="#D98250",
                            width=2.5
                        ),
                        fill="tozeroy",
                        fillcolor="rgba(217, 130, 80, 0.08)",
                        hovertemplate=(
                            "%{x|%Y-%m-%d}<br>"
                            "종가: %{y:,.2f}"
                            "<extra></extra>"
                        )
                    )
                )

                # 그래프 디자인 설정
                fig.update_layout(
                    height=480,
                    template="plotly_white",
                    paper_bgcolor="#FFF9F2",
                    plot_bgcolor="#FFFFFF",
                    margin=dict(
                        l=20,
                        r=20,
                        t=30,
                        b=20
                    ),
                    hovermode="x unified",
                    showlegend=False,
                    xaxis=dict(
                        title="날짜",
                        showgrid=False,
                        linecolor="#EAD8C5",
                        tickfont=dict(color="#967B68")
                    ),
                    yaxis=dict(
                        title=f"주가 ({currency})",
                        showgrid=True,
                        gridcolor="#F3EAE1",
                        tickfont=dict(color="#967B68"),
                        tickformat=",.0f"
                    ),
                    font=dict(
                        family="Arial, sans-serif",
                        color="#593D2B"
                    )
                )

                # 화면에 그래프 표시
                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

                # ==========================================
                # 10. 주가 데이터 테이블
                # ==========================================

                with st.expander("📋 최근 주가 데이터 확인하기"):

                    # 최근 거래일 10개 데이터 표시
                    recent_data = data.tail(10).copy()

                    recent_data = recent_data.reset_index()

                    # 표의 컬럼명을 한국어로 변경
                    recent_data = recent_data.rename(
                        columns={
                            "Date": "날짜",
                            "Datetime": "날짜",
                            "Open": "시가",
                            "High": "고가",
                            "Low": "저가",
                            "Close": "종가",
                            "Volume": "거래량"
                        }
                    )

                    st.dataframe(
                        recent_data,
                        use_container_width=True,
                        hide_index=True
                    )

                # ==========================================
                # 11. 투자 유의사항
                # ==========================================

                st.markdown("---")

                st.info(
                    "💡 **초보 투자자를 위한 안내**\n\n"
                    "- 현재가는 가장 최근 거래일의 종가입니다.\n"
                    "- 1년 등락률은 조회 기간의 첫 거래일 종가와 "
                    "최근 종가를 비교한 값입니다.\n"
                    "- 주가 데이터는 Yahoo Finance에서 제공하며 "
                    "실시간 시세가 아닐 수 있습니다.\n"
                    "- 이 서비스는 투자 참고용이며 "
                    "투자 권유가 아닙니다."
                )

        except Exception as e:

            st.error(
                f"데이터를 불러오는 중 문제가 발생했습니다: {e}"
            )

# ==========================================
# 12. 하단 푸터
# ==========================================

st.markdown(
    """
    <div class="footer">
        Made with ❤️ Streamlit & Yahoo Finance<br>
        주식 데이터 제공: Yahoo Finance (yfinance)
    </div>
    """,
    unsafe_allow_html=True
)
