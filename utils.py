import os
import streamlit as st
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

def get_groq_client():
    if "groq_client" not in st.session_state:
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            st.error("GROQ_API_KEY not found in environment. Please check your .env file.")
            return None
        st.session_state.groq_client = Groq(api_key=api_key)
    return st.session_state.groq_client


def get_ai_suggestion(deal: dict) -> str:
    client = get_groq_client()
    if not client:
        return "⚠️ Unable to connect to Groq client."
    
    prompt = f"""You are an expert sales strategist. Analyze this deal and give actionable recommendations:

Deal Name: {deal.get('Deal_Name')}
Account: {deal.get('Account')}
Stage: {deal.get('Stage')}
Value: ${deal.get('Value')}
Health: {deal.get('Health')}
Engagement Score: {deal.get('Engagement_Score')}%
Risk Alerts: {deal.get('Risk_Alerts', 'None')}

Provide:
1. Summary
2. Risks
3. Next actions
4. Suggested message"""
    
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.7,
        max_tokens=800
    )
    return response.choices[0].message.content

def get_account_brief(account_row: dict) -> str:
    # (your existing function - unchanged, just kept for the new feature)
    client = get_groq_client()
    if not client:
        return "⚠️ Groq API key required."
    # ... (rest identical to your original)