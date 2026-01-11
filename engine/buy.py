# engine/buy.py
from utils.assumptions import (
    PROPERTY_APPRECIATION_RATE, 
    LOAN_TENURE_YEARS, 
    AVG_INTEREST_RATE
)
from engine.loan import calculate_emi, get_yearly_interest_principal
from engine.tax import calculate_tax_savings

def calculate_buy_scenario(property_price, down_payment):
    """
    Calculates the financial outcome of buying.
    Returns:
    - final_property_value: Value after 20 years
    - total_cost_paid: Down payment + Total Net EMIs
    - effective_monthly_cost: Average monthly outflow
    """
    loan_amount = property_price - down_payment
    emi = calculate_emi(loan_amount, AVG_INTEREST_RATE, LOAN_TENURE_YEARS)
    
    yearly_schedule = get_yearly_interest_principal(loan_amount, AVG_INTEREST_RATE, LOAN_TENURE_YEARS)
    
    total_net_emi_paid = 0
    
    for interest, principal in yearly_schedule:
        tax_saved = calculate_tax_savings(interest, principal)
        annual_net_outflow = (emi * 12) - tax_saved
        total_net_emi_paid += annual_net_outflow
        
    final_property_value = property_price * ((1 + PROPERTY_APPRECIATION_RATE) ** LOAN_TENURE_YEARS)
    
    return {
        "final_wealth": final_property_value, # Asset value
        "monthly_emi": emi,
        "first_year_tax_saved": calculate_tax_savings(yearly_schedule[0][0], yearly_schedule[0][1])
    }