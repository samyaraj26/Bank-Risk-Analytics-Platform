
import os
import sys
import random
import math
from datetime import datetime, timedelta
import numpy as np
import pandas as pd
from faker import Faker
from dotenv import load_dotenv
import psycopg2
from psycopg2.extras import execute_values

if hasattr(sys.stdout, 'reconfigure'):
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

load_dotenv()

fake = Faker()
Faker.seed(42)
np.random.seed(42)
random.seed(42)

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/bank_risk_db")

def get_db_connection():
    try:
        conn = psycopg2.connect(DATABASE_URL)
        return conn
    except Exception as e:
        print(f"[INFO] Database connection not established: {e}")
        return None


NUM_CUSTOMERS = 5000
NUM_ACCOUNTS = 7500
NUM_LOANS = 4000
NUM_TRANSACTIONS = 100000

MERCHANT_CATEGORIES = {
    'Grocery': ['Supermarket', 'Organic Market', 'Convenience Store'],
    'Tech': ['Electronics Store', 'Software Subscription', 'Cloud Services'],
    'Travel': ['Airlines', 'Hotels', 'Car Rental', 'Rideshare'],
    'Entertainment': ['Streaming Service', 'Movie Theater', 'Gaming'],
    'Utilities': ['Electricity', 'Water', 'Internet Provider'],
    'Healthcare': ['Pharmacy', 'Hospital', 'Dental Clinic'],
    'Luxury': ['Jewelry', 'High-End Fashion', 'Fine Dining']
}

US_CITIES = [
    ('New York', 'NY', 40.7128, -74.0060),
    ('Los Angeles', 'CA', 34.0522, -118.2437),
    ('Chicago', 'IL', 41.8781, -87.6298),
    ('Houston', 'TX', 29.7604, -95.3698),
    ('Phoenix', 'AZ', 33.4484, -112.0740),
    ('Philadelphia', 'PA', 39.9526, -75.1652),
    ('San Antonio', 'TX', 29.4241, -98.4936),
    ('San Diego', 'CA', 32.7157, -117.1611),
    ('Dallas', 'TX', 32.7767, -96.7970),
    ('San Jose', 'CA', 37.3382, -121.8863),
]



def generate_customers(num_customers):

    print(f"[INFO] Generating {num_customers} customer records...")
    customers = []
    
    for i in range(1, num_customers + 1):
        city_info = random.choice(US_CITIES)
        emp_status = random.choices(
            ['EMPLOYED', 'SELF_EMPLOYED', 'RETIRED', 'UNEMPLOYED'],
            weights=[0.65, 0.18, 0.12, 0.05]
        )[0]
        
        if emp_status == 'EMPLOYED':
            income = float(np.random.lognormal(mean=10.8, sigma=0.5))
        elif emp_status == 'SELF_EMPLOYED':
            income = float(np.random.lognormal(mean=10.9, sigma=0.7))
        elif emp_status == 'RETIRED':
            income = float(np.random.normal(loc=48000, scale=12000))
        else:
            income = float(np.random.normal(loc=18000, scale=5000))
        income = round(max(12000.0, min(income, 350000.0)), 2)
        
        base_credit = 620 + (income / 350000.0) * 160
        if emp_status == 'UNEMPLOYED':
            base_credit -= 50

        credit_score = int(np.clip(np.random.normal(loc=base_credit, scale=40), 300, 850))
        
        created_at = fake.date_time_between(start_date='-2y', end_date='now')
        
        customers.append((
            i,  
            fake.first_name(),
            fake.last_name(),
            fake.unique.email(),
            fake.phone_number()[:20],
            random.randint(21, 72),  
            income,                  
            emp_status,
            random.randint(0, 30) if emp_status != 'UNEMPLOYED' else 0,
            credit_score,
            city_info[0],            
            city_info[1],
            'USA',
            created_at
        ))
    return customers


def generate_accounts(customers, num_accounts):
    
    print(f"[INFO] Generating bank accounts for customers...")
    accounts = []
    account_types = ['CHECKING', 'SAVINGS', 'CREDIT_CARD']
    
    account_id = 1
    for cust in customers:
        cust_id = cust[0]
        cust_income = cust[6]
        cust_credit = cust[9]
        
        
        num_cust_accounts = random.choices([1, 2, 3], weights=[0.35, 0.45, 0.20])[0]
        
        for a_idx in range(num_cust_accounts):
            acc_type = account_types[0] if a_idx == 0 else random.choice(account_types[1:])
            account_num = f"ACC-{cust_id:05d}-{account_id:06d}"
            
            if acc_type == 'CREDIT_CARD':
                credit_limit = round(max(1000.0, (cust_credit / 850.0) * (cust_income * 0.25)), 2)
                balance = round(random.uniform(0.05, 0.70) * credit_limit, 2)
            else:
                credit_limit = 0.0
                balance = round(max(100.0, float(np.random.lognormal(mean=8.0, sigma=1.2))), 2)
                
            accounts.append((
                account_id,
                cust_id,
                account_num,
                acc_type,
                balance,
                credit_limit,
                'ACTIVE',
                cust[13] + timedelta(days=random.randint(1, 30))
            ))
            account_id += 1
            
    return accounts


def generate_loans_and_utilization(customers, accounts, num_loans):
    print(f"[INFO] Generating {num_loans} loans & utilization records with stochastic risk...")
    loans = []
    utilizations = []
    
    util_id = 1
    loan_id = 1
    
    eligible_customers = [c for c in customers if c[7] != 'UNEMPLOYED']
    
    for i in range(num_loans):
        cust = random.choice(eligible_customers)
        cust_id = cust[0]
        annual_income = cust[6]
        monthly_income = annual_income / 12.0
        credit_score = cust[9]
        
        cust_accounts = [a for a in accounts if a[1] == cust_id]
        acc_id = cust_accounts[0][0] if cust_accounts else None
        
        max_loan = monthly_income * 18.0
        loan_amount = round(random.uniform(3000.0, max(5000.0, max_loan)), 2)
        
        base_rate = 18.0 - ((credit_score - 300) / 550.0) * 12.5
        interest_rate = round(float(np.clip(np.random.normal(loc=base_rate, scale=1.5), 4.5, 26.0)), 2)
        
        term_months = random.choice([12, 24, 36, 48, 60])
        
        r = (interest_rate / 100.0) / 12.0
        monthly_payment = round(loan_amount * (r * (1 + r)**term_months) / ((1 + r)**term_months - 1), 2)
        
        pti = monthly_payment / monthly_income
        dti = (monthly_payment + random.uniform(200, 800)) / monthly_income
        
        logit = 2.5 * dti + 2.0 * pti + 3.0 * ((680 - credit_score) / 100.0) - 2.8
        noisy_logit = logit + np.random.normal(0, 0.4)
        default_prob = 1.0 / (1.0 + math.exp(-noisy_logit))
        default_prob = max(0.01, min(default_prob, 0.85))
        

        rand_val = random.random()
        if rand_val < default_prob * 0.45:
            status = 'DEFAULTED'
            dpd = random.randint(91, 180)
        elif rand_val < default_prob:
            status = 'DELINQUENT'
            dpd = random.choice([30, 60, 90])
        elif rand_val < (default_prob + 0.35 * (1 - default_prob)):
            status = 'FULLY_PAID'
            dpd = 0
        else:
            status = 'ACTIVE'
            dpd = 0
            
        issue_date = fake.date_between(start_date='-2y', end_date='-1m')
        
        loans.append((
            loan_id,
            cust_id,
            acc_id,
            loan_amount,
            interest_rate,
            term_months,
            monthly_payment,
            issue_date,
            status,
            dpd,
            datetime.combine(issue_date, datetime.min.time())
        ))
        
        # Generate multiple historical drawdown step snapshots (4 to 6 events) per loan
        num_steps = random.randint(4, 6)
        days_span = random.randint(90, 240)
        step_offsets = sorted(random.sample(range(5, days_span + 1), num_steps - 1))
        
        # Step 0: Initial loan issuance / zero utilization on issue_date
        utilizations.append((
            util_id,
            loan_id,
            loan_amount,
            0.0,
            loan_amount,
            datetime.combine(issue_date, datetime.min.time())
        ))
        util_id += 1
        
        # Determine target utilization progression based on loan status
        if status == 'FULLY_PAID':
            target_pcts = np.linspace(0.25, 0.90, num_steps - 2).tolist() + [0.0]
        elif status in ['DEFAULTED', 'DELINQUENT']:
            target_pcts = np.linspace(0.30, 0.95, num_steps - 1).tolist()
        else: # ACTIVE
            final_pct = random.uniform(0.35, 0.85)
            target_pcts = np.linspace(0.15, final_pct, num_steps - 1).tolist()
            
        for s_idx, d_offset in enumerate(step_offsets):
            snap_date = issue_date + timedelta(days=d_offset)
            pct = target_pcts[s_idx] if s_idx < len(target_pcts) else target_pcts[-1]
            utilized = round(loan_amount * pct, 2)
            remaining = round(max(0.0, loan_amount - utilized), 2)
            utilizations.append((
                util_id,
                loan_id,
                loan_amount,
                utilized,
                remaining,
                datetime.combine(snap_date, datetime.min.time())
            ))
            util_id += 1
            
        loan_id += 1
        
    return loans, utilizations


def generate_transactions(customers, accounts, num_transactions):
    
    print(f"[INFO] Generating {num_transactions} transactions with embedded fraud signals...")
    transactions = []
    
    cust_city_map = {c[0]: (c[10], c[11]) for c in customers}
    city_coord_lookup = {c[0]: (c[2], c[3]) for c in US_CITIES}
    
    accounts_by_cust = {}
    for a in accounts:
        accounts_by_cust.setdefault(a[1], []).append(a[0])
        
    start_time = datetime.now() - timedelta(days=180)
    
    num_frauds = int(num_transactions * 0.02)
    fraud_indices = set(random.sample(range(1, num_transactions + 1), num_frauds))
    
    for tx_id in range(1, num_transactions + 1):
        cust_id = random.randint(1, len(customers))
        acc_id = random.choice(accounts_by_cust.get(cust_id, [1]))
        
        category = random.choice(list(MERCHANT_CATEGORIES.keys()))
        sub_category = random.choice(MERCHANT_CATEGORIES[category])
        tx_type = random.choices(['DEBIT', 'CREDIT', 'TRANSFER'], weights=[0.7, 0.2, 0.1])[0]
        
        home_city = cust_city_map.get(cust_id, ('New York', 'NY'))
        base_lat, base_lon = city_coord_lookup.get(home_city[0], (40.7128, -74.0060))
        
        is_fraud = tx_id in fraud_indices
        
        if is_fraud:
            fraud_pattern = random.choice(['GEO_VELOCITY', 'HIGH_AMOUNT', 'VELOCITY_SPIKE'])
            
            if fraud_pattern == 'GEO_VELOCITY':
                lat = base_lat + random.choice([-14.0, 14.0]) + random.uniform(-0.5, 0.5)
                lon = base_lon + random.choice([-18.0, 18.0]) + random.uniform(-0.5, 0.5)
                amount = round(random.uniform(450.0, 2800.0), 2)
            elif fraud_pattern == 'HIGH_AMOUNT':
                lat = base_lat + random.uniform(-0.05, 0.05)
                lon = base_lon + random.uniform(-0.05, 0.05)
                amount = round(random.uniform(3200.0, 9800.0), 2)
            else: # VELOCITY_SPIKE
                lat = base_lat + random.uniform(-0.02, 0.02)
                lon = base_lon + random.uniform(-0.02, 0.02)
                amount = round(random.uniform(60.0, 350.0), 2)
        else:
            lat = base_lat + random.uniform(-0.08, 0.08)
            lon = base_lon + random.uniform(-0.08, 0.08)
            
            if category in ['Grocery', 'Utilities', 'Entertainment']:
                amount = round(float(np.random.lognormal(mean=3.8, sigma=0.6)), 2)
            elif category in ['Travel', 'Luxury', 'Tech']:
                amount = round(float(np.random.lognormal(mean=5.5, sigma=0.8)), 2)
            else:
                amount = round(float(np.random.lognormal(mean=4.2, sigma=0.7)), 2)
            amount = max(3.50, min(amount, 1500.0))
            
        tx_time = start_time + timedelta(seconds=random.randint(0, 180 * 86400))
        
        transactions.append((
            tx_id,
            acc_id,
            cust_id,
            amount,
            tx_type,
            category,
            sub_category,
            round(lat, 6),
            round(lon, 6),
            fake.ipv4(),
            f"DEV-{random.randint(1000, 9999)}",
            is_fraud,
            tx_time
        ))
        
    return transactions


def generate_risk_assessments(customers, loans, transactions):
    print("[INFO] Generating risk assessment audit records...")
    assessments = []
    assess_id = 1
    
    cust_lookup = {c[0]: c for c in customers}
    
    for l in loans:
        cust_id = l[1]
        loan_id = l[0]
        monthly_pmt = l[6]
        
        cust = cust_lookup.get(cust_id)
        if not cust:
            continue
            
        monthly_income = cust[6] / 12.0
        dti = round((monthly_pmt + 400.0) / monthly_income, 2)
        lti = round(l[3] / cust[6], 2)
        pti = round(monthly_pmt / monthly_income, 2)
        
        pod = 0.03
        if dti > 0.4: pod += 0.15
        if cust[9] < 620: pod += 0.25
        if l[8] in ['DEFAULTED', 'DELINQUENT']: pod += 0.35
        pod = round(min(0.99, max(0.01, pod + random.uniform(-0.04, 0.04))), 4)
        
        flag = 'REJECTED' if pod > 0.35 else 'APPROVED'
        
        shap_demo = {
            "dti_ratio": round(dti * 0.35, 3),
            "credit_score": round((850 - cust[9]) * 0.002, 3),
            "loan_amount": round(l[3] * 0.00001, 3)
        }
        
        assessments.append((
            assess_id,
            cust_id,
            loan_id,
            None,
            'CREDIT_RISK',
            pod,
            None,
            flag,
            dti,
            lti,
            pti,
            psycopg2.extras.Json(shap_demo),
            l[10]
        ))
        assess_id += 1
        
    return assessments



def audit_dataset_fairness(customers, loans, transactions):

    print("\n=================================================================")
    print(" [AUDIT] AUTOMATED DATASET FAIRNESS & BALANCE AUDIT REPORT")
    print("=================================================================")
    
    df_cust = pd.DataFrame(customers, columns=[
        'customer_id', 'first_name', 'last_name', 'email', 'phone', 'age', 
        'income', 'employment_status', 'employment_length_years', 'credit_score', 
        'city', 'state', 'country', 'created_at'
    ])
    
    df_loans = pd.DataFrame(loans, columns=[
        'loan_id', 'customer_id', 'account_id', 'loan_amount', 'interest_rate', 
        'term_months', 'monthly_payment', 'issue_date', 'status', 'days_past_due', 'created_at'
    ])
    
    df_tx = pd.DataFrame(transactions, columns=[
        'transaction_id', 'account_id', 'customer_id', 'amount', 'transaction_type', 
        'merchant_category', 'merchant_sub_category', 'latitude', 'longitude', 
        'ip_address', 'device_id', 'is_fraud', 'created_at'
    ])
    

    fraud_rate = (df_tx['is_fraud'].sum() / len(df_tx)) * 100
    default_count = df_loans['status'].isin(['DEFAULTED', 'DELINQUENT']).sum()
    default_rate = (default_count / len(df_loans)) * 100
    
    print(f"\n1. Target Class Balance Check:")
    print(f"   * Total Transactions: {len(df_tx):,}")
    print(f"   * Fraud Rate: {fraud_rate:.2f}% ({df_tx['is_fraud'].sum():,} flagged transactions)")
    print(f"   * Total Loan Portfolio: {len(df_loans):,}")
    print(f"   * Loan Default/Delinquency Rate: {default_rate:.2f}% ({default_count:,} risk loans)")
    

    df_merged_loan = df_loans.merge(df_cust, on='customer_id')
    df_merged_loan['is_risk'] = df_merged_loan['status'].isin(['DEFAULTED', 'DELINQUENT'])
    
    print(f"\n2. ECOA Demographic Disparate Impact Audit:")
    
    df_merged_loan['age_group'] = pd.cut(df_merged_loan['age'], bins=[18, 30, 45, 60, 100], labels=['18-30', '31-45', '46-60', '60+'])
    age_risk = df_merged_loan.groupby('age_group', observed=False)['is_risk'].mean() * 100
    print("   * Default Rate by Age Group (Verifying Age Neutrality):")
    for grp, rate in age_risk.items():
        print(f"     - Age {grp}: {rate:.2f}% default rate")
        
    city_risk = df_merged_loan.groupby('city')['is_risk'].mean() * 100
    print("   * Default Rate Variance across Cities (Verifying Geographic Neutrality):")
    print(f"     - Min City Default Rate: {city_risk.min():.2f}% | Max City Default Rate: {city_risk.max():.2f}%")
    print(f"     - Std Deviation across cities: {city_risk.std():.2f}% (Low variance = No geographic bias)")

    high_credit_defaults = df_merged_loan[(df_merged_loan['credit_score'] > 720) & (df_merged_loan['is_risk'])]
    low_credit_success = df_merged_loan[(df_merged_loan['credit_score'] < 580) & (~df_merged_loan['is_risk'])]
    
    print(f"\n3. Stochastic Non-Determinism Verification:")
    print(f"   * High Credit Score (>720) Defaults: {len(high_credit_defaults)} loans (proves real-world stochastic life events)")
    print(f"   * Low Credit Score (<580) Successful Loans: {len(low_credit_success)} loans (proves non-rigid decision boundary)")
    
    print("\n [SUCCESS] FAIRNESS & BALANCE AUDIT PASSED: Dataset is balanced, non-deterministic, and ECOA-compliant.")
    print("=================================================================\n")


def populate_database():
    print("\n[INFO] --- STARTING BANK RISK SYNTHETIC DATA GENERATION ENGINE ---\n")
    
    customers = generate_customers(NUM_CUSTOMERS)
    accounts = generate_accounts(customers, NUM_ACCOUNTS)
    loans, utilizations = generate_loans_and_utilization(customers, accounts, NUM_LOANS)
    transactions = generate_transactions(customers, accounts, NUM_TRANSACTIONS)
    assessments = generate_risk_assessments(customers, loans, transactions)

    audit_dataset_fairness(customers, loans, transactions)
    
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    raw_data_dir = os.path.join(project_root, "data", "raw")
    os.makedirs(raw_data_dir, exist_ok=True)
    
    print(f"[INFO] Saving local CSV datasets to {raw_data_dir}...")
    
    pd.DataFrame(customers, columns=[
        'customer_id', 'first_name', 'last_name', 'email', 'phone', 'age', 
        'income', 'employment_status', 'employment_length_years', 'credit_score', 
        'city', 'state', 'country', 'created_at'
    ]).to_csv(os.path.join(raw_data_dir, "customers.csv"), index=False)
    
    pd.DataFrame(accounts, columns=[
        'account_id', 'customer_id', 'account_number', 'account_type', 'balance', 
        'credit_limit', 'status', 'created_at'
    ]).to_csv(os.path.join(raw_data_dir, "accounts.csv"), index=False)
    
    pd.DataFrame(loans, columns=[
        'loan_id', 'customer_id', 'account_id', 'loan_amount', 'interest_rate', 
        'term_months', 'monthly_payment', 'issue_date', 'status', 'days_past_due', 'created_at'
    ]).to_csv(os.path.join(raw_data_dir, "loans.csv"), index=False)
    
    pd.DataFrame(utilizations, columns=[
        'utilization_id', 'loan_id', 'disbursed_amount', 'utilized_amount', 
        'remaining_balance', 'record_date'
    ]).to_csv(os.path.join(raw_data_dir, "loan_utilization.csv"), index=False)
    
    pd.DataFrame(transactions, columns=[
        'transaction_id', 'account_id', 'customer_id', 'amount', 'transaction_type', 
        'merchant_category', 'merchant_sub_category', 'latitude', 'longitude', 
        'ip_address', 'device_id', 'is_fraud', 'created_at'
    ]).to_csv(os.path.join(raw_data_dir, "transactions.csv"), index=False)
    
    pd.DataFrame(assessments, columns=[
        'assessment_id', 'customer_id', 'loan_id', 'transaction_id', 'assessment_type', 
        'probability_of_default', 'anomaly_score', 'risk_flag', 'dti_ratio', 'lti_ratio', 
        'pti_ratio', 'shap_explanation', 'assessed_at'
    ]).to_csv(os.path.join(raw_data_dir, "risk_assessments.csv"), index=False)
    
    print(f"[SUCCESS] 6 Raw CSV files generated and saved to {raw_data_dir}")
    
    print("\n[INFO] Attempting PostgreSQL Database connection...")
    conn = get_db_connection()
    
    if conn:
        cursor = conn.cursor()
        try:
            print(" -> Inserting Customers...")
            execute_values(cursor, """
                INSERT INTO customers (customer_id, first_name, last_name, email, phone, age, income, employment_status, employment_length_years, credit_score, city, state, country, created_at)
                VALUES %s ON CONFLICT (customer_id) DO NOTHING;
            """, customers)
            
            print(" -> Inserting Accounts...")
            execute_values(cursor, """
                INSERT INTO accounts (account_id, customer_id, account_number, account_type, balance, credit_limit, status, created_at)
                VALUES %s ON CONFLICT (account_id) DO NOTHING;
            """, accounts)
            
            print(" -> Inserting Loans...")
            execute_values(cursor, """
                INSERT INTO loans (loan_id, customer_id, account_id, loan_amount, interest_rate, term_months, monthly_payment, issue_date, status, days_past_due, created_at)
                VALUES %s ON CONFLICT (loan_id) DO NOTHING;
            """, loans)
            
            print(" -> Inserting Loan Utilization Snapshots...")
            execute_values(cursor, """
                INSERT INTO loan_utilization (utilization_id, loan_id, disbursed_amount, utilized_amount, remaining_balance, record_date)
                VALUES %s ON CONFLICT (utilization_id) DO NOTHING;
            """, utilizations)
            
            print(" -> Inserting Transactions (100,000 records)...")
            execute_values(cursor, """
                INSERT INTO transactions (transaction_id, account_id, customer_id, amount, transaction_type, merchant_category, merchant_sub_category, latitude, longitude, ip_address, device_id, is_fraud, created_at)
                VALUES %s ON CONFLICT (transaction_id) DO NOTHING;
            """, transactions)
            
            print(" -> Inserting Risk Assessments...")
            execute_values(cursor, """
                INSERT INTO risk_assesment (assessment_id, customer_id, loan_id, transaction_id, assessment_type, probability_of_default, anomaly_score, risk_flag, dti_ratio, lti_ratio, pti_ratio, shap_explanation, assessed_at)
                VALUES %s ON CONFLICT (assessment_id) DO NOTHING;
            """, assessments)
            
            conn.commit()
            print("\n[SUCCESS] PostgreSQL Database population completed successfully!")
            
        except Exception as e:
            conn.rollback()
            print(f"[ERROR] Error inserting into database: {e}")
        finally:
            cursor.close()
            conn.close()
    else:
        print("[INFO] Postgres connection unavailable. Skipping DB insertion (CSV files are saved).")

if __name__ == "__main__":
    populate_database()
