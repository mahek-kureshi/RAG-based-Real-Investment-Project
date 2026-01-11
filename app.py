import streamlit as st
import pandas as pd
import os
from engine.buy import calculate_buy_scenario
from engine.rent import calculate_rent_scenario
from engine.decision import make_decision
from utils.assumptions import DOWN_PAYMENT_RATIO
from embeddings.build_index import build_vector_index
from embeddings.search import VectorSearch
from llm.gemini_explainer import explain_with_gemini

# --- CONFIG ---
st.set_page_config(page_title="Rent vs Buy Analyzer", layout="wide")

# Correct paths for Windows
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(BASE_DIR, "data", "metadata.csv")
RESULTS_PATH = os.path.join(BASE_DIR, "data", "results.csv")
EXPLANATION_PATH = os.path.join(BASE_DIR, "data", "explanation_records.csv")
INDEX_PATH = os.path.join(BASE_DIR, "embeddings", "faiss_index.bin")

# --- 1. LOAD & PROCESS DATA ---
@st.cache_data
def load_and_process_data():
    if not os.path.exists(DATA_PATH):
        st.error(f"CRITICAL ERROR: File not found at {DATA_PATH}")
        st.warning("Please make sure you put 'metadata.csv' inside the 'data' folder.")
        return None

    try:
        df = pd.read_csv(DATA_PATH)
    except Exception as e:
        st.error(f"Error reading CSV: {e}")
        return None
    
    # Ensure numeric columns
    df['price_value'] = pd.to_numeric(df['price_value'], errors='coerce')
    df['rent_real'] = pd.to_numeric(df['rent_real'], errors='coerce')
    df = df.dropna(subset=['price_value', 'rent_real']) 
    
    results = []
    
    for index, row in df.iterrows():
        price = row['price_value']
        rent = row['rent_real']
        title = row.get('title', f"Property {index}")
        
        # Financial Engine Calculations
        down_payment = price * DOWN_PAYMENT_RATIO
        
        buy_result = calculate_buy_scenario(price, down_payment)
        rent_result = calculate_rent_scenario(rent, buy_result['monthly_emi'], down_payment)
        
        decision = make_decision(buy_result['final_wealth'], rent_result['final_wealth'])
        
        # Explanation Generation
        wealth_diff = abs(buy_result['final_wealth'] - rent_result['final_wealth'])
        explanation = (
            f"Property: {title}. "
            f"Price: ₹{price:,.0f}. Monthly Rent: ₹{rent:,.0f}. "
            f"EMI: ₹{buy_result['monthly_emi']:,.0f}. "
            f"After 20 years, Buying Wealth: ₹{buy_result['final_wealth']:,.0f}. "
            f"Renting Wealth: ₹{rent_result['final_wealth']:,.0f}. "
            f"Decision is {decision} because it results in ₹{wealth_diff:,.0f} higher net wealth."
        )
        
        results.append({
            "property_id": index,
            "title": title,
            "price": price,
            "rent": rent,
            "emi": buy_result['monthly_emi'],
            "buy_wealth": buy_result['final_wealth'],
            "rent_wealth": rent_result['final_wealth'],
            "decision": decision,
            "explanation_text": explanation
        })
        
    results_df = pd.DataFrame(results)
    results_df.to_csv(RESULTS_PATH, index=False)
    results_df[['property_id', 'explanation_text', 'decision']].to_csv(EXPLANATION_PATH, index=False)
    
    return results_df

# --- 2. BUILD INDEX ---
def check_build_index():
    if not os.path.exists(EXPLANATION_PATH):
        return # Skip if data isn't ready
        
    if not os.path.exists(INDEX_PATH):
        with st.spinner("Building Vector Index..."):
            build_vector_index(EXPLANATION_PATH, INDEX_PATH)

# --- UI LAYOUT ---
st.title("🏡 AI Real Estate Analyzer: Rent vs Buy")
st.sidebar.header("Configuration")

gemini_key = st.sidebar.text_input("Enter Gemini API Key", type="password")

if st.button("Recalculate Financials"):
    df_results = load_and_process_data()
    if df_results is not None:
        check_build_index()
        st.success("Calculations updated!")
else:
    if os.path.exists(RESULTS_PATH):
        df_results = pd.read_csv(RESULTS_PATH)
    else:
        df_results = load_and_process_data()
        if df_results is not None:
            check_build_index()

if df_results is not None:
    st.subheader("Financial Analysis Results")
    decision_filter = st.selectbox("Filter by Decision", ["All", "BUY", "RENT"])
    if decision_filter != "All":
        display_df = df_results[df_results['decision'] == decision_filter]
    else:
        display_df = df_results
        
    st.dataframe(display_df[['title', 'price', 'rent', 'emi', 'buy_wealth', 'rent_wealth', 'decision']])

    st.divider()
    st.subheader("Ask the AI Expert")
    
    user_query = st.text_input("Ask a question about these properties")
    
    if user_query and gemini_key:
        if os.path.exists(INDEX_PATH):
            search_engine = VectorSearch(INDEX_PATH, EXPLANATION_PATH)
            retrieved_contexts = search_engine.search(user_query, k=1)
            context_str = "\n".join(retrieved_contexts)
            
            with st.spinner("Consulting Gemini..."):
                answer = explain_with_gemini(gemini_key, context_str, user_query)
                st.markdown(f"**Answer:** {answer}")
        else:
            st.error("Index not found. Please click 'Recalculate Financials'.")