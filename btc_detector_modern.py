"""
BTC Real-Time Manipulation Detector - MODERN PURPLE EDITION
Redesigned UI with circular gauges and price tracking
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
try:
    import websocket
except ImportError:
    import subprocess
    import sys
    subprocess.check_call([sys.executable, "-m", "pip", "install", "websocket-client"])
    import websocket

import json
import threading
import time
from datetime import datetime, timedelta
from collections import deque
import requests
from typing import Dict, List, Tuple

# Page config
st.set_page_config(
    page_title="BTC Manipulation Detector",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# MODERN PURPLE THEME
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');
    
    * {
        font-family: 'Inter', sans-serif;
    }
    
    /* Main background - dark purple like VertexGuard */
    .main {
        background: #0B0B1F;
    }
    
    .stApp {
        background: #0B0B1F;
    }
    
    /* Remove default padding */
    .block-container {
        padding-top: 2rem;
        padding-bottom: 0rem;
    }
    
    /* Hide sidebar by default */
    [data-testid="stSidebar"] {
        display: none;
    }
    
    /* Card styling - purple gradient backgrounds */
    .card {
        background: linear-gradient(135deg, rgba(88, 56, 255, 0.1) 0%, rgba(138, 97, 255, 0.05) 100%);
        border: 1px solid rgba(138, 97, 255, 0.2);
        border-radius: 16px;
        padding: 24px;
        backdrop-filter: blur(10px);
        transition: all 0.3s ease;
    }
    
    .card:hover {
        border: 1px solid rgba(138, 97, 255, 0.4);
        transform: translateY(-2px);
        box-shadow: 0 8px 24px rgba(88, 56, 255, 0.15);
    }
    
    /* Metric cards */
    .stMetric {
        background: linear-gradient(135deg, rgba(88, 56, 255, 0.08) 0%, rgba(138, 97, 255, 0.04) 100%);
        border: 1px solid rgba(138, 97, 255, 0.15);
        border-radius: 12px;
        padding: 16px 20px;
    }
    
    .stMetric label {
        color: #8B8B9F !important;
        font-size: 13px !important;
        font-weight: 500 !important;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    
    .stMetric [data-testid="stMetricValue"] {
        font-size: 28px !important;
        font-weight: 700 !important;
        color: #FFFFFF !important;
    }
    
    .stMetric [data-testid="stMetricDelta"] {
        font-size: 14px !important;
    }
    
    /* Headers */
    h1 {
        color: #FFFFFF !important;
        font-weight: 700 !important;
        font-size: 32px !important;
        margin-bottom: 8px !important;
    }
    
    h2 {
        color: #FFFFFF !important;
        font-weight: 600 !important;
        font-size: 20px !important;
        margin-bottom: 16px !important;
    }
    
    h3 {
        color: #C1C1D0 !important;
        font-weight: 600 !important;
        font-size: 16px !important;
    }
    
    /* Text colors */
    p, span, div {
        color: #C1C1D0;
    }
    
    /* Dividers */
    hr {
        border: none;
        height: 1px;
        background: rgba(138, 97, 255, 0.1);
        margin: 2rem 0;
    }
    
    /* Hide streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
</style>
""", unsafe_allow_html=True)

# Detection parameters
WASH_TRADE_THRESHOLD = 2.5
PUMP_THRESHOLD = 0.08
PUMP_TIMEFRAME = 15
VOLUME_SPIKE_THRESHOLD = 3.0


class BinanceAPI:
    @staticmethod
    def get_24h_stats(symbol: str = "BTCUSDT") -> Dict:
        try:
            response = requests.get(
                "https://api.binance.com/api/v3/ticker/24hr",
                params={"symbol": symbol},
                timeout=10
            )
            if response.status_code == 200:
                return response.json()
        except:
            pass
        return {}


class MarketDataCollector:
    def __init__(self):
        self.trades = deque(maxlen=1000)
        self.candlesticks = deque(maxlen=100)
        self.current_price = 0
        self.running = False
        self.ws_thread = None
        
    def start(self):
        self.running = True
        self.ws_thread = threading.Thread(target=self._connect_websocket, daemon=True)
        self.ws_thread.start()
    
    def stop(self):
        self.running = False
    
    def _connect_websocket(self):
        def on_message(ws, message):
            try:
                data = json.loads(message)
                if 'e' in data and data['e'] == 'trade':
                    trade = {
                        'time': datetime.fromtimestamp(data['T'] / 1000),
                        'price': float(data['p']),
                        'qty': float(data['q']),
                        'is_buyer_maker': data['m']
                    }
                    self.trades.append(trade)
                    self.current_price = trade['price']
                elif 'e' in data and data['e'] == 'kline':
                    k = data['k']
                    if k['x']:
                        candle = {
                            'time': datetime.fromtimestamp(k['t'] / 1000),
                            'open': float(k['o']),
                            'high': float(k['h']),
                            'low': float(k['l']),
                            'close': float(k['c']),
                            'volume': float(k['v']),
                            'trades': int(k['n'])
                        }
                        self.candlesticks.append(candle)
            except Exception as e:
                print(f"WebSocket error: {e}")
        
        def on_error(ws, error):
            print(f"WebSocket error: {error}")
        
        def on_close(ws, close_status_code, close_msg):
            if self.running:
                time.sleep(5)
                self._connect_websocket()
        
        def on_open(ws):
            subscribe_message = {
                "method": "SUBSCRIBE",
                "params": ["btcusdt@trade", "btcusdt@kline_1m"],
                "id": 1
            }
            ws.send(json.dumps(subscribe_message))
        
        ws = websocket.WebSocketApp(
            "wss://stream.binance.com:9443/ws",
            on_message=on_message,
            on_error=on_error,
            on_close=on_close,
            on_open=on_open
        )
        ws.run_forever()
    
    def get_recent_trades(self, minutes=5):
        if not self.trades:
            return []
        cutoff_time = datetime.now() - timedelta(minutes=minutes)
        return [t for t in self.trades if t['time'] > cutoff_time]
    
    def get_recent_candles(self, count=30):
        return list(self.candlesticks)[-count:]


class WashTradingDetector:
    def __init__(self):
        self.alerts = []
        self.detection_history = deque(maxlen=100)
    
    def analyze(self, trades: List[Dict]) -> Dict:
        if len(trades) < 10:
            return {'detected': False, 'score': 0, 'details': 'Insufficient data'}
        
        df = pd.DataFrame(trades)
        total_volume = df['qty'].sum()
        price_volatility = df['price'].std() / df['price'].mean()
        
        size_counts = df['qty'].value_counts()
        most_common_size_pct = size_counts.iloc[0] / len(df) if len(size_counts) > 0 else 0
        
        volume_volatility_ratio = (total_volume / len(df)) / price_volatility if price_volatility > 0 else 0
        
        wash_score = 0
        signals = []
        
        if volume_volatility_ratio > WASH_TRADE_THRESHOLD:
            wash_score += 30
            signals.append(f"Volume/Volatility: {volume_volatility_ratio:.2f}")
        
        if most_common_size_pct > 0.3:
            wash_score += 25
            signals.append(f"Repetitive trades: {most_common_size_pct*100:.1f}%")
        
        price_range = (df['price'].max() - df['price'].min()) / df['price'].mean()
        if price_range < 0.001 and total_volume > df['qty'].median() * 50:
            wash_score += 25
            signals.append(f"Stable price: {price_range*100:.3f}%")
        
        buy_volume = df[~df['is_buyer_maker']]['qty'].sum()
        sell_volume = df[df['is_buyer_maker']]['qty'].sum()
        total = buy_volume + sell_volume
        if total > 0:
            balance_ratio = min(buy_volume, sell_volume) / total
            if balance_ratio > 0.48:
                wash_score += 20
                signals.append(f"Buy/Sell balance: {balance_ratio*100:.1f}%")
        
        detected = wash_score >= 50
        
        result = {
            'detected': detected,
            'score': min(wash_score, 100),
            'confidence': 'HIGH' if wash_score > 70 else 'MEDIUM' if wash_score > 50 else 'LOW',
            'signals': signals
        }
        
        if detected:
            self.alerts.append({
                'time': datetime.now(),
                'type': 'WASH TRADING',
                'score': wash_score,
                'details': signals
            })
        
        return result


class PumpTokenArbitrageTracker:
    def __init__(self, token_address="pumpCmXqMfrsAkQ5r49WcJnRayYRqmXz6ae8H7H9Dfn", token_symbol="PUMP"):
        self.token_address = token_address
        self.token_symbol = token_symbol
        self.arbitrage_history = deque(maxlen=100)
        self.last_update = 0
        self.update_interval = 35
        self.signals = []
        self.token_price = 0
        self.btc_change_pct = 0
        self.token_change_pct = 0
    
    def update_token(self, new_address: str, new_symbol: str):
        """Update token address and reset history"""
        self.token_address = new_address
        self.token_symbol = new_symbol
        self.arbitrage_history.clear()
        self.last_update = 0
    
    def get_token_price(self):
        """Get token price from DexScreener API (works for Solana, ETH, BSC, etc)"""
        try:
            url = f"https://api.dexscreener.com/latest/dex/tokens/{self.token_address}"
            response = requests.get(url, timeout=10)
            if response.status_code == 200:
                data = response.json()
                if data.get('pairs') and len(data['pairs']) > 0:
                    pair = data['pairs'][0]
                    price_usd = float(pair.get('priceUsd', 0))
                    price_change_24h = float(pair.get('priceChange', {}).get('h24', 0))
                    return price_usd, price_change_24h
            return 0, 0
        except Exception as e:
            print(f"Error fetching token price: {e}")
            return 0, 0
    
    def update(self, btc_price: float, btc_change_pct: float):
        """Update arbitrage tracking with percentage changes"""
        current_time = time.time()
        if current_time - self.last_update < self.update_interval:
            return
        
        self.last_update = current_time
        token_price, token_change_24h = self.get_token_price()
        
        if token_price == 0:
            return
        
        self.token_price = token_price
        self.btc_change_pct = btc_change_pct
        self.token_change_pct = token_change_24h
        
        # Calculate arbitrage spread
        arbitrage_spread = abs(btc_change_pct - token_change_24h)
        correlation = "ALIGNED" if (btc_change_pct > 0) == (token_change_24h > 0) else "DIVERGED"
        
        signal_strength = 0
        signal_type = "NEUTRAL"
        
        if arbitrage_spread > 15:
            signal_strength = 100
            signal_type = "STRONG ARBITRAGE"
        elif arbitrage_spread > 10:
            signal_strength = 75
            signal_type = "MODERATE ARBITRAGE"
        elif arbitrage_spread > 5:
            signal_strength = 50
            signal_type = "WEAK ARBITRAGE"
        
        self.arbitrage_history.append({
            'time': datetime.now(),
            'btc_change': btc_change_pct,
            'token_change': token_change_24h,
            'spread': arbitrage_spread,
            'correlation': correlation,
            'signal_strength': signal_strength,
            'signal_type': signal_type
        })
        
        if signal_strength >= 75:
            if token_change_24h < btc_change_pct:
                action = f"BUY {self.token_symbol}" if btc_change_pct > 0 else "MONITOR"
            else:
                action = f"SELL {self.token_symbol}" if token_change_24h > 5 else "MONITOR"
            
            self.signals.append({
                'time': datetime.now(),
                'type': signal_type,
                'action': action,
                'spread': arbitrage_spread,
                'details': f"BTC: {btc_change_pct:+.2f}% | {self.token_symbol}: {token_change_24h:+.2f}%"
            })


class PumpDumpDetector:
    def __init__(self):
        self.alerts = []
        self.detection_history = deque(maxlen=100)
        self.baseline_volume = 0
        self.price_tracking = deque(maxlen=100)
    
    def analyze(self, candles: List[Dict], current_price: float) -> Dict:
        if len(candles) < 20:
            return {'detected': False, 'score': 0, 'phase': 'WAITING'}
        
        df = pd.DataFrame(candles)
        
        if len(candles) >= 60:
            self.baseline_volume = df.tail(60)['volume'].mean()
        else:
            self.baseline_volume = df['volume'].mean()
        
        recent = df.tail(15)
        
        if len(recent) > 0:
            price_start = recent.iloc[0]['close']
            price_end = recent.iloc[-1]['close']
            price_change_pct = ((price_end - price_start) / price_start) * 100
        else:
            price_change_pct = 0
        
        recent_volume = recent['volume'].sum()
        baseline_volume_15min = self.baseline_volume * 15
        volume_ratio = recent_volume / baseline_volume_15min if baseline_volume_15min > 0 else 1
        
        pump_score = 0
        signals = []
        phase = 'NORMAL'
        
        if price_change_pct > PUMP_THRESHOLD * 100:
            pump_score += 40
            signals.append(f"Price surge: +{price_change_pct:.2f}%")
            phase = 'PUMP'
        
        if volume_ratio > VOLUME_SPIKE_THRESHOLD:
            pump_score += 30
            signals.append(f"Volume: {volume_ratio:.1f}x normal")
            phase = 'PUMP'
        
        if price_change_pct < -PUMP_THRESHOLD * 100:
            pump_score += 35
            signals.append(f"Price crash: {price_change_pct:.2f}%")
            phase = 'DUMP'
        
        detected = pump_score >= 50
        
        result = {
            'detected': detected,
            'score': min(pump_score, 100),
            'phase': phase,
            'confidence': 'HIGH' if pump_score > 70 else 'MEDIUM' if pump_score > 50 else 'LOW',
            'signals': signals
        }
        
        if detected:
            self.alerts.append({
                'time': datetime.now(),
                'type': f'PUMP & DUMP ({phase})',
                'score': pump_score,
                'details': signals
            })
        
        return result


def create_circular_gauge(score: float, title: str) -> go.Figure:
    """Create circular progress gauge using pie chart (CSP-safe)"""
    
    # Color based on score
    if score < 50:
        color = '#38BDF8'  # Blue for safe
    elif score < 75:
        color = '#FB923C'  # Orange for warning
    else:
        color = '#EF4444'  # Red for danger
    
    fig = go.Figure()
    
    # Create donut chart
    fig.add_trace(go.Pie(
        values=[score, 100-score],
        hole=0.7,
        marker=dict(
            colors=[color, 'rgba(138, 97, 255, 0.1)'],
            line=dict(width=0)
        ),
        textinfo='none',
        hoverinfo='skip',
        showlegend=False
    ))
    
    fig.update_layout(
        showlegend=False,
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        margin=dict(l=10, r=10, t=10, b=10),
        height=200,
        annotations=[
            dict(
                text=f"<b>{int(score)}%</b>",
                x=0.5,
                y=0.5,
                font=dict(size=40, color='#FFFFFF', family='Inter'),
                showarrow=False,
                xref="paper",
                yref="paper"
            )
        ]
    )
    
    return fig


def create_arbitrage_chart(arbitrage_history: List[Dict], token_symbol: str = "TOKEN") -> go.Figure:
    """Create arbitrage tracking chart with percentage changes"""
    
    fig = go.Figure()
    
    if not arbitrage_history or len(arbitrage_history) < 2:
        fig.add_annotation(
            text="Collecting arbitrage data...",
            xref="paper", yref="paper",
            x=0.5, y=0.5,
            showarrow=False,
            font=dict(size=16, color='#8B8B9F')
        )
        fig.update_layout(
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            height=400,
            xaxis=dict(visible=False),
            yaxis=dict(visible=False),
            margin=dict(l=20, r=20, t=60, b=20)
        )
        return fig
    
    df = pd.DataFrame(arbitrage_history)
    
    # BTC change line - purple
    fig.add_trace(go.Scatter(
        x=df['time'],
        y=df['btc_change'],
        name='Bitcoin %',
        line=dict(color='#8B5CF6', width=3, shape='spline'),
        mode='lines',
        hovertemplate='BTC: %{y:+.2f}%<extra></extra>'
    ))
    
    # Token change line - blue
    fig.add_trace(go.Scatter(
        x=df['time'],
        y=df['token_change'],
        name=f'{token_symbol} %',
        line=dict(color='#38BDF8', width=3, shape='spline'),
        mode='lines',
        hovertemplate=f'{token_symbol}: %{{y:+.2f}}%<extra></extra>'
    ))
    
    # Arbitrage spread - orange dotted
    fig.add_trace(go.Scatter(
        x=df['time'],
        y=df['spread'],
        name='Arbitrage Spread',
        line=dict(color='#FB923C', width=2, dash='dot'),
        fill='tozeroy',
        fillcolor='rgba(251, 146, 60, 0.1)',
        mode='lines',
        hovertemplate='Spread: %{y:.2f}%<extra></extra>'
    ))
    
    # Add signal markers for strong arbitrage
    signals = df[df['signal_strength'] >= 75]
    if not signals.empty:
        fig.add_trace(go.Scatter(
            x=signals['time'],
            y=signals['spread'],
            name='Strong Signal',
            mode='markers',
            marker=dict(
                size=12,
                color='#EF4444',
                symbol='star',
                line=dict(color='#FFFFFF', width=1)
            ),
            hovertemplate='Strong Arbitrage<extra></extra>'
        ))
    
    fig.update_layout(
        title=dict(
            text="Arbitrage Tracking (24h %)",
            font=dict(size=16, color='#FFFFFF', family='Inter'),
            x=0
        ),
        xaxis=dict(
            showgrid=False,
            showline=False,
            zeroline=False,
            showticklabels=False,
            color='#8B8B9F'
        ),
        yaxis=dict(
            showgrid=True,
            gridcolor='rgba(138, 97, 255, 0.08)',
            showline=False,
            zeroline=True,
            zerolinecolor='rgba(139, 139, 159, 0.3)',
            zerolinewidth=1,
            showticklabels=True,
            tickfont=dict(color='#8B8B9F', size=10),
            color='#8B8B9F'
        ),
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        height=380,
        margin=dict(l=40, r=20, t=60, b=20),
        showlegend=True,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="left",
            x=0,
            font=dict(color='#8B8B9F', size=12),
            bgcolor='rgba(0,0,0,0)'
        ),
        hovermode='x unified'
    )
    
    return fig


def main():
    if 'collector' not in st.session_state:
        st.session_state.collector = MarketDataCollector()
        st.session_state.wash_detector = WashTradingDetector()
        st.session_state.pump_detector = PumpDumpDetector()
        st.session_state.arbitrage_tracker = PumpTokenArbitrageTracker()
        st.session_state.collector.start()
    
    # Header with token selector
    col_header1, col_header2, col_header3 = st.columns([2, 2, 1])
    with col_header1:
        st.markdown("<h1>🛡️ Market Manipulation Detector</h1>", unsafe_allow_html=True)
        st.markdown("<p style='color: #8B8B9F; margin-top: -8px;'>Real-time Bitcoin market analysis</p>", unsafe_allow_html=True)
    
    with col_header2:
        st.markdown("<p style='color: #8B8B9F; font-size: 12px; margin-bottom: 4px;'>Track Custom Token</p>", unsafe_allow_html=True)
        
        # Token input
        col_addr, col_sym = st.columns([3, 1])
        with col_addr:
            new_token_address = st.text_input(
                "Token Address",
                value=st.session_state.arbitrage_tracker.token_address,
                placeholder="Enter token address (Solana, ETH, BSC...)",
                label_visibility="collapsed",
                key="token_input"
            )
        with col_sym:
            new_token_symbol = st.text_input(
                "Symbol",
                value=st.session_state.arbitrage_tracker.token_symbol,
                placeholder="Symbol",
                label_visibility="collapsed",
                key="symbol_input"
            )
        
        # Update button
        if st.button("Update Token", type="secondary", key="update_token"):
            if new_token_address and new_token_symbol:
                st.session_state.arbitrage_tracker.update_token(new_token_address, new_token_symbol)
                st.success(f"✓ Tracking {new_token_symbol}")
                time.sleep(1)
                st.rerun()
    
    with col_header3:
        if st.session_state.collector.running:
            st.markdown("""
            <div style='text-align: right; padding-top: 28px;'>
                <span style='color: #10B981; font-weight: 600;'>● LIVE</span>
            </div>
            """, unsafe_allow_html=True)
    
    st.markdown("<hr>", unsafe_allow_html=True)
    
    # Get data
    recent_trades = st.session_state.collector.get_recent_trades(minutes=5)
    recent_candles = st.session_state.collector.get_recent_candles(count=30)
    
    wash_result = st.session_state.wash_detector.analyze(recent_trades)
    pump_result = st.session_state.pump_detector.analyze(recent_candles, st.session_state.collector.current_price)
    
    # Get BTC 24h change for arbitrage tracking
    try:
        stats = BinanceAPI.get_24h_stats()
        btc_change_pct = float(stats.get('priceChangePercent', 0)) if stats else 0
    except:
        btc_change_pct = 0
    
    st.session_state.arbitrage_tracker.update(st.session_state.collector.current_price, btc_change_pct)
    
    # Top row - Circular gauges and metrics
    st.markdown("<h2>Detection Status</h2>", unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1.2, 1.2, 2])
    
    with col1:
        st.markdown("<p style='text-align: center; color: #8B8B9F; font-size: 13px; font-weight: 600; margin-bottom: 8px; text-transform: uppercase;'>Wash Trading Risk</p>", unsafe_allow_html=True)
        st.plotly_chart(
            create_circular_gauge(wash_result['score'], ""),
            use_container_width=True,
            config={'displayModeBar': False},
            key='wash_gauge'
        )
        if wash_result['detected']:
            st.markdown(f"""
            <div style='background: linear-gradient(135deg, rgba(239, 68, 68, 0.15) 0%, rgba(239, 68, 68, 0.05) 100%);
                        border-left: 3px solid #EF4444; border-radius: 8px; padding: 12px; margin-top: 8px;'>
                <p style='color: #EF4444; font-weight: 600; margin: 0; font-size: 12px;'>⚠️ DETECTED - {wash_result['confidence']}</p>
                <p style='color: #9CA3AF; font-size: 11px; margin: 6px 0 0 0;'>{'<br>'.join(['• ' + s for s in wash_result['signals']])}</p>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown("""
            <div style='background: linear-gradient(135deg, rgba(56, 189, 248, 0.15) 0%, rgba(56, 189, 248, 0.05) 100%);
                        border-left: 3px solid #38BDF8; border-radius: 8px; padding: 12px; margin-top: 8px;'>
                <p style='color: #38BDF8; font-weight: 600; margin: 0; font-size: 12px;'>✓ Normal Activity</p>
            </div>
            """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"<p style='text-align: center; color: #8B8B9F; font-size: 13px; font-weight: 600; margin-bottom: 8px; text-transform: uppercase;'>Pump/Dump Risk ({pump_result['phase']})</p>", unsafe_allow_html=True)
        st.plotly_chart(
            create_circular_gauge(pump_result['score'], ""),
            use_container_width=True,
            config={'displayModeBar': False},
            key='pump_gauge'
        )
        if pump_result['detected']:
            phase_color = '#EF4444' if pump_result['phase'] == 'DUMP' else '#FB923C'
            st.markdown(f"""
            <div style='background: linear-gradient(135deg, rgba(251, 146, 60, 0.15) 0%, rgba(251, 146, 60, 0.05) 100%);
                        border-left: 3px solid {phase_color}; border-radius: 8px; padding: 12px; margin-top: 8px;'>
                <p style='color: {phase_color}; font-weight: 600; margin: 0; font-size: 12px;'>⚠️ {pump_result['phase']} ACTIVE</p>
                <p style='color: #9CA3AF; font-size: 11px; margin: 6px 0 0 0;'>{'<br>'.join(['• ' + s for s in pump_result['signals']])}</p>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown("""
            <div style='background: linear-gradient(135deg, rgba(56, 189, 248, 0.15) 0%, rgba(56, 189, 248, 0.05) 100%);
                        border-left: 3px solid #38BDF8; border-radius: 8px; padding: 12px; margin-top: 8px;'>
                <p style='color: #38BDF8; font-weight: 600; margin: 0; font-size: 12px;'>✓ Normal Activity</p>
            </div>
            """, unsafe_allow_html=True)
    
    with col3:
        # Live metrics in cards
        st.markdown("<div style='padding-top: 8px;'><h3 style='margin-bottom: 16px;'>Market Overview</h3></div>", unsafe_allow_html=True)
        
        metric_col1, metric_col2 = st.columns(2)
        with metric_col1:
            st.metric("Current Price", f"${st.session_state.collector.current_price:,.0f}" if st.session_state.collector.current_price > 0 else "Loading...")
            
            if recent_trades:
                prices = [t['price'] for t in recent_trades]
                vol = (np.std(prices) / np.mean(prices)) * 100
                st.metric("Volatility", f"{vol:.3f}%")
            else:
                st.metric("Volatility", "0.000%")
        
        with metric_col2:
            volume = sum([t['qty'] for t in recent_trades]) if recent_trades else 0
            st.metric("5min Volume", f"{volume:.1f} BTC")
            st.metric("Trade Count", f"{len(recent_trades)}")
    
    st.markdown("<hr style='margin: 2rem 0;'>", unsafe_allow_html=True)
    
    # Arbitrage tracking chart
    st.markdown(f"<h2 style='margin-bottom: 16px;'>BTC/{st.session_state.arbitrage_tracker.token_symbol} Arbitrage Tracking</h2>", unsafe_allow_html=True)
    
    st.plotly_chart(
        create_arbitrage_chart(
            list(st.session_state.arbitrage_tracker.arbitrage_history),
            st.session_state.arbitrage_tracker.token_symbol
        ),
        use_container_width=True,
        config={'displayModeBar': False},
        key='arbitrage_chart'
    )
    
    # Current arbitrage metrics
    if len(st.session_state.arbitrage_tracker.arbitrage_history) > 0:
        latest = st.session_state.arbitrage_tracker.arbitrage_history[-1]
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                f"{st.session_state.arbitrage_tracker.token_symbol} Price",
                f"${st.session_state.arbitrage_tracker.token_price:.6f}" if st.session_state.arbitrage_tracker.token_price > 0 else "Loading..."
            )
        
        with col2:
            st.metric(
                "BTC Change (24h)",
                f"{latest['btc_change']:+.2f}%"
            )
        
        with col3:
            st.metric(
                f"{st.session_state.arbitrage_tracker.token_symbol} Change (24h)",
                f"{latest['token_change']:+.2f}%"
            )
        
        with col4:
            spread_indicator = "🔥" if latest['spread'] > 10 else "⚡" if latest['spread'] > 5 else "✨"
            st.metric(
                f"{spread_indicator} Arbitrage Spread",
                f"{latest['spread']:.2f}%"
            )
        
        # Signal alert
        if latest['signal_strength'] >= 50:
            signal_colors = {
                100: ('#EF4444', 'rgba(239, 68, 68, 0.15)'),
                75: ('#FB923C', 'rgba(251, 146, 60, 0.15)'),
                50: ('#38BDF8', 'rgba(56, 189, 248, 0.15)')
            }
            color, bg = signal_colors.get(
                100 if latest['signal_strength'] >= 90 else 75 if latest['signal_strength'] >= 75 else 50,
                signal_colors[50]
            )
            
            st.markdown(f"""
            <div style='background: {bg}; border-left: 3px solid {color}; border-radius: 8px; padding: 16px; margin-top: 16px;'>
                <p style='color: {color}; font-weight: 600; margin: 0; font-size: 14px;'>
                    🎯 {latest['signal_type']} DETECTED
                </p>
                <p style='color: #9CA3AF; font-size: 12px; margin: 8px 0 0 0;'>
                    Signal Strength: {latest['signal_strength']}/100<br>
                    BTC: {latest['btc_change']:+.2f}% | {st.session_state.arbitrage_tracker.token_symbol}: {latest['token_change']:+.2f}%<br>
                    Correlation: {latest['correlation']}
                </p>
            </div>
            """, unsafe_allow_html=True)
    else:
        st.info("⏳ Collecting arbitrage data... First update in ~35 seconds")
    
    st.markdown("<hr style='margin: 2rem 0;'>", unsafe_allow_html=True)
    
    # ===== ANALYSIS BOT SECTION =====
    st.markdown("<h2 style='margin-bottom: 16px;'>🤖 AI Trading Analysis Bot</h2>", unsafe_allow_html=True)
    
    st.markdown("""
    <p style='color: #8B8B9F; font-size: 14px; margin-bottom: 20px;'>
        Upload your TradingView charts, CoinAnk liquidation maps, or any market analysis screenshots. 
        Claude AI will analyze them and provide detailed trading insights.
    </p>
    """, unsafe_allow_html=True)
    
    # API Key input
    col_key, col_status = st.columns([3, 1])
    with col_key:
        api_key = st.text_input(
            "Claude API Key",
            type="password",
            placeholder="sk-ant-api03-...",
            help="Your Anthropic API key. Get one at console.anthropic.com",
            key="claude_api_key"
        )
    
    with col_status:
        if api_key:
            st.markdown("""
            <div style='padding-top: 28px;'>
                <span style='color: #10B981; font-weight: 600;'>✓ Key Set</span>
            </div>
            """, unsafe_allow_html=True)
    
    # File uploader
    uploaded_files = st.file_uploader(
        "Upload Trading Screenshots",
        type=['png', 'jpg', 'jpeg', 'webp'],
        accept_multiple_files=True,
        help="Upload TradingView charts, CoinAnk maps, sentiment analysis, etc.",
        key="screenshot_uploader"
    )
    
    # Show uploaded images
    if uploaded_files:
        st.markdown(f"<p style='color: #8B8B9F; font-size: 13px;'>📸 {len(uploaded_files)} screenshot(s) uploaded</p>", unsafe_allow_html=True)
        
        # Display thumbnails
        cols = st.columns(min(len(uploaded_files), 4))
        for idx, uploaded_file in enumerate(uploaded_files[:4]):
            with cols[idx]:
                st.image(uploaded_file, use_container_width=True)
        
        if len(uploaded_files) > 4:
            st.markdown(f"<p style='color: #8B8B9F; font-size: 12px; font-style: italic;'>+ {len(uploaded_files) - 4} more...</p>", unsafe_allow_html=True)
        
        # Analyze button
        if st.button("🚀 Analyze with Claude AI", type="primary", use_container_width=True, key="analyze_btn"):
            if not api_key:
                st.error("⚠️ Please enter your Claude API key first!")
            else:
                with st.spinner("🤖 Claude is analyzing your screenshots..."):
                    try:
                        analysis = analyze_trading_screenshots(
                            uploaded_files,
                            api_key,
                            st.session_state.collector.current_price
                        )
                        
                        if analysis:
                            # Display analysis
                            st.markdown("""
                            <div style='background: linear-gradient(135deg, rgba(88, 56, 255, 0.1) 0%, rgba(138, 97, 255, 0.05) 100%);
                                        border: 1px solid rgba(138, 97, 255, 0.3); border-radius: 12px; padding: 24px; margin-top: 20px;'>
                                <h3 style='color: #8B5CF6; margin-top: 0;'>📊 AI Analysis Results</h3>
                            </div>
                            """, unsafe_allow_html=True)
                            
                            st.markdown(analysis)
                            
                            # Download button
                            st.download_button(
                                label="📥 Download Analysis",
                                data=analysis,
                                file_name=f"btc_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md",
                                mime="text/markdown",
                                key="download_analysis"
                            )
                        else:
                            st.error("❌ Analysis failed. Check your API key and try again.")
                    
                    except Exception as e:
                        st.error(f"❌ Error: {str(e)}")
    
    else:
        # Show example
        st.markdown("""
        <div style='background: rgba(139, 92, 246, 0.05); border: 1px dashed rgba(139, 92, 246, 0.3); 
                    border-radius: 12px; padding: 32px; text-align: center; margin-top: 20px;'>
            <p style='color: #8B8B9F; font-size: 14px; margin: 0;'>
                📸 Drag & drop screenshots here or click "Browse files"<br>
                <span style='font-size: 12px;'>Supports: TradingView charts, CoinAnk maps, sentiment graphs, indicator panels</span>
            </p>
        </div>
        """, unsafe_allow_html=True)
    
    # ===== END ANALYSIS BOT SECTION =====
    
    # Auto-refresh
    time.sleep(3)
    st.rerun()


def analyze_trading_screenshots(uploaded_files, api_key: str, current_btc_price: float) -> str:
    """Analyze trading screenshots using Claude API"""
    try:
        import anthropic
        import base64
        
        # Initialize Claude client
        client = anthropic.Anthropic(api_key=api_key)
        
        # Prepare images
        image_content = []
        for uploaded_file in uploaded_files:
            # Read and encode image
            image_bytes = uploaded_file.read()
            base64_image = base64.b64encode(image_bytes).decode('utf-8')
            
            # Determine media type
            file_type = uploaded_file.type
            
            image_content.append({
                "type": "image",
                "source": {
                    "type": "base64",
                    "media_type": file_type,
                    "data": base64_image
                }
            })
            
            # Reset file pointer for potential re-use
            uploaded_file.seek(0)
        
        # Create analysis prompt
        prompt = f"""You are an expert cryptocurrency trader and technical analyst. I'm providing you with {len(uploaded_files)} screenshot(s) of market analysis tools.

**Current BTC Price: ${current_btc_price:,.2f}**

Please analyze these screenshots comprehensively and provide:

## 📊 Technical Analysis
- Key support and resistance levels
- Current trend direction and strength
- Important chart patterns identified
- Critical price zones

## 📈 Momentum & Indicators
- RSI, MACD, Moving Averages (if visible)
- Volume analysis
- Momentum strength
- Divergences (if any)

## 💭 Market Sentiment
- Liquidation heatmap insights (if applicable)
- Fear/Greed indicators
- Whale positions and activity
- Overall market bias

## 🎯 Trade Setups

### LONG Setup (if viable):
- Entry price range
- Stop loss level
- Take profit targets (TP1, TP2, TP3)
- Risk/Reward ratio
- Confirmation signals to wait for

### SHORT Setup (if viable):
- Entry price range
- Stop loss level
- Take profit targets (TP1, TP2, TP3)
- Risk/Reward ratio
- Confirmation signals to wait for

## ⚠️ Risk Assessment
- Current risk level (Low/Medium/High)
- Key invalidation levels
- Events to watch for
- Position sizing recommendation

## 🔮 Price Prediction
- Short-term outlook (next 4-24 hours)
- Medium-term outlook (next 1-7 days)
- Probability assessment
- Alternative scenarios

Be specific with price levels. Use the current price as reference. Format your response in clear markdown with proper headings and bullet points."""

        # Make API call
        message = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=4096,
            messages=[
                {
                    "role": "user",
                    "content": image_content + [
                        {
                            "type": "text",
                            "text": prompt
                        }
                    ]
                }
            ]
        )
        
        # Extract response
        if message.content and len(message.content) > 0:
            return message.content[0].text
        else:
            return None
    
    except Exception as e:
        print(f"Error in Claude API call: {e}")
        raise e


if __name__ == "__main__":
    main()
