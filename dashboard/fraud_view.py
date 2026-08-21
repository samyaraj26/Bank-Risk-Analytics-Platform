import streamlit as st
import plotly.express as px
import pandas as pd
import requests

API_BASE = "http://localhost:8000"

def render_fraud_view():
    st.markdown('<h1 class="main-title">Fraud Detection Security SOC View (Isolation Forest)</h1>', unsafe_allow_html=True)
    st.markdown('<p class="sub-title">Real-time anomaly queue, geographic impossible travel map, and velocity spike monitors.</p>', unsafe_allow_html=True)
    
    df_tx = pd.read_csv("data/raw/transactions.csv")
    df_assess = pd.read_csv("data/raw/risk_assessments.csv")
    
    total_txs = len(df_tx)
    fraud_txs = df_tx[df_tx['is_fraud'] == True]
    fraud_cnt = len(fraud_txs)
    fraud_vol = fraud_txs['amount'].sum()
    
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(f'''
            <div class="kpi-card">
                <span class="kpi-title">Monitored Transactions</span>
                <div class="kpi-value">{total_txs:,}</div>
                <span class="pill-badge pill-new">Real-Time Ledger</span>
            </div>
        ''', unsafe_allow_html=True)
        
    with c2:
        st.markdown(f'''
            <div class="kpi-card">
                <span class="kpi-title">Flagged Fraud Count</span>
                <div class="kpi-value" style="color: #C92C2E;">{fraud_cnt:,}</div>
                <span class="pill-badge" style="background: #C92C2E; color: white;">{(fraud_cnt/total_txs)*100:.2f}% Anomaly Rate</span>
            </div>
        ''', unsafe_allow_html=True)
        
    with c3:
        st.markdown(f'''
            <div class="kpi-card">
                <span class="kpi-title">Fraud Exposure (USD)</span>
                <div class="kpi-value" style="color: #C92C2E;">${fraud_vol:,.2f}</div>
                <span class="pill-badge pill-priority" style="background: #C92C2E; color: white;">Prevented Loss</span>
            </div>
        ''', unsafe_allow_html=True)
        
    with c4:
        st.markdown(f'''
            <div class="kpi-card dark-card">
                <span class="kpi-title" style="color: #979797;">Isolation Contamination</span>
                <div class="kpi-value" style="color: #FFFFFF;">2.0%</div>
                <span class="pill-badge pill-repeat">Calibrated Threshold</span>
            </div>
        ''', unsafe_allow_html=True)
        
    st.markdown("---")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown('<h3 class="section-title">Geographic Anomaly Map (Impossible Travel Trajectories)</h3>', unsafe_allow_html=True)
        map_df = fraud_txs.head(200)
        
        fig_map = px.scatter_map(
            map_df,
            lat='latitude',
            lon='longitude',
            color_discrete_sequence=['#C92C2E'],
            size='amount',
            hover_name='merchant_category',
            hover_data=['amount', 'customer_id'],
            zoom=3,
            title="Flagged Geo-Velocity Anomalies Across US Cities"
        )
        fig_map.update_layout(
            font_family="Space Grotesk",
            paper_bgcolor='rgba(0,0,0,0)',
            map_style="carto-positron"
        )
        st.plotly_chart(fig_map, width='stretch')
        
    with col2:
        st.markdown('<h3 class="section-title">Hourly Transaction Velocity Spikes (Bot Attack Monitor)</h3>', unsafe_allow_html=True)
        df_tx['created_at'] = pd.to_datetime(df_tx['created_at'])
        df_tx['hour'] = df_tx['created_at'].dt.hour
        hourly = df_tx.groupby(['hour', 'is_fraud'])['transaction_id'].count().reset_index()
        
        fig_bar = px.bar(
            hourly,
            x='hour',
            y='transaction_id',
            color='is_fraud',
            color_discrete_map={False: '#1F2124', True: '#C92C2E'},
            title="Hourly Volume Baseline vs Fraud Spike Density"
        )
        fig_bar.update_layout(font_family="Space Grotesk", paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(248,249,250,1)')
        st.plotly_chart(fig_bar, width='stretch')
        
    st.markdown("---")
    st.markdown('<h3 class="section-title">Live Suspicious Activity Queue (Streaming Isolation Forest Output)</h3>', unsafe_allow_html=True)
    
    queue_df = fraud_txs[['transaction_id', 'customer_id', 'amount', 'transaction_type', 'merchant_category', 'ip_address', 'device_id']].head(15)
    st.dataframe(queue_df, use_container_width=True)
