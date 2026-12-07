# --- ACTUALISATION - INDEPENDENT SECTION ---
def show_actualisation():
    import yfinance as yf
    st.markdown("---")
    st.markdown("### Market Update - 01 Oct to 07 Dec 2026")
    try:
        actu_df = yf.download("MOH.F", start="2026-10-01", end="2026-12-08", progress=False)
        actu_start_price = float(actu_df["Close"].iloc[0])
        actu_end_price = float(actu_df["Close"].iloc[-1])
        actu_evol = (actu_end_price - actu_start_price) / actu_start_price * 100
        c1, c2, c3 = st.columns(3)
        c1.metric("01 Oct 2026", f"${actu_start_price:.2f}")
        c2.metric("07 Dec 2026", f"${actu_end_price:.2f}")
        c3.metric("Evolution", f"{actu_evol:.2f}%")
        st.line_chart(actu_df["Close"])
    except:
        st.warning("Update not available")

show_actualisation()