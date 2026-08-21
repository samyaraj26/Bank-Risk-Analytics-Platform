
DROP TABLE IF EXISTS risk_assesment CASCADE;
DROP TABLE IF EXISTS loan_utilization CASCADE;
DROP TABLE IF EXISTS transactions CASCADE;
DROP TABLE IF EXISTS loans CASCADE;
DROP TABLE IF EXISTS accounts CASCADE;
DROP TABLE IF EXISTS customers CASCADE;


CREATE TABLE customers (
    customer_id SERIAL PRIMARY KEY,
    first_name VARCHAR(50) NOT NULL,
    last_name VARCHAR(50) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    phone VARCHAR(20),
    age INT CHECK (age >= 18),
    income NUMERIC(12, 2) NOT NULL CHECK (income >= 0),
    employment_status VARCHAR(30) NOT NULL,            
    employment_length_years INT DEFAULT 0 CHECK (employment_length_years >= 0),
    credit_score INT CHECK (credit_score BETWEEN 300 AND 850), 
    city VARCHAR(50),
    state VARCHAR(50),
    country VARCHAR(50) DEFAULT 'USA',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);


CREATE TABLE accounts (
    account_id SERIAL PRIMARY KEY,
    customer_id INT NOT NULL REFERENCES customers(customer_id) ON DELETE CASCADE,
    account_number VARCHAR(30) UNIQUE NOT NULL,
    account_type VARCHAR(20) NOT NULL,   
    balance NUMERIC(12, 2) DEFAULT 0.00,
    credit_limit NUMERIC(12, 2) DEFAULT 0.00, 
    status VARCHAR(20) DEFAULT 'ACTIVE', 
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE loans (
    loan_id SERIAL PRIMARY KEY,
    customer_id INT NOT NULL REFERENCES customers(customer_id) ON DELETE CASCADE,
    account_id INT REFERENCES accounts(account_id) ON DELETE SET NULL,
    loan_amount NUMERIC(12, 2) NOT NULL CHECK (loan_amount > 0), 
    interest_rate NUMERIC(5, 2) NOT NULL CHECK (interest_rate >= 0),
    term_months INT NOT NULL CHECK (term_months > 0),
    monthly_payment NUMERIC(12, 2) NOT NULL CHECK (monthly_payment >= 0), 
    issue_date DATE NOT NULL,
    status VARCHAR(20) DEFAULT 'ACTIVE', 
    days_past_due INT DEFAULT 0 CHECK (days_past_due >= 0), 
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);


CREATE TABLE loan_utilization (
    utilization_id SERIAL PRIMARY KEY,
    loan_id INT NOT NULL REFERENCES loans(loan_id) ON DELETE CASCADE,
    disbursed_amount NUMERIC(12, 2) NOT NULL CHECK (disbursed_amount >= 0),
    utilized_amount NUMERIC(12, 2) NOT NULL CHECK (utilized_amount >= 0),
    remaining_balance NUMERIC(12, 2) NOT NULL CHECK (remaining_balance >= 0),
    record_date TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);


CREATE TABLE transactions (
    transaction_id SERIAL PRIMARY KEY,
    account_id INT NOT NULL REFERENCES accounts(account_id) ON DELETE CASCADE,
    customer_id INT NOT NULL REFERENCES customers(customer_id) ON DELETE CASCADE,
    amount NUMERIC(12, 2) NOT NULL CHECK (amount > 0),
    transaction_type VARCHAR(30) NOT NULL,        
    merchant_category VARCHAR(50) NOT NULL,       
    merchant_sub_category VARCHAR(50),            
    latitude NUMERIC(10, 6),                      
    longitude NUMERIC(10, 6),                     
    ip_address VARCHAR(45),
    device_id VARCHAR(100),
    is_fraud BOOLEAN DEFAULT FALSE,               
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);


CREATE TABLE risk_assesment (
    assessment_id SERIAL PRIMARY KEY,
    customer_id INT NOT NULL REFERENCES customers(customer_id) ON DELETE CASCADE,
    loan_id INT REFERENCES loans(loan_id) ON DELETE CASCADE,
    transaction_id INT REFERENCES transactions(transaction_id) ON DELETE CASCADE,
    assessment_type VARCHAR(30) NOT NULL,
    probability_of_default NUMERIC(5, 4), 
    anomaly_score NUMERIC(6, 4),         
    risk_flag VARCHAR(20) NOT NULL,      
    dti_ratio NUMERIC(5, 2),              
    lti_ratio NUMERIC(5, 2),
    pti_ratio NUMERIC(5, 2),              
    shap_explanation JSONB,               
    assessed_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);


CREATE INDEX idx_transactions_customer_time ON transactions (customer_id, created_at DESC);
CREATE INDEX idx_transactions_account_time ON transactions (account_id, created_at DESC);
CREATE INDEX idx_transactions_created_at ON transactions (created_at DESC);
CREATE INDEX idx_transactions_merchant ON transactions (merchant_category);

CREATE INDEX idx_loans_customer ON loans (customer_id);
CREATE INDEX idx_loans_status ON loans (status);
CREATE INDEX idx_loans_issue_date ON loans (issue_date);

CREATE INDEX idx_loan_utilization_loan_time ON loan_utilization (loan_id, record_date DESC);

CREATE INDEX idx_risk_assesment_customer ON risk_assesment (customer_id);
CREATE INDEX idx_risk_assesment_type ON risk_assesment (assessment_type);
CREATE INDEX idx_risk_assesment_time ON risk_assesment (assessed_at DESC);
