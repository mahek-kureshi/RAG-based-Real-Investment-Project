# engine/decision.py

def make_decision(buy_wealth, rent_wealth):
    if buy_wealth > rent_wealth:
        return "BUY"
    else:
        return "RENT"