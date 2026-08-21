import streamlit as st
import os

st.set_page_config(
    page_title="Bank Risk Analytics Platform",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="collapsed"
)


st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@300;400;500;600;700&display=swap');
    
    html, body, [class*="css"], .stMarkdown {
        font-family: 'Space Grotesk', sans-serif !important;
    }
    
    /* App Canvas Background */
    .stApp {
        background-color: #F8F9FA;
        color: #1F2124;
    }
    
    /* Sidebar Dark Styling */
    section[data-testid="stSidebar"] {
        background-color: #1F2124 !important;
        color: #FFFFFF !important;
    }
    
    section[data-testid="stSidebar"] .stMarkdown, 
    section[data-testid="stSidebar"] label,
    section[data-testid="stSidebar"] span,
    section[data-testid="stSidebar"] p {
        color: #FFFFFF !important;
        font-family: 'Space Grotesk', sans-serif !important;
    }
    
    /* Always keep sidebar toggle button permanently 100% visible (never auto-hide on mouse leave) */
    header[data-testid="stHeader"],
    div[data-testid="stSidebarHeader"],
    [data-testid="stSidebarCollapseButton"],
    [data-testid="stSidebarCollapseButton"] button,
    button[aria-label="Collapse sidebar"],
    button[aria-label="Expand sidebar"] {
        opacity: 1 !important;
        visibility: visible !important;
        transition: none !important;
    }
    
    /* Hide SVG and Material Icon text (e.g. keyboard_double_arrow_right / keyboard_double_arrow_left) */
    [data-testid="stSidebarCollapseButton"] button svg,
    [data-testid="stSidebarHeader"] button svg,
    button[aria-label="Collapse sidebar"] svg,
    button[aria-label="Expand sidebar"] svg,
    [data-testid="stSidebarCollapseButton"] button [data-testid="stIconMaterial"],
    [data-testid="stSidebarHeader"] button [data-testid="stIconMaterial"],
    button[aria-label="Collapse sidebar"] [data-testid="stIconMaterial"],
    button[aria-label="Expand sidebar"] [data-testid="stIconMaterial"],
    [data-testid="stSidebarCollapseButton"] button span,
    [data-testid="stSidebarHeader"] button span,
    button[aria-label="Collapse sidebar"] span,
    button[aria-label="Expand sidebar"] span {
        display: none !important;
    }
    
    /* Render Triple Dash Hamburger (☰) */
    [data-testid="stSidebarCollapseButton"] button::after,
    [data-testid="stSidebarHeader"] button::after,
    button[aria-label="Collapse sidebar"]::after,
    button[aria-label="Expand sidebar"]::after {
        content: "☰" !important;
        font-size: 1.5rem !important;
        font-weight: 700 !important;
        line-height: 1 !important;
        display: block !important;
        font-family: 'Space Grotesk', sans-serif !important;
    }
    
    /* Icon color when collapsed (main light background) */
    button[aria-label="Expand sidebar"]::after,
    header [data-testid="stSidebarCollapseButton"] button::after {
        color: #1F2124 !important;
    }
    
    /* Icon color when expanded (dark sidebar background) */
    section[data-testid="stSidebar"] [data-testid="stSidebarCollapseButton"] button::after,
    section[data-testid="stSidebar"] button[aria-label="Collapse sidebar"]::after {
        color: #FFFFFF !important;
    }
    
    /* Fix Navigation Radio Button Visibility & Contrast */
    div[data-testid="stSidebar"] div[role="radiogroup"] label {
        background-color: transparent !important;
        border-radius: 10px !important;
        padding: 8px 12px !important;
        margin-bottom: 4px !important;
        transition: background-color 0.2s ease !important;
    }
    
    div[data-testid="stSidebar"] div[role="radiogroup"] label p,
    div[data-testid="stSidebar"] div[role="radiogroup"] label span,
    div[data-testid="stSidebar"] div[role="radiogroup"] label div {
        color: #FFFFFF !important;
        font-family: 'Space Grotesk', sans-serif !important;
        font-size: 0.95rem !important;
        font-weight: 500 !important;
        opacity: 1 !important;
    }
    
    div[data-testid="stSidebar"] div[role="radiogroup"] label:hover {
        background-color: rgba(255, 255, 255, 0.1) !important;
    }
    
    /* Checked Radio Input Accent */
    div[data-testid="stSidebar"] div[role="radiogroup"] label[aria-checked="true"] {
        background-color: rgba(201, 44, 46, 0.2) !important;
        border-left: 4px solid #C92C2E !important;
    }
    
    /* Main Headings */
    .main-title {
        font-family: 'Space Grotesk', sans-serif;
        font-weight: 700;
        font-size: 2.2rem;
        color: #1F2124;
        margin-bottom: 0.2rem;
    }
    
    .sub-title {
        font-family: 'Space Grotesk', sans-serif;
        font-weight: 400;
        font-size: 1.05rem;
        color: #979797;
        margin-bottom: 1.5rem;
    }
    
    .section-title {
        font-family: 'Space Grotesk', sans-serif;
        font-weight: 600;
        font-size: 1.3rem;
        color: #1F2124;
        margin-top: 1rem;
        margin-bottom: 1rem;
    }
    
    /* Space Grotesk Rounded KPI Cards */
    .kpi-card {
        background: #FFFFFF;
        border: 1px solid #E0E0E0;
        border-radius: 20px;
        padding: 22px;
        box-shadow: 0 4px 16px rgba(0, 0, 0, 0.03);
        transition: transform 0.2s ease, box-shadow 0.2s ease;
        margin-bottom: 15px;
    }
    
    .kpi-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(0, 0, 0, 0.06);
    }
    
    .kpi-card.dark-card {
        background: #1F2124;
        color: #FFFFFF;
        border: none;
    }
    
    .kpi-title {
        font-size: 0.88rem;
        font-weight: 500;
        color: #979797;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    
    .kpi-value {
        font-size: 2.1rem;
        font-weight: 700;
        color: #1F2124;
        margin-top: 6px;
        margin-bottom: 10px;
    }
    
    .dark-card .kpi-value {
        color: #FFFFFF;
    }
    
    /* Space Grotesk Pill Badges */
    .pill-badge {
        display: inline-block;
        padding: 4px 12px;
        border-radius: 100px;
        font-size: 0.78rem;
        font-weight: 600;
        text-transform: uppercase;
    }
    
    .pill-priority {
        background-color: rgba(201, 44, 46, 0.12);
        color: #C92C2E;
    }
    
    .pill-new {
        background-color: #1F2124;
        color: #FFFFFF;
    }
    
    .pill-repeat {
        background-color: rgba(255, 157, 115, 0.2);
        color: #C92C2E;
    }
    
    /* Custom Scrollbars */
    ::-webkit-scrollbar {
        width: 6px;
        height: 6px;
    }
    ::-webkit-scrollbar-thumb {
        background: #979797;
        border-radius: 10px;
    }
    </style>
""", unsafe_allow_html=True)


from dashboard.customer_view import render_customer_view
from dashboard.transaction_view import render_transaction_view
from dashboard.loan_view import render_loan_view
from dashboard.credit_view import render_credit_view
from dashboard.fraud_view import render_fraud_view

st.sidebar.markdown('''
    <div style="text-align: center; padding: 10px 0 20px 0;">
        <h2 style="font-family: 'Space Grotesk'; font-weight: 700; color: #FFFFFF; margin: 0;">Bank Risk Analytics</h2>
        <span style="background: #C92C2E; color: white; padding: 3px 10px; border-radius: 12px; font-size: 0.75rem; font-weight: 600;">v1.0</span>
    </div>
''', unsafe_allow_html=True)

view_option = st.sidebar.radio(
    "NAVIGATION",
    options=[
        "1. Customer Behavioral View",
        "2. Transaction Analytics View",
        "3. Loan Performance View",
        "4. Credit Risk Underwriting",
        "5. Fraud Security SOC"
    ],
    index=0
)

st.sidebar.markdown("---")
st.sidebar.markdown('''
    <div style="padding: 12px; background: rgba(255,255,255,0.06); border-radius: 14px;">
        <span style="color: #979797; font-size: 0.8rem; font-weight: 600; text-transform: uppercase;">API GATEWAY STATUS</span><br/>
        <strong style="color: #00E676; font-size: 0.95rem;">● Backend Connected</strong><br/>
        <span style="color: #CCCCCC; font-size: 0.8rem;">http://localhost:8000</span>
    </div>
''', unsafe_allow_html=True)


if view_option == "1. Customer Behavioral View":
    render_customer_view()
elif view_option == "2. Transaction Analytics View":
    render_transaction_view()
elif view_option == "3. Loan Performance View":
    render_loan_view()
elif view_option == "4. Credit Risk Underwriting":
    render_credit_view()
elif view_option == "5. Fraud Security SOC":
    render_fraud_view()
