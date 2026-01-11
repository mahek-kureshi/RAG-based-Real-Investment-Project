# engine/loan.py
import numpy as np
import numpy_financial as npf

def calculate_emi(principal, rate, tenure_years):
    """
    Calculates monthly EMI.
    rate: annual interest rate in decimal (e.g., 0.085)
    tenure_years: loan tenure in years
    """
    monthly_rate = rate / 12
    tenure_months = tenure_years * 12
    if principal <= 0: return 0.0
    
    emi = npf.pmt(monthly_rate, tenure_months, -principal)
    return float(emi)

def get_yearly_interest_principal(principal, rate, tenure_years):
    """
    Returns a list of (interest_paid, principal_paid) for each year.
    """
    monthly_rate = rate / 12
    tenure_months = tenure_years * 12
    
    schedule = []
    balance = principal
    
    # Generate full monthly amortization
    monthly_schedule = []
    for m in range(1, tenure_months + 1):
        interest = balance * monthly_rate
        emi = npf.pmt(monthly_rate, tenure_months, -principal)
        principal_comp = emi - interest
        balance -= principal_comp
        monthly_schedule.append((interest, principal_comp))
        
    # Aggregate to yearly
    yearly_schedule = []
    for i in range(tenure_years):
        year_months = monthly_schedule[i*12 : (i+1)*12]
        yearly_int = sum(m[0] for m in year_months)
        yearly_prn = sum(m[1] for m in year_months)
        yearly_schedule.append((yearly_int, yearly_prn))
        
    return yearly_schedule