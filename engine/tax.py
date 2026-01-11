# engine/tax.py
from utils.assumptions import SECTION_24B_LIMIT, SECTION_80C_LIMIT, TAX_SLAB_RATE

def calculate_tax_savings(yearly_interest, yearly_principal):
    """
    Calculates annual tax savings based on Section 24(b) and 80C.
    Returns total tax saved for the year.
    """
    deductible_interest = min(yearly_interest, SECTION_24B_LIMIT)
    deductible_principal = min(yearly_principal, SECTION_80C_LIMIT)
    
    total_deduction = deductible_interest + deductible_principal
    tax_saved = total_deduction * TAX_SLAB_RATE
    return tax_saved

def calculate_net_emi(monthly_emi, yearly_tax_savings):
    """
    Calculates effective monthly EMI after accounting for tax savings.
    """
    monthly_tax_saving = yearly_tax_savings / 12
    return monthly_emi - monthly_tax_saving