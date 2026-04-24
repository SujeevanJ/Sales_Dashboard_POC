import streamlit as st

def inject_modern_css():
    """
    Injects global modern CSS, Google Fonts, and Streamlit overrides.
    """
    st.markdown("""
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Outfit:wght@400;600;700&display=swap" rel="stylesheet">
    
    <style>
        /* Global Reset & Typography */
        html, body, [data-testid="stAppViewContainer"] {
            font-family: 'Inter', sans-serif;
            background: linear-gradient(135deg, #F8FAFC 0%, #EFF6FF 100%);
        }
        
        h1, h2, h3, h4, h5, h6 {
            font-family: 'Outfit', sans-serif !important;
            color: #1E293B !important;
            letter-spacing: -0.02em;
        }

        /* Sidebar Styling */
        [data-testid="stSidebar"] {
            background-color: #FFFFFF !important;
            border-right: 1px solid #E2E8F0;
            padding: 2rem 1rem;
        }
        [data-testid="stSidebar"] h1, [data-testid="stSidebar"] h2 {
            font-size: 1.2rem !important;
            color: #4F46E5 !important;
            margin-bottom: 1rem;
        }

        /* Glass Card Container */
        .glass-card {
            background: rgba(255, 255, 255, 0.7);
            backdrop-filter: blur(12px);
            -webkit-backdrop-filter: blur(12px);
            border: 1px solid rgba(255, 255, 255, 0.3);
            border-radius: 16px;
            padding: 1.5rem;
            box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.05), 0 4px 6px -2px rgba(0, 0, 0, 0.02);
            margin-bottom: 1rem;
        }

        /* Tab Modernization */
        .stTabs [data-baseweb="tab-list"] {
            gap: 12px;
            background-color: transparent;
            padding: 0.5rem 0;
            border-bottom: 1px solid #E2E8F0;
        }
        .stTabs [data-baseweb="tab"] {
            background-color: #F1F5F9;
            border-radius: 8px !important;
            border: none !important;
            padding: 8px 16px !important;
            font-weight: 500;
            color: #64748B !important;
            transition: all 0.2s ease;
        }
        .stTabs [aria-selected="true"] {
            background-color: #4F46E5 !important;
            color: white !important;
            box-shadow: 0 4px 6px -1px rgba(79, 70, 229, 0.2);
        }

        /* Metric Styling Override */
        [data-testid="stMetric"] {
            background: rgba(255, 255, 255, 0.8);
            padding: 1rem;
            border-radius: 12px;
            border: 1px solid #F1F5F9;
        }

        /* Global Button Styling */
        .stButton > button {
            border-radius: 8px !important;
            font-weight: 500 !important;
            transition: all 0.2s ease !important;
            border: 1px solid #E2E8F0 !important;
        }
        .stButton > button:hover {
            border-color: #4F46E5 !important;
            color: #4F46E5 !important;
            background: #F8FAFC !important;
            transform: translateY(-1px);
        }
        
        /* Premium Main Title Styling */
        .main-title {
            background: linear-gradient(90deg, #4F46E5, #9333EA);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            font-weight: 800;
            font-size: 2.5rem;
            margin-bottom: 0.5rem;
        }
    </style>
    """, unsafe_allow_html=True)

def create_kpi_card(label, value, delta=None, icon="📈", color="#4F46E5"):
    """
    Generates a premium HTML/CSS KPI card.
    """
    delta_html = f'<div style="color: {"#10B981" if "+" in str(delta) else "#EF4444"}; font-size: 0.875rem; font-weight: 600; margin-top: 4px;">{delta}</div>' if delta else ""
    
    st.markdown(f"""
    <div class="glass-card" style="border-left: 4px solid {color}; display: flex; flex-direction: column; justify-content: center;">
        <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 8px;">
            <span style="font-size: 1.25rem;">{icon}</span>
            <span style="color: #64748B; font-weight: 500; font-size: 0.9rem; text-transform: uppercase; letter-spacing: 0.05em;">{label}</span>
        </div>
        <div style="font-size: 1.75rem; font-weight: 700; color: #1E293B; font-family: 'Outfit';">
            {value}
        </div>
        {delta_html}
    </div>
    """, unsafe_allow_html=True)

def apply_glass_card(title=None):
    """
    Starts a glass card container. Use with st.container() if possible or just st.markdown.
    """
    title_html = f'<h3 style="margin-top: 0; font-size: 1.1rem; color: #1E293B;">{title}</h3>' if title else ""
    st.markdown(f'<div class="glass-card">{title_html}', unsafe_allow_html=True)

def close_glass_card():
    """
    Closes a glass card container.
    """
    st.markdown('</div>', unsafe_allow_html=True)

def apply_custom_chart_theme(fig):
    """
    Applies the modern theme to a Plotly figure.
    """
    fig.update_layout(
        font_family="Inter",
        font_color="#475569",
        title_font_family="Outfit",
        title_font_size=18,
        title_font_color="#1E293B",
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        colorway=["#4F46E5", "#10B981", "#F59E0B", "#EF4444", "#8B5CF6", "#EC4899"],
        margin=dict(t=50, b=50, l=50, r=50),
        xaxis=dict(gridcolor="#F1F5F9", zerolinecolor="#F1F5F9"),
        yaxis=dict(gridcolor="#F1F5F9", zerolinecolor="#F1F5F9"),
        hoverlabel=dict(bgcolor="white", font_size=13, font_family="Inter")
    )
    return fig
