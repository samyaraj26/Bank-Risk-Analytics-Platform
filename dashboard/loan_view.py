import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import requests

API_BASE = "http://localhost:8000"

def render_loan_view():
    st.markdown('<h1 class="main-title">Loan Performance & Portfolio Monitoring View</h1>', unsafe_allow_html=True)
    st.markdown('<p class="sub-title">Real-time drawdown tracking, portfolio default rates, and vintage cohort health.</p>', unsafe_allow_html=True)
    
    df_loans = pd.read_csv("data/raw/loans.csv")
    df_util = pd.read_csv("data/raw/loan_utilization.csv")
    
    total_loans = len(df_loans)
    total_principal = df_loans['loan_amount'].sum()
    default_cnt = df_loans[df_loans['status'].isin(['DEFAULTED', 'DELINQUENT'])].shape[0]
    default_rate = (default_cnt / total_loans) * 100
    
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(f'''
            <div class="kpi-card">
                <span class="kpi-title">Active Loan Portfolio</span>
                <div class="kpi-value">{total_loans:,}</div>
                <span class="pill-badge pill-new">Loans Issued</span>
            </div>
        ''', unsafe_allow_html=True)
        
    with c2:
        st.markdown(f'''
            <div class="kpi-card">
                <span class="kpi-title">Total Portfolio Principal</span>
                <div class="kpi-value">${total_principal:,.0f}</div>
                <span class="pill-badge pill-priority">Capital Exposure</span>
            </div>
        ''', unsafe_allow_html=True)
        
    with c3:
        st.markdown(f'''
            <div class="kpi-card">
                <span class="kpi-title">Portfolio Default Rate</span>
                <div class="kpi-value" style="color: #C92C2E;">{default_rate:.2f}%</div>
                <span class="pill-badge" style="background: #C92C2E; color: white;">{default_cnt:,} Default/Delinq</span>
            </div>
        ''', unsafe_allow_html=True)
        
    with c4:
        avg_rate = df_loans['interest_rate'].mean()
        st.markdown(f'''
            <div class="kpi-card dark-card">
                <span class="kpi-title" style="color: #979797;">Average APR</span>
                <div class="kpi-value" style="color: #FFFFFF;">{avg_rate:.2f}%</div>
                <span class="pill-badge pill-repeat">Portfolio Weighted</span>
            </div>
        ''', unsafe_allow_html=True)
        
    st.markdown("---")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown('<h3 class="section-title">Portfolio Default Rate Gauge Chart</h3>', unsafe_allow_html=True)
        fig_gauge = go.Figure(go.Indicator(
            mode = "gauge+number",
            value = default_rate,
            domain = {'x': [0, 1], 'y': [0, 1]},
            title = {'text': "Default Rate (%) vs 5.0% Safety Limit", 'font': {'size': 14, 'family': "Space Grotesk"}},
            gauge = {
                'axis': {'range': [0, 20], 'tickwidth': 1},
                'bar': {'color': "#C92C2E"},
                'steps': [
                    {'range': [0, 5], 'color': "rgba(151, 151, 151, 0.2)"},
                    {'range': [5, 10], 'color': "rgba(255, 157, 115, 0.3)"},
                    {'range': [10, 20], 'color': "rgba(201, 44, 46, 0.4)"}
                ],
                'threshold': {
                    'line': {'color': "#C92C2E", 'width': 4},
                    'thickness': 0.75,
                    'value': 5.0
                }
            }
        ))
        fig_gauge.update_layout(font_family="Space Grotesk", paper_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig_gauge, width='stretch')
        
    with col2:
        st.markdown('<h3 class="section-title">Real-Time Drawdown Tracking</h3>', unsafe_allow_html=True)
        
        c_in1, c_in2 = st.columns([1.2, 1.8])
        with c_in1:
            loan_id = st.number_input("Select Loan ID to Track", min_value=1, max_value=len(df_loans), value=1)
        with c_in2:
            chart_style = st.selectbox(
                "Chart Display Mode",
                options=[
                    "Shaded Utilization Area (Recommended)",
                    "Stacked Utilization vs Remaining Bars",
                    "Clean Step Trend (Utilized vs Available)"
                ]
            )
        
        loan_util_data = df_util[df_util['loan_id'] == loan_id].copy()
        if not loan_util_data.empty:
            loan_util_data['record_date'] = pd.to_datetime(loan_util_data['record_date'])
            loan_util_data = loan_util_data.sort_values(by='record_date')
            
            # Fallback: if only 1 record exists, inject initial disbursement event on loan issue date
            if len(loan_util_data) == 1:
                loan_info = df_loans[df_loans['loan_id'] == loan_id]
                if not loan_info.empty:
                    issue_dt = pd.to_datetime(loan_info.iloc[0]['issue_date'])
                    disbursed_val = float(loan_info.iloc[0]['loan_amount'])
                    if issue_dt < loan_util_data.iloc[0]['record_date']:
                        init_row = pd.DataFrame([{
                            'utilization_id': 0,
                            'loan_id': loan_id,
                            'disbursed_amount': disbursed_val,
                            'utilized_amount': 0.0,
                            'remaining_balance': disbursed_val,
                            'record_date': issue_dt
                        }])
                        loan_util_data = pd.concat([init_row, loan_util_data], ignore_index=True)
            
            # KPI Summary Cards above chart
            latest_rec = loan_util_data.iloc[-1]
            latest_disb = float(latest_rec['disbursed_amount'])
            latest_util = float(latest_rec['utilized_amount'])
            latest_rem = float(latest_rec['remaining_balance'])
            util_pct = (latest_util / max(1.0, latest_disb)) * 100
            
            mk1, mk2, mk3 = st.columns(3)
            with mk1:
                st.markdown(f'''
                    <div class="kpi-card" style="padding: 14px 18px; margin-bottom: 10px;">
                        <span class="kpi-title">Approved Limit</span>
                        <div class="kpi-value" style="font-size: 1.5rem; margin-top: 2px; margin-bottom: 6px;">${latest_disb:,.0f}</div>
                        <span class="pill-badge pill-new" style="font-size: 0.7rem;">Capital Exposure</span>
                    </div>
                ''', unsafe_allow_html=True)
            with mk2:
                st.markdown(f'''
                    <div class="kpi-card" style="padding: 14px 18px; margin-bottom: 10px;">
                        <span class="kpi-title">Utilized Balance</span>
                        <div class="kpi-value" style="font-size: 1.5rem; color: #C92C2E; margin-top: 2px; margin-bottom: 6px;">${latest_util:,.0f}</div>
                        <span class="pill-badge pill-priority" style="font-size: 0.7rem;">{util_pct:.1f}% Drawn</span>
                    </div>
                ''', unsafe_allow_html=True)
            with mk3:
                st.markdown(f'''
                    <div class="kpi-card" style="padding: 14px 18px; margin-bottom: 10px;">
                        <span class="kpi-title">Available Credit</span>
                        <div class="kpi-value" style="font-size: 1.5rem; color: #00875A; margin-top: 2px; margin-bottom: 6px;">${latest_rem:,.0f}</div>
                        <span class="pill-badge" style="background: rgba(0, 135, 90, 0.12); color: #00875A; font-size: 0.7rem;">Headroom Buffer</span>
                    </div>
                ''', unsafe_allow_html=True)
            
            if "Shaded Utilization" in chart_style:
                fig_step = go.Figure()
                
                # Total Approved Limit (Ceiling line)
                fig_step.add_trace(go.Scatter(
                    x=loan_util_data['record_date'],
                    y=loan_util_data['disbursed_amount'],
                    mode='lines',
                    name='Total Approved Limit',
                    line=dict(color='#1F2124', width=2, dash='dash'),
                    hovertemplate='Approved Limit: $%{y:,.2f}<extra></extra>'
                ))
                
                # Utilized Balance (Filled Area)
                fig_step.add_trace(go.Scatter(
                    x=loan_util_data['record_date'],
                    y=loan_util_data['utilized_amount'],
                    mode='lines+markers',
                    name='Utilized Balance (Drawn)',
                    line=dict(color='#C92C2E', width=3, shape='hv'),
                    fill='tozeroy',
                    fillcolor='rgba(201, 44, 46, 0.12)',
                    marker=dict(size=7, color='#C92C2E'),
                    hovertemplate='Utilized Balance: $%{y:,.2f}<extra></extra>'
                ))
                
                # Remaining Available Credit (Dotted Green Buffer)
                fig_step.add_trace(go.Scatter(
                    x=loan_util_data['record_date'],
                    y=loan_util_data['remaining_balance'],
                    mode='lines+markers',
                    name='Remaining Credit Buffer',
                    line=dict(color='#00875A', width=2, shape='hv', dash='dot'),
                    marker=dict(size=6, color='#00875A'),
                    hovertemplate='Available Credit: $%{y:,.2f}<extra></extra>'
                ))
                
            elif "Stacked Utilization" in chart_style:
                fig_step = go.Figure()
                
                fig_step.add_trace(go.Bar(
                    x=loan_util_data['record_date'],
                    y=loan_util_data['utilized_amount'],
                    name='Utilized Balance',
                    marker_color='#C92C2E',
                    hovertemplate='Utilized Balance: $%{y:,.2f}<extra></extra>'
                ))
                
                fig_step.add_trace(go.Bar(
                    x=loan_util_data['record_date'],
                    y=loan_util_data['remaining_balance'],
                    name='Remaining Credit',
                    marker_color='#979797',
                    hovertemplate='Remaining Credit: $%{y:,.2f}<extra></extra>'
                ))
                
                fig_step.update_layout(barmode='stack')
                
            else: # Clean Step Trend
                fig_step = go.Figure()
                
                fig_step.add_trace(go.Scatter(
                    x=loan_util_data['record_date'],
                    y=loan_util_data['utilized_amount'],
                    mode='lines+markers',
                    name='Utilized Amount ($)',
                    line=dict(color='#C92C2E', width=3, shape='hv'),
                    marker=dict(size=8, color='#C92C2E'),
                    hovertemplate='Utilized Amount: $%{y:,.2f}<extra></extra>'
                ))
                
                fig_step.add_trace(go.Scatter(
                    x=loan_util_data['record_date'],
                    y=loan_util_data['remaining_balance'],
                    mode='lines+markers',
                    name='Remaining Balance ($)',
                    line=dict(color='#00875A', width=3, shape='hv'),
                    marker=dict(size=8, color='#00875A'),
                    hovertemplate='Remaining Balance: $%{y:,.2f}<extra></extra>'
                ))
            
            fig_step.update_layout(
                title=f'Drawdown Timeline for Loan ID {loan_id}',
                font_family="Space Grotesk",
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(248,249,250,1)',
                margin=dict(l=20, r=20, t=60, b=40),
                legend=dict(
                    orientation="h",
                    yanchor="bottom",
                    y=1.02,
                    xanchor="right",
                    x=1,
                    title_text=""
                ),
                xaxis=dict(
                    title="Timeline Date",
                    tickformat="%b %d, %Y"
                ),
                yaxis=dict(
                    title="Amount ($)",
                    tickprefix="$",
                    separatethousands=True
                )
            )
            st.plotly_chart(fig_step, width='stretch')
        else:
            st.info("No utilization step records available for this loan.")
            
    st.markdown("---")
    st.markdown('<h3 class="section-title">Loan Cohort Repayment Performance Analysis</h3>', unsafe_allow_html=True)
    
    df_loans['issue_date'] = pd.to_datetime(df_loans['issue_date'])
    df_loans['issue_month'] = df_loans['issue_date'].dt.to_period('M').astype(str)
    cohort = df_loans.groupby(['issue_month', 'status'])['loan_amount'].sum().reset_index()
    
    fig_cohort = px.bar(
        cohort,
        x='issue_month',
        y='loan_amount',
        color='status',
        color_discrete_map={
            'ACTIVE': '#1F2124',
            'FULLY_PAID': '#979797',
            'DELINQUENT': '#FF9D73',
            'DEFAULTED': '#C92C2E'
        },
        title="Loan Volume Distribution by Issue Month & Status"
    )
    fig_cohort.update_layout(font_family="Space Grotesk", paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(248,249,250,1)')
    st.plotly_chart(fig_cohort, width='stretch')
