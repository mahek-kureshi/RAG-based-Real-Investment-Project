import google.generativeai as genai
import os

# --- CONFIGURATION ---
# You can change this to 'gemini-pro', 'gemini-1.5-pro', or 'gemini-2.0-flash-exp'
# BUT 'gemini-1.5-flash' is the most stable and fast for this task.
MODEL_NAME = 'gemini-2.0-flash' 

def explain_with_gemini(api_key, context_text, user_query):
    """
    Function to send retrieved data to Gemini and get a human-friendly explanation.
    """
    if not api_key:
        return "⚠️ Error: Please enter your Gemini API Key in the sidebar."
        
    # Configure the library with the user's key
    try:
        genai.configure(api_key=api_key)
    except Exception as e:
        return f"⚠️ API Configuration Error: {str(e)}"
    
    # Initialize the Model
    try:
        model = genai.GenerativeModel('gemini-2.0-flash')
    except Exception as e:
        return f"⚠️ Model Error: Could not find model '{MODEL_NAME}'. Try upgrading the library."
    
    # The Prompt
    prompt = f"""
    You are a helpful real estate assistant.
    
    User Query: "{user_query}"
    
    Here is the relevant data retrieved from our database:
    {context_text}
    
    Task: Rephrase the explanation clearly for a home buyer. 
    Explain WHY the decision (BUY or RENT) was made based on the provided numbers.
    Do NOT compute or modify any numbers. Use the numbers exactly as given in the context.
    Keep it concise.
    """
    
    # Generate Response
    try:
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        # Check for specific "Invalid Key" error messages
        error_msg = str(e)
        if "API_KEY_INVALID" in error_msg:
            return "❌ CRITICAL ERROR: Your API Key is invalid. Please generate a new one at aistudio.google.com."
        else:
            return f"Error generating explanation: {error_msg}"