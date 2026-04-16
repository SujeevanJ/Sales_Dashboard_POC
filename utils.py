# utils.py
import streamlit as st
from groq import Groq

def get_groq_client():
    """Lazy initialization of Groq client"""
    if "groq_client" not in st.session_state:
        api_key = st.session_state.get("groq_api_key")
        if not api_key:
            return None
        try:
            st.session_state.groq_client = Groq(api_key=api_key)
        except Exception as e:
            st.error(f"Failed to initialize Groq client: {e}")
            return None
    return st.session_state.groq_client


def get_ai_suggestion(deal: dict) -> str:
    """Get AI status and next action plan using Groq"""
    client = get_groq_client()
    if not client:
        return "⚠️ Please enter your Groq API key in the sidebar to use AI features."

    prompt = f"""You are an expert sales coach.

Deal: {deal.get('Deal_Name', 'N/A')} ({deal.get('Account', 'N/A')})
Stage: {deal.get('Stage', 'N/A')}
Value: ${deal.get('Value', 0):,.0f}
Risk Alerts: {deal.get('Risk_Alerts', 'None')}
Engagement: {deal.get('Engagement_Score', 0)}%
Playbook Adherence: {deal.get('Playbook_Adherence', 'N/A')}

Provide:
1. One-sentence STATUS assessment
2. 3-5 specific, actionable NEXT PLAN recommendations"""

    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",   # Fast and high quality
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7,
            max_tokens=800,
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"❌ Groq Error: {str(e)}"


def get_account_brief(account_row: dict) -> str:
    """Generate AI account brief using Groq"""
    client = get_groq_client()
    if not client:
        return "⚠️ Groq API key is required to generate account brief."

    prompt = f"""Create a professional AI-generated account brief for:

Account: {account_row.get('Account', 'N/A')}
Industry: {account_row.get('Industry', 'N/A')}
ARR: ${account_row.get('ARR', 0):,.0f}
Health: {account_row.get('Health', 'N/A')}
Engagement Score: {account_row.get('Engagement_Score', 0)}%

Include:
- Current health summary
- Renewal/expansion opportunity
- 2-3 recommended actions"""

    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7,
            max_tokens=800,
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"❌ Groq Error generating brief: {str(e)}"