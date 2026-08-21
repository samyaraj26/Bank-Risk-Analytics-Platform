import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import requests

API_BASE = "http://localhost:8000"

def load_customer_profile_into_session(customer_id: int, df_cust: pd.DataFrame, df_loans: pd.DataFrame):
    cust_row = df_cust[df_cust['customer_id'] == customer_id]
    if not cust_row.empty:
        c_data = cust_row.iloc[0]
        st.session_state['credit_inc'] = float(c_data['income'])
        st.session_state['credit_fico'] = int(c_data['credit_score'])
        st.session_state['credit_emp_stat'] = str(c_data['employment_status']) if str(c_data['employment_status']) in ["EMPLOYED", "SELF_EMPLOYED", "RETIRED", "UNEMPLOYED"] else "EMPLOYED"
        st.session_state['credit_emp_len'] = int(c_data['employment_length_years'])
    else:
        st.session_state['credit_inc'] = 75000.0
        st.session_state['credit_fico'] = 720
        st.session_state['credit_emp_stat'] = "EMPLOYED"
        st.session_state['credit_emp_len'] = 5

    loan_row = df_loans[df_loans['customer_id'] == customer_id]
    if not loan_row.empty:
        l_data = loan_row.iloc[0]
        st.session_state['credit_l_amt'] = float(l_data['loan_amount'])
        st.session_state['credit_rate'] = float(l_data['interest_rate'])
        t_val = int(l_data['term_months'])
        st.session_state['credit_term'] = t_val if t_val in [12, 24, 36, 48, 60] else 36
        st.session_state['credit_pmt'] = float(l_data['monthly_payment'])
        st.session_state['credit_dpd'] = int(l_data['days_past_due'])
    else:
        st.session_state['credit_l_amt'] = 15000.0
        st.session_state['credit_rate'] = 8.5
        st.session_state['credit_term'] = 36
        st.session_state['credit_pmt'] = 473.50
        st.session_state['credit_dpd'] = 0

    st.session_state['loaded_credit_cust_id'] = customer_id

def render_credit_view():
    st.markdown('<h1 class="main-title">Credit Risk Underwriting View (XGBoost + SHAP)</h1>', unsafe_allow_html=True)
    st.markdown('<p class="sub-title">Real-time credit scoring, Probability of Default (PoD %), and regulatory SHAP adverse action explanations.</p>', unsafe_allow_html=True)
    
    df_cust = pd.read_csv("data/raw/customers.csv")
    df_loans = pd.read_csv("data/raw/loans.csv")
    
    col_form, col_result = st.columns([1, 1])
    
    with col_form:
        st.markdown('<h3 class="section-title">Interactive Loan Application Evaluator</h3>', unsafe_allow_html=True)
        
        c1, c2 = st.columns([1.6, 1])
        with c1:
            c_id = st.number_input("Customer ID to Underwrite", min_value=1, max_value=len(df_cust), value=1, step=1, key="credit_cust_id_input")
        
        # Load profile when Customer ID changes or on initial render
        if st.session_state.get('loaded_credit_cust_id') != c_id:
            load_customer_profile_into_session(c_id, df_cust, df_loans)

        with c2:
            st.markdown('<div style="margin-top: 28px;"></div>', unsafe_allow_html=True)
            if st.button("↺ Reset Defaults"):
                load_customer_profile_into_session(c_id, df_cust, df_loans)
                st.rerun()

        st.caption(f"Loaded Profile for Customer #{c_id}: FICO {st.session_state.get('credit_fico')} | DPD {st.session_state.get('credit_dpd')} | Income ${st.session_state.get('credit_inc'):,.0f}")
        st.markdown("---")

        # Interactive controls bound directly to session state
        inc = st.number_input("Annual Income ($)", step=5000.0, key="credit_inc")
        l_amt = st.number_input("Requested Loan Amount ($)", step=1000.0, key="credit_l_amt")
        rate = st.number_input("Interest Rate APR (%)", step=0.5, key="credit_rate")
        term = st.selectbox("Term (Months)", options=[12, 24, 36, 48, 60], key="credit_term")
        pmt = st.number_input("Monthly Repayment ($)", step=25.0, key="credit_pmt")
        fico = st.slider("FICO Credit Score", min_value=300, max_value=850, key="credit_fico")
        emp_stat = st.selectbox("Employment Status", options=["EMPLOYED", "SELF_EMPLOYED", "RETIRED", "UNEMPLOYED"], key="credit_emp_stat")
        emp_len = st.slider("Employment Tenure (Years)", min_value=0, max_value=30, key="credit_emp_len")
        dpd = st.slider("Current Days Past Due (DPD)", min_value=0, max_value=180, key="credit_dpd")

    with col_result:
        st.markdown('<h3 class="section-title">Underwriting Decision & SHAP Explainability</h3>', unsafe_allow_html=True)
        
        payload = {
            "customer_id": c_id,
            "income": inc,
            "loan_amount": l_amt,
            "interest_rate": rate,
            "term_months": term,
            "monthly_payment": pmt,
            "credit_score": fico,
            "employment_status": emp_stat,
            "employment_length_years": emp_len,
            "days_past_due": dpd
        }
        
        data = None
        try:
            res = requests.post(f"{API_BASE}/predict/credit", json=payload, timeout=1.5)
            if res.status_code == 200:
                data = res.json()
        except Exception:
            data = None
            
        if data is None:
            try:
                from ml_engine.models.credit_risk_xgb import load_credit_risk_model
                from api.models.requests import CreditPredictionRequest
                from api.services.prediction_svc import run_credit_prediction_service
                
                model_art = load_credit_risk_model("ml_engine/saved_models/credit_risk_xgb.joblib")
                req_obj = CreditPredictionRequest(**payload)
                resp_obj = run_credit_prediction_service(req_obj, model_art)
                data = resp_obj.model_dump() if hasattr(resp_obj, 'model_dump') else resp_obj.dict()
            except Exception as e:
                st.error(f"Prediction Service Error: {e}")

        if data:
            pod_pct = data['probability_of_default'] * 100
            decision = data['decision']
            
            # Display Decision Badge
            if decision == "APPROVED":
                st.markdown(f'''
                    <div style="background: rgba(31, 33, 36, 0.05); border: 2px solid #1F2124; padding: 20px; border-radius: 16px; text-align: center;">
                        <span style="background: #1F2124; color: white; padding: 6px 16px; border-radius: 20px; font-weight: bold; font-family: 'Space Grotesk'; font-size: 1.1rem;">
                            ✓ DECISION: APPROVED
                        </span>
                        <h2 style="color: #1F2124; margin-top: 15px; font-family: 'Space Grotesk';">PoD Score: {pod_pct:.2f}%</h2>
                        <p style="color: #979797;">Applicant meets credit risk capacity thresholds.</p>
                    </div>
                ''', unsafe_allow_html=True)
            else:
                st.markdown(f'''
                    <div style="background: rgba(201, 44, 46, 0.05); border: 2px solid #C92C2E; padding: 20px; border-radius: 16px; text-align: center;">
                        <span style="background: #C92C2E; color: white; padding: 6px 16px; border-radius: 20px; font-weight: bold; font-family: 'Space Grotesk'; font-size: 1.1rem;">
                            ✕ DECISION: REJECTED
                        </span>
                        <h2 style="color: #C92C2E; margin-top: 15px; font-family: 'Space Grotesk';">PoD Score: {pod_pct:.2f}%</h2>
                        <p style="color: #C92C2E; font-weight: bold;">Top Rejection Reasons: {", ".join(data["top_rejection_reasons"])}</p>
                    </div>
                ''', unsafe_allow_html=True)
                
            st.markdown("---")
            st.markdown("#### SHAP Feature Impact Waterfall (ECOA Adverse Action)")
            
            shap_dict = data['shap_explanation']
            df_shap = pd.DataFrame(list(shap_dict.items()), columns=['Feature', 'Impact']).sort_values(by='Impact', ascending=True)
            
            colors = ['#C92C2E' if v > 0 else '#1F2124' for v in df_shap['Impact']]
            fig_shap = go.Figure(go.Bar(
                x=df_shap['Impact'],
                y=df_shap['Feature'],
                orientation='h',
                marker_color=colors
            ))
            fig_shap.update_layout(
                title="SHAP Feature Risk Attribution (+ increases risk, - reduces risk)",
                font_family="Space Grotesk",
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(248,249,250,1)'
            )
            st.plotly_chart(fig_shap, width='stretch')
        else:
            st.error("Could not evaluate credit risk prediction.")
            
    st.markdown("---")
    st.markdown('<h3 class="section-title">Underwriting Decision Boundary (DTI vs Credit Score)</h3>', unsafe_allow_html=True)
    
    df_cust = pd.read_csv("data/raw/customers.csv")
    df_loans = pd.read_csv("data/raw/loans.csv")
    df_merged = df_loans.merge(df_cust, on='customer_id')
    df_merged['dti'] = ((df_merged['monthly_payment'] + 400.0) / (df_merged['income'] / 12.0)).round(2)
    
    fig_scat = px.scatter(
        df_merged.head(600),
        x='dti',
        y='credit_score',
        color='status',
        color_discrete_map={
            'ACTIVE': '#1F2124',
            'FULLY_PAID': '#979797',
            'DELINQUENT': '#FF9D73',
            'DEFAULTED': '#C92C2E'
        },
        title="DTI Ratio vs FICO Score Scatter Plot (Color = Status)"
    )
    fig_scat.update_layout(font_family="Space Grotesk", paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(248,249,250,1)')
    st.plotly_chart(fig_scat, width='stretch')
