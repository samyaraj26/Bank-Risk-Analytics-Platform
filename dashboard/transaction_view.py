import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

def render_transaction_view():
    st.markdown('<h1 class="main-title">Transaction Analytics Macro View</h1>', unsafe_allow_html=True)
    st.markdown('<p class="sub-title">Bank-wide throughput, hourly transaction spikes, and money flow dynamics.</p>', unsafe_allow_html=True)
    
    df_tx = pd.read_csv("data/raw/transactions.csv")
    df_tx['created_at'] = pd.to_datetime(df_tx['created_at'])
    
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(f'''
            <div class="kpi-card">
                <span class="kpi-title">Total Transaction Count</span>
                <div class="kpi-value">{len(df_tx):,}</div>
                <span class="pill-badge pill-new">Ledger Total</span>
            </div>
        ''', unsafe_allow_html=True)
        
    with c2:
        st.markdown(f'''
            <div class="kpi-card">
                <span class="kpi-title">Total Volume (USD)</span>
                <div class="kpi-value">${df_tx['amount'].sum():,.2f}</div>
                <span class="pill-badge pill-priority">Settled</span>
            </div>
        ''', unsafe_allow_html=True)
        
    with c3:
        fraud_cnt = df_tx['is_fraud'].sum()
        st.markdown(f'''
            <div class="kpi-card">
                <span class="kpi-title">Flagged Fraud Anomalies</span>
                <div class="kpi-value" style="color: #C92C2E;">{fraud_cnt:,}</div>
                <span class="pill-badge pill-priority" style="background: #C92C2E; color: white;">{(fraud_cnt/len(df_tx))*100:.2f}% Rate</span>
            </div>
        ''', unsafe_allow_html=True)
        
    with c4:
        st.markdown(f'''
            <div class="kpi-card dark-card">
                <span class="kpi-title" style="color: #979797;">Average Amount</span>
                <div class="kpi-value" style="color: #FFFFFF;">${df_tx['amount'].mean():,.2f}</div>
                <span class="pill-badge pill-repeat">Baseline</span>
            </div>
        ''', unsafe_allow_html=True)
        
    st.markdown("---")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown('<h3 class="section-title">Time-Series Transaction Throughput</h3>', unsafe_allow_html=True)
        df_tx['date'] = df_tx['created_at'].dt.date
        daily = df_tx.groupby('date').agg(Volume=('amount', 'sum'), Count=('transaction_id', 'count')).reset_index()
        
        fig_line = px.line(
            daily,
            x='date',
            y='Volume',
            title='Daily Transaction Monetary Throughput ($)',
            color_discrete_sequence=['#C92C2E']
        )
        fig_line.update_layout(
            font_family="Space Grotesk",
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(248,249,250,1)'
        )
        st.plotly_chart(fig_line, width='stretch')
        
    with col2:
        st.markdown('<h3 class="section-title">Merchant Category Spend Density Heatmap</h3>', unsafe_allow_html=True)
        df_tx['day_of_week'] = df_tx['created_at'].dt.day_name()
        pivot = df_tx.pivot_table(index='merchant_category', columns='day_of_week', values='amount', aggfunc='sum').fillna(0)
        
        fig_heat = px.imshow(
            pivot,
            labels=dict(x="Day of Week", y="Category", color="Spend ($)"),
            color_continuous_scale=['#1F2124', '#FF9D73', '#C92C2E'],
            title="Spend Heatmap Across Days of Week"
        )
        fig_heat.update_layout(
            font_family="Space Grotesk",
            paper_bgcolor='rgba(0,0,0,0)'
        )
        st.plotly_chart(fig_heat, width='stretch')
        
    st.markdown("---")
    st.markdown('<h3 class="section-title">Capital Movement Fund Flow Sankey Diagram</h3>', unsafe_allow_html=True)
    
    labels = ["Deposits Pool", "Checking Accounts", "Savings Accounts", "Grocery", "Tech", "Travel", "Loan Payments"]
    source = [0, 0, 1, 1, 1, 1]
    target = [1, 2, 3, 4, 5, 6]
    value = [500000, 300000, 150000, 120000, 180000, 100000]
    
    fig_sankey = go.Figure(data=[go.Sankey(
        node=dict(
            pad=15,
            thickness=20,
            line=dict(color="black", width=0.5),
            label=labels,
            color=["#1F2124", "#FF9D73", "#979797", "#C92C2E", "#C92C2E", "#C92C2E", "#1F2124"]
        ),
        link=dict(
            source=source,
            target=target,
            value=value,
            color="rgba(201, 44, 46, 0.3)"
        )
    )])
    fig_sankey.update_layout(
        title_text="Capital Flow from Deposits to Expenditure Categories",
        font_family="Space Grotesk",
        paper_bgcolor='rgba(0,0,0,0)'
    )
    st.plotly_chart(fig_sankey, width='stretch')
