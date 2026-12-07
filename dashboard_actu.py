import streamlit as st
import yfinance as yf
import pandas as pd
import hashlib

st.set_page_config(page_title="MOH - Blockchain Trading", layout="wide")

st.markdown("<h3 style='text-align:center; color:grey;'>Louis Vuitton (MOH.F) Adjusted Close Price & Daily Logarithmic Returns Distribution</h3>", unsafe_allow_html=True)

# --- DATA ---
@st.cache_data
def load_data():
    df = yf.download("MOH.F", start="2026-10-01", end="2026-12-08", progress=False)
    df = df.reset_index()
    # yfinance jdid kaydir MultiIndex
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = [c[0] for c in df.columns]
    df['Date_str'] = pd.to_datetime(df['Date']).dt.strftime('%Y-%m-%d')
    return df

df = load_data()

# --- SESSION STATE ---
if 'idx' not in st.session_state:
    st.session_state.idx = 5  # ybda b 5 jours
if 'portfolio' not in st.session_state:
    st.session_state.portfolio = 1000000.0

col1, col2 = st.columns([3, 1])
with col1:
    if st.button("🔴 Actualiser le marché (Jour suivant)", type="primary"):
        if st.session_state.idx < len(df)-1:
            st.session_state.idx += 1
with col2:
    if st.button("Réinitialiser (01/10/2026)"):
        st.session_state.idx = 5
        st.session_state.portfolio = 1000000.0
        st.rerun()

# --- CALCUL BLOCKCHAIN ---
rows = []
portfolio = 1000000.0
prev_hash = "0"*64

for i in range(1, st.session_state.idx+1):
    price = float(df['Close'].iloc[i])
    prev_price = float(df['Close'].iloc[i-1])
    ret = (price - prev_price) / prev_price * 100

    if ret < -1.5:
        decision = "EMERGENCY_SELL"
    elif ret > 0.8:
        decision = "BUY"
    else:
        decision = "HOLD"

    if decision == "BUY":
        portfolio = portfolio * (1 + ret/100 * 0.5)
    elif decision == "EMERGENCY_SELL":
        portfolio = portfolio * (1 + ret/100 * 0.2)

    block_str = f"{i+1}-{df['Date_str'].iloc[i]}-{decision}-{price}-{prev_hash}"
    block_hash = hashlib.sha256(block_str.encode()).hexdigest()
    prev_hash = block_hash

    rows.append({
        "Block #": i+1,
        "Date": df['Date_str'].iloc[i],
        "Decision": decision,
        "Price (€)": round(price, 3),
        "Portfolio ($)": round(portfolio, 2),
        "Block Hash (SHA-256)": block_hash[:18] + "..."
    })

last = rows[-1] if rows else {"Date": "-", "Decision": "-", "Price (€)": 0, "Portfolio ($)": 1000000}

st.markdown(f"""
<div style='background:#e8f5e9; padding:15px; border-radius:10px;'>
<b style='color:green;'>Date :</b> {last['Date']} | <b style='color:green;'>Décision :</b> {last['Decision']} | <b style='color:green;'>Prix :</b> €{last['Price (€)']} | <b style='color:green;'>Portfolio :</b> ${last['Portfolio ($)']:,.2f}
</div>
""", unsafe_allow_html=True)

st.markdown("---")
st.dataframe(pd.DataFrame(rows), use_container_width=True)
st.caption(f"Actualisation du 01/10/2026 au 07/12/2026 - Jour affiché : {st.session_state.idx} / {len(df)-1} - Cliquez sur Actualiser pour voir le jour suivant")
