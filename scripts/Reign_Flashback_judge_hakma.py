"""
⚖️📜 Reign Flashback Judge Hakma - The Interactive Wisdom 📜⚖️
Generates a standalone HTML report where you can click on any candle to see the Judge's Verdict.
Based on: reign_flashback_bull_run_canvas_export.py & Reign_Flashback_Autopsy.py
"""

import os
import sys
import asyncio
import time
import logging
from datetime import datetime, timedelta
import pandas as pd
import json
from tqdm import tqdm
import numpy as np

# Setup Path
# FORCE PROJECT ROOT TO BE IN PATH
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.append(PROJECT_ROOT)

# 🔥 Hard-Patch Council Config (Same as Export)
import src.court2.config as court_config
import src.court2.mizan as mizan
court_config.REQUIRED_JUDGES = set()
court_config.DEGRADED_POSITION_REDUCTION = 1.0
court_config.CONSENSUS_THRESHOLD = 0.01 
mizan.CONSENSUS_THRESHOLD = 0.01 
mizan.ELITE_PERCENTILE = 1.0 

from src.core.anti_spaghetti_guard import activate_guard
activate_guard()

from src.core.bus import MessageBus
from src.court2.council import CouncilSession
from src.court.karma_ledger import KarmaLedger
from src.court.judicial_db import JudicialRecorderDB
from src.simulator.exchange import SovereignExchange
from src.execution.gate import SovereignGate
from src.court2.data_warehouse import warehouse
from src.strategies.active.Strategy_Judge_Sovereign_V9_Fighter import Strategy_Judge_Sovereign_V9_Fighter
from src.libraries.indicators.swingmacd.swingmacd_sovereign_v2 import SwingMACD_Sovereign_V2 # For visual waves

async def generate_hakma_canvas():
    print("\n" + "="*80)
    print("⚖️📜 REIGN FLASHBACK JUDGE HAKMA - INTERACTIVE WISDOM GENERATOR")
    print("="*80)

    # 1. Infrastructure
    bus = MessageBus()
    
    # 2. Judge Setup (The Fighter)
    judge_agent = Strategy_Judge_Sovereign_V9_Fighter("Judge_Fighter_HAKMA", bus)
    await judge_agent.setup()
    
    # 4. Data Loading (Same as Export/Autopsy)
    data_path = os.path.join(PROJECT_ROOT, "data", "flashback_data_15m.csv")
    if not os.path.exists(data_path):
        print(f"❌ Data file not found: {data_path}")
        return

    df_raw = pd.read_csv(data_path)
    if 'timestamp' not in df_raw.columns and 'time' in df_raw.columns:
         df_raw['timestamp'] = pd.to_datetime(df_raw['time']).astype(int) // 10**6
    
    if 'timestamp' in df_raw.columns:
        df_raw['timestamp'] = pd.to_datetime(df_raw['timestamp'], unit='ms')
        # Ensure sorting
        df_raw.sort_values('timestamp', inplace=True)
        # Reset index to allow slicing by iloc easily or set index to timestamp
        # We will use iloc for slicing like Autopsy
    
    print(f"📂 Loaded {len(df_raw)} candles.")

    # 5. Simulation & Wisdom Extraction
    # Warmup logic
    warmup_size = 200
    start_idx = warmup_size
    
    if len(df_raw) <= warmup_size:
        start_idx = 50 # Fallback
    
    print(f"🧠 Extracting Wisdom (Candles {start_idx} to {len(df_raw)})...")
    
    candle_data = [] # For Chart
    wisdom_map = {}  # Timestamp -> Verdict Data
    
    # Chart Data (Full Range including Warmup)
    for i, row in df_raw.iterrows():
        ts_ms = int(row['timestamp'].timestamp() * 1000)
        candle_data.append({
            "timestamp": ts_ms,
            "open": float(row['open']),
            "high": float(row['high']),
            "low": float(row['low']),
            "close": float(row['close']),
            "volume": float(row['volume']),
            "turnover": float(row['close'] * row['volume'])
        })

    # Simulation Loop (Focus period only)
    for i in tqdm(range(start_idx, len(df_raw) + 1)):
        current_slice = df_raw.iloc[:i].copy()
        current_candle = current_slice.iloc[-1]
        ts_ms = int(current_candle['timestamp'].timestamp() * 1000)
        
        # Inject state
        judge_agent.get_df = lambda: current_slice
        
        # 💉 INJECT INTERNAL STATE (Fix for can_i_vote IndexError)
        candle_dict = current_candle.to_dict()
        # BaseAgent expects a deque for ohlcv_data
        # We must push the current timestamp/close to satisfy can_i_vote checks
        judge_agent.ohlcv_data['timestamp'].append(ts_ms)
        judge_agent.ohlcv_data['close'].append(float(current_candle['close']))
        judge_agent.latest_candle = candle_dict

        # Get Verdict
        # Mock position (Neutural) to see pure intent
        verdict = await judge_agent.get_verdict(symbol="BTCUSDT", my_pos={"side": "NONE"})
        
        # 🩹 FIX: Handle Set type for is_sideways (User Typo {sideways_market} creates a set)
        raw_sideways = verdict.get('is_sideways', False)
        is_sideways_bool = False
        if isinstance(raw_sideways, set):
            is_sideways_bool = list(raw_sideways)[0] if raw_sideways else False
        else:
            is_sideways_bool = bool(raw_sideways)

        # Store Wisdom
        wisdom_map[ts_ms] = {
            "action": verdict.get('direction', 'WAIT'),
            "confidence": verdict.get('confidence', 0.0),
            "reason": verdict.get('comment', 'No Comment'),
            "is_sideways": is_sideways_bool,
            "close": float(current_candle['close'])
        }

    # 6. Calculate Waves for Visuals (Optional but nice)
    print("🌊 Calculating Waves for context...")
    # sovereign_engine = SwingMACD_Sovereign_V2()
    # # Apply to full range
    # results = sovereign_engine.calculate(df_raw.set_index('timestamp'), include_waves=True, output_format='dataclass')
    print(f"🚫 Waves Calculation Disabled (Skipping for Stability)")
    
    swings_data = []
    # if results.get('candles'):
    #     for r in results['candles']:
    #         if r.get('swing_type'):
    #             ts_obj = pd.to_datetime(r.get('timestamp'))
    #             ms_ts = int(ts_obj.timestamp() * 1000)
    #             sw_type = r.get('swing_type')
    #             swings_data.append({
    #                 "timestamp": ms_ts,
    #                 "price": float(r.get('price_at_swing')),
    #                 "label": "H" if sw_type == "High Swing" else "L",
    #                 "color": "#ff3131" if sw_type == "High Swing" else "#39ff14"
    #             })

    # Custom JSON Converter for robustness
    def convert_numpy(obj):
        if isinstance(obj, np.bool_):
            return bool(obj)
        if isinstance(obj, (np.int_, np.intc, np.intp, np.int8,
                            np.int16, np.int32, np.int64, np.uint8,
                            np.uint16, np.uint32, np.uint64)):
            return int(obj)
        if isinstance(obj, (np.float_, np.float16, np.float32, np.float64)):
            return float(obj)
        if isinstance(obj, (np.ndarray,)): 
            return obj.tolist()
        if isinstance(obj, set):
            return list(obj)
        raise TypeError(f"Object of type {obj.__class__.__name__} is not JSON serializable")

    print("📝 injecting Data & Generating HTML...")

    # Generate HAKMA HTML
    template_path = os.path.join(PROJECT_ROOT, "src", "web", "templates", "canvas_pro.html")
    with open(template_path, 'r', encoding='utf-8') as f:
        html_template = f.read()

    # Create the Interactive Data Block
    hakma_data_script = """
        // ⚖️ HAKMA DATA - INJECTED BY SOVEREIGN JUDGE
        window.HAKMA_WISDOM = __HAKMA_WISDOM__;
        window.SOVEREIGN_CANDLE_DATA = __CANDLE_DATA__;
        window.SOVEREIGN_SWINGS_DATA = __SWINGS_DATA__;
        
        // --- OVERRIDE SYSTEM FUNCTIONS ---
        // Disable original systems
        window.updateHUD = function() {};
        window.injectSovereignDecisions = function() {}; 
        window.injectSovereignWaves = function() {};
        window.changeSovereignSymbol = function() { console.log('Disabled'); };

        // --- HAKMA UI LOGIC ---
        
        // 1. Create Wisdom Panel (With Index Input)
        function createWisdomPanel() {
            const container = document.body;
            const panel = document.createElement('div');
            panel.id = 'hakma-panel';
            panel.style.cssText = `
                position: fixed;
                bottom: 20px;
                left: 50%;
                transform: translateX(-50%);
                width: 85%;
                max-width: 900px;
                background: rgba(10, 12, 16, 0.95);
                border: 1px solid #333;
                border-radius: 12px;
                padding: 15px;
                color: #e0e0e0;
                font-family: 'Outfit', sans-serif;
                z-index: 9999;
                box-shadow: 0 4px 20px rgba(0,0,0,0.5);
                display: flex;
                flex-direction: column;
                align-items: center;
                text-align: center;
                backdrop-filter: blur(10px);
            `;
            
            panel.innerHTML = `
                <div style="font-size: 12px; color: #666; margin-bottom: 5px;">⚖️ SOVEREIGN JUDGE WISDOM</div>
                
                <div style="display: flex; justify-content: space-between; width: 100%; align-items: center; margin-bottom: 10px;">
                    <div id="hakma-time" style="font-size: 14px; color: #aaa;">--:--</div>
                    <!-- INDEX INPUT -->
                    <div style="display: flex; align-items: center; gap: 5px; background: #1a1d23; padding: 2px 8px; border-radius: 4px; border: 1px solid #333;">
                        <span style="font-size: 10px; color: #666;">JUMP TO INDEX:</span>
                        <input id="hakma-index" type="number" style="background: transparent; border: none; color: #00f2ff; width: 60px; font-weight: bold; text-align: center;" onchange="window.jumpToIndex(this.value)" placeholder="#">
                    </div>
                </div>

                <div id="hakma-verdict" style="font-size: 24px; font-weight: bold; margin-bottom: 5px; color: #00f2ff;">ENTER INDEX TO REVEAL</div>
                <div id="hakma-reason" style="font-size: 16px; color: #ccc; margin-bottom: 15px;">Manual Mode Active (Mouse Triggers Disabled)</div>
                
                <div style="display: flex; gap: 25px; font-size: 14px; border-top: 1px solid #333; padding-top: 10px;">
                    <div>Confidence: <span id="hakma-conf" style="color: #fff">--</span></div>
                    <div>Sideways: <span id="hakma-side" style="color: #fff">--</span></div>
                    <div>Price: <span id="hakma-price" style="color: #fff">--</span></div>
                    <div>Index: <span id="hakma-idx-display" style="color: #888">--</span></div>
                </div>
            `;
            container.appendChild(panel);
        }

        // 2. Logic to Jump & Highlight
        window.jumpToIndex = function(idxStr) {
            const idx = parseInt(idxStr);
            if (isNaN(idx) || !window.SOVEREIGN_CANDLE_DATA) return;
            
            if (idx < 0 || idx >= window.SOVEREIGN_CANDLE_DATA.length) {
                alert("Index out of bounds!");
                return;
            }

            const candle = window.SOVEREIGN_CANDLE_DATA[idx];
            console.log("🚀 JUMPING TO:", idx, candle.timestamp);
            
            // 1. Scroll Chart
            if (window.HAKMA_CHART) {
                window.HAKMA_CHART.scrollToDataIndex(idx);
                
                // Clear Old Highlights
                window.HAKMA_CHART.removeOverlay('hakma_highlight_line');
                window.HAKMA_CHART.removeOverlay('hakma_highlight_tag');

                // 2. BLUE HIGHLIGHT (Vertical Line)
                window.HAKMA_CHART.createOverlay({
                    name: 'verticalStraightLine',
                    id: 'hakma_highlight_line',
                    points: [{ timestamp: candle.timestamp }],
                    styles: { line: { color: '#0055ff', size: 2, style: 'solid' } },
                    lock: true
                });
                
                // 3. Mark the Point
                window.HAKMA_CHART.createOverlay({
                    name: 'simpleAnnotation',
                    id: 'hakma_highlight_tag',
                    points: [{ timestamp: candle.timestamp, value: candle.high }],
                    extendData: '🔵',
                    styles: { 
                         text: { color: '#0055ff', size: 20, weight: 'bold', text: '🔵' }
                    },
                    lock: true
                });
            }
            
            // 4. Update Panel
            const wisdom = window.HAKMA_WISDOM[candle.timestamp];
            window.updateHakma(wisdom, candle.timestamp, idx);
        };

        // 3. Update Panel Logic
        window.updateHakma = function(v, timestamp, idx) {
            const panel = document.getElementById('hakma-panel');
            if (!v) {
                document.getElementById('hakma-verdict').innerText = "WARMUP PERIOD";
                document.getElementById('hakma-verdict').style.color = "#666";
                document.getElementById('hakma-reason').innerText = "Insufficient Data or Pre-Judge Era";
                return;
            }
            
            // Time
            const date = new Date(timestamp);
            document.getElementById('hakma-time').innerText = date.toLocaleString();
            
            // Verdict
            const verdictEl = document.getElementById('hakma-verdict');
            verdictEl.innerText = v.action;
            
            // Color
            if (v.action === 'BUY') verdictEl.style.color = '#39ff14';
            else if (v.action === 'SELL') verdictEl.style.color = '#ff3131';
            else if (v.action === 'HOLD') verdictEl.style.color = '#ffff00';
            else verdictEl.style.color = '#aaaaaa';
            
            // Reason
            document.getElementById('hakma-reason').innerText = v.reason;
            
            // Stats
            document.getElementById('hakma-conf').innerText = (v.confidence * 100).toFixed(0) + '%';
            
            // Sideways
            const sideEl = document.getElementById('hakma-side');
            sideEl.innerText = v.is_sideways ? "YES (True)" : "NO (False)";
            sideEl.style.color = v.is_sideways ? "#ff00ff" : "#00ffff";
            
            document.getElementById('hakma-price').innerText = v.close.toFixed(2);
            document.getElementById('hakma-idx-display').innerText = idx !== undefined ? idx : "?";
        };

        // 3. Inject Listener
        window.addEventListener('load', () => {
            setTimeout(() => {
                createWisdomPanel();
                
                // Get Chart Instance (Try multiple ways: v9, v10, global var)
                let chart = window.sovereignChart || window.sovereignInternalChart;
                if (!chart && klinecharts) {
                    // Try getting by DOM
                    const dom = document.getElementById('chart-container');
                    if (dom) chart = klinecharts.getInstanceByDom(dom);
                }

                if (chart) {
                    console.log("✅ HAKMA CHART CONNECTED:", chart);
                    window.HAKMA_CHART = chart; // Expose for debugging

                    // Handler
                    const handleSovereignEvent = (data) => {
                        // DEBUG LOG
                        // console.log("HAKMA EVENT:", data);
                        
                        let ts = null;
                        let idx = data.dataIndex; // Capture index
                        
                        // 1. Direct Timestamp
                        if (data && data.timestamp) ts = data.timestamp;
                        // 2. Nested in kLineData (v9/v10 mix)
                        else if (data && data.kLineData && data.kLineData.timestamp) ts = data.kLineData.timestamp;
                        // 3. Fallback: Data Index Lookup
                        else if (idx !== undefined && window.SOVEREIGN_CANDLE_DATA) {
                            const candle = window.SOVEREIGN_CANDLE_DATA[idx];
                            if (candle) ts = candle.timestamp;
                        }
                        
                        if (!ts) return;
                        
                        const wisdom = window.HAKMA_WISDOM[ts];
                        window.updateHakma(wisdom, ts, idx);
                    };

                    // Try Multiple Registration Methods (v9 vs v10 vs Beta)
                    // DISABLED BY USER REQUEST - MANUAL MODE ONLY
                    /*
                    const methods = ['subscribeAction', 'subscribe', 'on'];
                    const events = ['crosshair', 'tooltip'];
                    
                    let registered = false;
                    methods.forEach(method => {
                        if (typeof chart[method] === 'function') {
                            console.log(`Trying registration via chart.${method}...`);
                            events.forEach(evt => {
                                try {
                                    chart[method](evt, handleSovereignEvent);
                                    console.log(` -> Registered listener for '${evt}'`);
                                    registered = true;
                                } catch (e) {
                                    console.warn(`Failed to register '${evt}' via ${method}`, e);
                                }
                            });
                        }
                    });

                    if (!registered) {
                        console.error("❌ HAKMA ERROR: No suitable subscription method found on chart instance!");
                        console.log("Chart methods:", Object.keys(chart));
                    } else {
                        console.log("⚖️ HAKMA LISTENER ACTIVATED");
                    }
                    */
                    console.log("⚖️ HAKMA MANUAL MODE ACTIVATED (Mouse Triggers Disabled)");
                    
                    // Inject Waves Overlay
                     const points = SOVEREIGN_SWINGS_DATA.map(s => ({ timestamp: s.timestamp, value: s.price }));
                     chart.createOverlay({
                        name: 'sovereignWaves',
                        id: 'sovereign_zigzag_hakma',
                        points: points,
                        extendData: SOVEREIGN_SWINGS_DATA,
                        visible: true,
                        zLevel: 999
                    });
                } else {
                    console.error("❌ HAKMA ERROR: Chart Instance Not Found!");
                }
            }, 3000); // 3s delay to ensure init
        });
    """
    
    # Inject Data
    hakma_data_script = hakma_data_script.replace('__HAKMA_WISDOM__', json.dumps(wisdom_map, default=convert_numpy))
    hakma_data_script = hakma_data_script.replace('__CANDLE_DATA__', json.dumps(candle_data, default=convert_numpy))
    hakma_data_script = hakma_data_script.replace('__SWINGS_DATA__', json.dumps(swings_data, default=convert_numpy))
    
    # Inject Final Script into Template
    html_hakma = html_template.replace("<script>", "<script>\n" + hakma_data_script + "\n")
    
    # Clean up Heartbeat
    heartbeat_start = "// Sovereign Heartbeat"
    heartbeat_end = "}, 30000);"
    if heartbeat_start in html_hakma:
        s = html_hakma.find(heartbeat_start)
        e = html_hakma.find(heartbeat_end, s)
        if e != -1:
            html_hakma = html_hakma[:s] + html_hakma[e+len(heartbeat_end):]

    # Save
    reports_dir = os.path.join(PROJECT_ROOT, "reports", "hakma")
    os.makedirs(reports_dir, exist_ok=True)
    ts_str = datetime.now().strftime('%Y%m%d_%H%M%S')
    output_path = os.path.join(reports_dir, f"hakma_wisdom_{ts_str}.html")
    
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(html_hakma)
        
    print(f"\n✅ HAKMA GENERATED: {output_path}")

if __name__ == "__main__":
    try:
        asyncio.run(generate_hakma_canvas())
    except Exception as e:
        print(f"❌ FATAL ERROR: {e}")
        import traceback
        traceback.print_exc()
