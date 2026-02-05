import sqlite3
import streamlit as st
import json
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import time
import os

# --- Page Config ---
st.set_page_config(layout="wide", page_title="Sovereign Theater", page_icon="👑")

# Header
st.title("👑 The Sovereign Theater")

# --- Constants ---
MONITOR_PATH = "src/lab/monitor.json"
DB_PATH = r"D:\SovereignCanvas\arenaflows_v2_city\data\court_live\sovereign_court.db"

# --- Sidebar Navigation ---
st.sidebar.title("🏛️ Navigation")
page = st.sidebar.radio("Go to", ["🎭 Live Theater", "📚 Judicial Archive"])

if page == "🎭 Live Theater":
    st.markdown("### Live Simulation: Survival of the Fittest")
    
    # --- Data Loading ---
    if not os.path.exists(MONITOR_PATH):
        st.warning("Waiting for simulation to start...")
        time.sleep(1)
        st.rerun()

    try:
        with open(MONITOR_PATH, "r") as f:
            data = json.load(f)
    except Exception:
        time.sleep(1)
        st.rerun()

    prices_df = pd.DataFrame(data["history"])
    balance_df = pd.DataFrame(data["balance"])
    trades = data["trades"]

    # --- Dashboard Layout ---
    col1, col2, col3 = st.columns(3)
    current_price = prices_df.iloc[-1]["price"] if not prices_df.empty else 0
    current_bal = balance_df.iloc[-1]["usdt"] if not balance_df.empty else 3000
    pnl_pct = ((current_bal - 3000) / 3000) * 100

    col1.metric("Market Price", f"${current_price:,.2f}")
    col2.metric("Portfolio Balance", f"${current_bal:,.2f}", f"{pnl_pct:.2f}%")
    col3.metric("Active Judges", len(data["weights"]), f"Trades: {len(trades)}")

    # Charts and Tables
    st.subheader("⚖️ Judge Evolution (Survival of the Fittest)")
    weights_df = pd.DataFrame()
    if "time" in prices_df.columns:
         limit = len(prices_df)
         for j, w_list in data["weights"].items():
             curr_len = len(w_list)
             if curr_len < limit:
                 last_val = w_list[-1] if curr_len > 0 else 1.0
                 padding = [last_val] * (limit - curr_len)
                 final_list = w_list + padding
                 weights_df[j] = final_list[-limit:]
             else:
                 weights_df[j] = w_list[-limit:]
             
         weights_df["time"] = prices_df["time"].values[-len(weights_df):]
         fig_w = px.line(weights_df, x="time", y=list(data["weights"].keys()), title="Judge Authority (Weight)")
         fig_w.add_hline(y=0.5, line_dash="dash", line_color="red", annotation_text="BAN THRESHOLD (0.5)")
         st.plotly_chart(fig_w, key="evolution_chart", use_container_width=True)

    st.subheader("📉 Market Action")
    if not prices_df.empty:
        fig = go.Figure()
        
        # 1. Candlestick Trace
        if all(col in prices_df.columns for col in ["open", "high", "low", "close"]):
            fig.add_trace(go.Candlestick(
                x=prices_df["time"], 
                open=prices_df["open"], 
                high=prices_df["high"], 
                low=prices_df["low"], 
                close=prices_df["close"], 
                name='Price'
            ))
            
            # --- SwingMACD Logic ---
            try:
                from src.libraries.indicators.swingmacd.swingmacd_v10 import SwingMACD_v10
                sm = SwingMACD_v10()
                # We need a copy with OHLC for calculation
                sm_results = sm.calculate(prices_df)
                
                # Filter results for valid swings
                swings = [r for r in sm_results if r['price_at_swing'] is not None]
                
                if swings:
                    swing_times = [s['timestamp'] for s in swings]
                    swing_prices = [s['price_at_swing'] for s in swings]
                    # Since Plotly doesn't easily support variable segment colors in a single trace for line points,
                    # we'll use a trick: Plot the points and discrete lines if needed, or just the connecting line with markers.
                    # Actually, the user asked for "the line between them with the same color".
                    # This implies segments.
                    
                    for i in range(len(swings) - 1):
                        s1 = swings[i]
                        s2 = swings[i+1]
                        # Use the color of s2 (the one that 'ended' the move) or s1
                        # Typically the color reflects the move TO s2.
                        fig.add_trace(go.Scatter(
                            x=[s1['timestamp'], s2['timestamp']],
                            y=[s1['price_at_swing'], s2['price_at_swing']],
                            mode='lines+markers',
                            line=dict(color=s2['color'], width=2),
                            marker=dict(size=8, symbol='diamond'),
                            name=f"Swing {s2['swing_type']}",
                            showlegend=False
                        ))
            except Exception as e:
                st.error(f"SwingMACD Error: {e}")
            
            fig.update_layout(xaxis_rangeslider_visible=False)
        else:
            fig.add_trace(go.Scatter(x=prices_df["time"], y=prices_df["price"], mode='lines', name='Price'))
        
        st.plotly_chart(fig, key="market_chart", use_container_width=True)

    # 4. Judge Scorecard
    st.subheader("🏛️ Judge Scorecard (Performance Report)")
    if trades:
        scorecard = {}
        latest_weights = {k: v[-1] if v else 1.0 for k, v in data["weights"].items()}
        for t in trades:
            j = t["judge"]
            pnl = t["pnl"]
            if j not in scorecard: scorecard[j] = {"Trades": 0, "Wins": 0, "Losses": 0, "PnL": 0.0}
            scorecard[j]["Trades"] += 1
            scorecard[j]["PnL"] += pnl
            if pnl > 0: scorecard[j]["Wins"] += 1
            else: scorecard[j]["Losses"] += 1
        
        scorecard_data = []
        for j, stats in scorecard.items():
            w = latest_weights.get(j, 0.0)
            status = "⛔ BANNED" if w < 0.5 else "🛡️ ACTIVE"
            if w >= 0.9: status = "👑 SOVEREIGN"
            scorecard_data.append({"Judge": j, "Weight": f"{w:.2f}", "Status": status, "Trades": stats["Trades"], "Wins": stats["Wins"], "Losses": stats["Losses"], "Net PnL ($)": stats["PnL"]})
        
        if scorecard_data:
            sc_df = pd.DataFrame(scorecard_data)
            st.dataframe(sc_df.style.map(lambda x: 'color: red' if x < 0 else 'color: green', subset=['Net PnL ($)']), use_container_width=True)

    # 5. Recent Trades
    st.subheader("📜 Chronicle of Decisions")
    if trades:
        trades_df = pd.DataFrame(trades)
        st.dataframe(trades_df[::-1].style.map(lambda x: 'color: red' if x < 0 else 'color: green', subset=['pnl']), use_container_width=True)

else: # 📚 Judicial Archive
    st.markdown("### 📚 سجلات المحكمة السيادية (Court Archives)")
    
    if not os.path.exists(DB_PATH):
        st.error(f"Database not found at {DB_PATH}")
    else:
        conn = sqlite3.connect(DB_PATH)
        
        # 1. Sessions List
        st.subheader("⚖️ القضايا المنعقدة (Past Sessions)")
        sessions_df = pd.read_sql_query("SELECT * FROM sessions ORDER BY id DESC", conn)
        
        if sessions_df.empty:
            st.info("No cases archived yet.")
        else:
            selected_session_id = st.selectbox("اختر قضية للمراجعة (Select Case ID)", sessions_df['id'].tolist())
            
            # Show summary of selected session
            session_info = sessions_df[sessions_df['id'] == selected_session_id].iloc[0]
            c1, c2, c3 = st.columns(3)
            c1.write(f"**Action:** {session_info['final_action']}")
            c2.write(f"**Score:** {session_info['final_score']}")
            c3.write(f"**Time:** {session_info['timestamp']}")
            
            st.info(f"**Consensus Details:** {session_info['consensus_details']}")
            
            # 2. Votes for selected session
            st.subheader("🗳️ تفاصيل تصويت القضاة (Judicial Deliberations)")
            query = f"SELECT judge_name, direction, confidence, reason FROM votes WHERE session_id = '{selected_session_id}'"
            votes_df = pd.read_sql_query(query, conn)
            st.table(votes_df)
            
        conn.close()

# Loop Control (only for Live page)
if page == "🎭 Live Theater":
    time.sleep(2)
    st.rerun()
