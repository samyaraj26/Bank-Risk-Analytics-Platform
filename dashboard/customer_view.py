import streamlit as st
import plotly.express as px
import pandas as pd
import requests

API_BASE = "http://localhost:8000"

def render_customer_view():
    st.markdown('<h1 class="main-title">Customer Behavioral View</h1>', unsafe_allow_html=True)
    st.markdown('<p class="sub-title">Individual borrower profiling, credit metrics, and RFM transaction habits.</p>', unsafe_allow_html=True)
    
    col_input, col_space = st.columns([1, 2])
    with col_input:
        customer_id = st.number_input("Select Customer ID", min_value=1, max_value=5000, value=1, step=1)
        
    try:
        res = requests.get(f"{API_BASE}/customer/{customer_id}")
        if res.status_code == 200:
            data = res.json()
            
            # Key KPI Cards matching Space Grotesk styling
            c1, c2, c3, c4 = st.columns(4)
            with c1:
                st.markdown(f'''
                    <div class="kpi-card">
                        <span class="kpi-title">FICO Credit Score</span>
                        <div class="kpi-value">{data['credit_score']}</div>
                        <span class="pill-badge pill-new">Calculated</span>
                    </div>
                ''', unsafe_allow_html=True)
                
            with c2:
                st.markdown(f'''
                    <div class="kpi-card">
                        <span class="kpi-title">Annual Income</span>
                        <div class="kpi-value">${data['income']:,.0f}</div>
                        <span class="pill-badge pill-priority">Verified</span>
                    </div>
                ''', unsafe_allow_html=True)
                
            with c3:
                st.markdown(f'''
                    <div class="kpi-card">
                        <span class="kpi-title">Total Account Balance</span>
                        <div class="kpi-value">${data['total_balance']:,.2f}</div>
                        <span class="pill-badge pill-repeat">Active</span>
                    </div>
                ''', unsafe_allow_html=True)
                
            with c4:
                st.markdown(f'''
                    <div class="kpi-card dark-card">
                        <span class="kpi-title" style="color: #979797;">RFM Segment</span>
                        <div class="kpi-value" style="color: #FFFFFF; font-size: 1.4rem;">{data['rfm_segment']}</div>
                        <span class="pill-badge" style="background: #C92C2E; color: white;">Tier 1</span>
                    </div>
                ''', unsafe_allow_html=True)
                
            st.markdown("---")
            
            df_cust = pd.read_csv("data/raw/customers.csv")
            df_tx = pd.read_csv("data/raw/transactions.csv")
            
            col_left, col_right = st.columns(2)
            
            with col_left:
                st.markdown('<h3 class="section-title">RFM Segmentation Matrix</h3>', unsafe_allow_html=True)
                df_rfm = df_tx.groupby('customer_id').agg(
                    Frequency=('transaction_id', 'count'),
                    Monetary=('amount', 'sum')
                ).reset_index()
                df_rfm = df_rfm.merge(df_cust[['customer_id', 'credit_score']], on='customer_id')
                
                fig_rfm = px.scatter(
                    df_rfm.head(500),
                    x='Frequency',
                    y='Monetary',
                    size='credit_score',
                    color='Monetary',
                    color_continuous_scale=['#1F2124', '#FF9D73', '#C92C2E'],
                    title="Customer RFM Scatter (Size = Credit Score)",
                    template="plotly_white"
                )
                fig_rfm.update_layout(
                    font_family="Space Grotesk",
                    title_font_size=16,
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(248,249,250,1)'
                )
                st.plotly_chart(fig_rfm, width='stretch')
                
            with col_right:
                st.markdown('<h3 class="section-title">Historical Spending Breakdown</h3>', unsafe_allow_html=True)
                cust_txs = df_tx[df_tx['customer_id'] == customer_id]
                if not cust_txs.empty:
                    fig_sun = px.sunburst(
                        cust_txs,
                        path=['merchant_category', 'merchant_sub_category'],
                        values='amount',
                        color_discrete_sequence=['#C92C2E', '#FF9D73', '#1F2124', '#979797', '#E0E0E0'],
                        title="Spend Sunburst by Merchant Category"
                    )
                    fig_sun.update_layout(
                        font_family="Space Grotesk",
                        title_font_size=16,
                        paper_bgcolor='rgba(0,0,0,0)'
                    )
                    st.plotly_chart(fig_sun, width='stretch')
                else:
                    st.info("No transaction history recorded for this customer.")
                    
        else:
            st.error(f"Error fetching customer data from API: HTTP {res.status_code}")
    except Exception as e:
        st.error(f"Could not connect to FastAPI Backend at {API_BASE}: {e}")
