# engine/rent.py
import numpy_financial as npf
from utils.assumptions import (
    RENT_ESCALATION_RATE, 
    INVESTMENT_RETURN_RATE, 
    LOAN_TENURE_YEARS
)

def calculate_rent_scenario(initial_rent, monthly_emi_commitment, down_payment_amount):
    """
    Calculates the financial outcome of renting.
    We assume:
    1. Down payment amount is invested as lumpsum.
    2. Difference between (EMI - Rent) is invested as monthly SIP.
       Note: We use the 'raw' EMI for comparison to see raw cashflow difference, 
       or we can use a fixed budget. Standard practice: Invest the surplus.
    """
    
    # 1. Lumpsum Investment of Down Payment
    lumpsum_future_value = down_payment_amount * ((1 + INVESTMENT_RETURN_RATE) ** LOAN_TENURE_YEARS)
    
    # 2. SIP from Monthly Savings
    # Rent increases every year, so savings decrease (or become negative).
    
    sip_future_value = 0
    current_rent = initial_rent
    
    # We iterate month by month for 20 years to be precise, or year by year for simplicity.
    # Let's do yearly to match the Buy module's granularity.
    
    total_sip_corpus = 0
    
    for year in range(1, LOAN_TENURE_YEARS + 1):
        # Monthly saving for this year
        # Assuming we set aside the EMI amount we WOULD have paid.
        monthly_surplus = monthly_emi_commitment - current_rent
        
        if monthly_surplus > 0:
            # Future value of this year's SIPs at the end of 20 years
            # Remaining years for this money to grow
            remaining_years = LOAN_TENURE_YEARS - year
            # FV of a 1-year annuity (12 payments) at start of year, compounded for remaining years
            # Simplified: Invest monthly surplus * 12 at end of year
            annual_surplus = monthly_surplus * 12
            fv_factor = (1 + INVESTMENT_RETURN_RATE) ** remaining_years
            total_sip_corpus += annual_surplus * fv_factor
            
        current_rent *= (1 + RENT_ESCALATION_RATE)
        
    final_wealth = lumpsum_future_value + total_sip_corpus
    
    return {
        "final_wealth": final_wealth,
        "initial_rent": initial_rent
    }