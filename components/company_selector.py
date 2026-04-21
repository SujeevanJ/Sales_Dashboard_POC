# components/company_selector.py
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
from company_database import company_db

def show_company_selector():
    """Main company selection interface"""
    st.header("Company-Centric Sales Dashboard")
    
    # Get all companies
    companies = company_db.get_all_companies()
    
    if not companies:
        st.error("No companies found in database")
        return None
    
    # Company selector with search
    st.subheader("Select Company")
    
    # Add search functionality
    search_term = st.text_input("Search companies...", placeholder="Type to filter...")
    
    # Filter companies based on search
    if search_term:
        filtered_companies = [c for c in companies if search_term.lower() in c.lower()]
    else:
        filtered_companies = companies
    
    # Company dropdown
    selected_company = st.selectbox(
        "Choose Company to View",
        options=filtered_companies,
        index=0 if filtered_companies else None,
        help="Select a company to view detailed sales information"
    )
    
    if selected_company:
        # Show company overview
        company_summary = company_db.get_company_summary(selected_company)
        show_company_overview(company_summary)
        
        return selected_company
    
    return None

def show_company_overview(company_summary):
    """Display company overview metrics"""
    if not company_summary:
        return
    
    company_info = company_summary.get('company_info', {})
    
    # Company header
    st.markdown(f"## {company_info.get('name', 'Unknown Company')}")
    st.markdown(f"**Industry:** {company_info.get('industry', 'N/A')} | **Domain:** {company_info.get('domain', 'N/A')}")
    
    # Key metrics row
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.metric("Pipeline Value", f"${company_summary.get('pipeline_value', 0):,}")
    
    with col2:
        st.metric("Active Deals", company_summary.get('active_deals', 0))
    
    with col3:
        st.metric("Total Interactions", company_summary.get('total_interactions', 0))
    
    with col4:
        st.metric("Total Meetings", company_summary.get('total_meetings', 0))
    
    with col5:
        health_score = company_summary.get('health_score', 0)
        st.metric("Health Score", f"{health_score}/100")

    st.caption(f"Communications logged: {company_summary.get('total_communications', 0)}")
    
    # Company details
    st.divider()
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Company Information")
        st.write(f"**ARR:** ${company_info.get('arr', 0):,}")
        st.write(f"**Industry:** {company_info.get('industry', 'N/A')}")
        st.write(f"**Domain:** {company_info.get('domain', 'N/A')}")
        st.write(f"**Health Status:** {company_info.get('health', 'N/A')}")
        st.write(f"**Created:** {company_info.get('created_at', 'N/A')[:10]}")
    
    with col2:
        st.subheader("Key Contacts")
        contacts = company_summary.get('key_contacts', [])
        if contacts:
            for contact in contacts:
                st.write(f"**{contact.get('Name', 'N/A')}**")
                st.write(f"{contact.get('Position', 'N/A')} - {contact.get('Email', 'N/A')}")
                st.write("---")
        else:
            st.info("No contacts available")
    
    # Latest activity
    latest_activity = company_summary.get('latest_activity', {})
    if latest_activity.get('type') != 'none':
        st.subheader("Latest Activity")
        activity_data = latest_activity.get('data', {})
        activity_type = latest_activity.get('type', '')
        
        if activity_type == 'interaction':
            st.write(f"**{activity_data.get('Type', 'N/A')}** on {activity_data.get('Date', 'N/A')}")
            st.write(activity_data.get('Summary', ''))
        elif activity_type == 'meeting':
            st.write(f"**Meeting** on {activity_data.get('date', 'N/A')[:10]}")
            st.write(activity_data.get('title', ''))
            st.write(f"Attendees: {len(activity_data.get('customer_attendees', []))} customers, {len(activity_data.get('our_representatives', []))} reps")
        elif activity_type == 'communication':
            st.write(f"**{activity_data.get('channel', 'Communication')}** on {activity_data.get('timestamp', 'N/A')[:10]}")
            st.write(activity_data.get('subject', ''))
            st.write(activity_data.get('summary', ''))

def show_company_tabs(selected_company):
    """Show company-specific tabbed interface"""
    if not selected_company:
        return
    
    tab1, tab2, tab3, tab4, tab5, tab6, tab7 = st.tabs([
        "Deals", 
        "Interactions", 
        "Meetings", 
        "Contacts", 
        "Analytics",
        "Timeline",
        "Mapping"
    ])
    
    with tab1:
        show_company_deals(selected_company)
    
    with tab2:
        show_company_interactions(selected_company)
    
    with tab3:
        show_company_meetings(selected_company)
    
    with tab4:
        show_company_contacts(selected_company)
    
    with tab5:
        show_company_analytics(selected_company)
    
    with tab6:
        show_company_timeline(selected_company)

    with tab7:
        show_mapping_correction(selected_company)

def show_company_deals(company_name):
    """Display all deals for specific company"""
    st.subheader(f"Deals for {company_name}")
    
    company_data = company_db.get_company_data(company_name)
    deals = company_data.get('deals', [])
    
    if not deals:
        st.info("No deals found for this company")
        return
    
    # Convert to DataFrame for display
    df_deals = pd.DataFrame(deals)
    
    # Stage distribution
    st.subheader("Deal Pipeline")
    stage_counts = df_deals['Stage'].value_counts()
    fig = px.bar(x=stage_counts.index, y=stage_counts.values, title="Deals by Stage")
    fig.update_xaxes(title="Stage")
    fig.update_yaxes(title="Number of Deals")
    st.plotly_chart(fig, use_container_width=True)
    
    # Deals table
    st.subheader("Deal Details")
    required_cols = [
    'Deal_ID',
    'Deal_Name',
    'Stage',
    'Value',
    'Close_Date',
    'Health',
    'Engagement_Score'
]

# Add missing columns safely
    for col in required_cols:
        if col not in df_deals.columns:
            df_deals[col] = "N/A"

    st.dataframe(
        df_deals[required_cols],
        use_container_width=True,
        hide_index=True
        )

def show_company_interactions(company_name):
    """Display all interactions for specific company"""
    st.subheader(f"Interactions with {company_name}")
    
    company_data = company_db.get_company_data(company_name)
    interactions = company_data.get('interactions', [])
    
    if not interactions:
        st.info("No interactions found for this company")
        return
    
    # Convert to DataFrame and sort by date
    df_interactions = pd.DataFrame(interactions)
    if 'Contact' not in df_interactions.columns:
        df_interactions['Contact'] = 'N/A'
    if 'Summary' not in df_interactions.columns:
        df_interactions['Summary'] = ''
        
    df_interactions['Date'] = pd.to_datetime(df_interactions['Date'])
    df_interactions = df_interactions.sort_values('Date', ascending=False)
    
    # Interaction timeline
    st.subheader("Interaction Timeline")
    fig = px.scatter(
        df_interactions, 
        x='Date', 
        y='Type',
        color='Type',
        title="Interaction Timeline",
        hover_data=['Contact', 'Summary']
    )
    st.plotly_chart(fig, use_container_width=True)
    
    # Interactions table
    st.subheader("Interaction Details")
    st.dataframe(df_interactions[['Date', 'Type', 'Contact', 'Summary']], use_container_width=True)

def show_company_meetings(company_name):
    """Display all meetings for specific company"""
    st.subheader(f"Meetings with {company_name}")
    
    company_data = company_db.get_company_data(company_name)
    meetings = company_data.get('meetings', [])
    
    if not meetings:
        st.info("No meetings found for this company")
        return
    
    # Sort meetings by date
    meetings_sorted = sorted(meetings, key=lambda x: x.get('date', ''), reverse=True)
    
    for meeting in meetings_sorted:
        with st.expander(f"{meeting.get('title', 'Meeting')} - {meeting.get('date', '')[:10]}"):
            col1, col2 = st.columns(2)
            
            with col1:
                st.write("**Customer Attendees:**")
                customer_attendees = meeting.get('customer_attendees', [])
                if customer_attendees:
                    for attendee in customer_attendees:
                        st.write(f"· {attendee.get('name', 'N/A')} ({attendee.get('email', 'N/A')})")
                else:
                    st.write("No customer attendees recorded")
            
            with col2:
                st.write("**Our Representatives:**")
                our_reps = meeting.get('our_representatives', [])
                if our_reps:
                    for rep in our_reps:
                        st.write(f"· {rep.get('name', 'N/A')} ({rep.get('email', 'N/A')})")
                else:
                    st.write("No representatives recorded")
            
            st.write(f"**Duration:** {meeting.get('duration', 0)} minutes")
            st.write(f"**Type:** {meeting.get('meeting_type', 'N/A')}")
            
            meeting_link = meeting.get('meeting_link', '')
            if meeting_link:
                st.write(f"**Meeting Link:** [Join Meeting]({meeting_link})")
            
            description = meeting.get('description', '')
            if description:
                st.write(f"**Description:** {description}")

            st.markdown("**Meeting Notes & Action Items**")
            default_outcome = meeting.get("outcome", "")
            default_actions = "\n".join(meeting.get("action_items", []))
            outcome_text = st.text_area(
                "Outcome",
                value=default_outcome,
                key=f"meeting_outcome_{meeting.get('meeting_id')}",
            )
            action_items_text = st.text_area(
                "Action items (one per line)",
                value=default_actions,
                key=f"meeting_actions_{meeting.get('meeting_id')}",
            )
            if st.button("Save Notes", key=f"save_notes_{meeting.get('meeting_id')}"):
                action_items = [a.strip() for a in action_items_text.splitlines() if a.strip()]
                updated = company_db.update_meeting_notes(
                    company_name,
                    meeting.get("meeting_id", ""),
                    outcome_text.strip(),
                    action_items,
                )
                if updated:
                    st.success("Meeting notes updated.")
                else:
                    st.error("Unable to update notes for this meeting.")

def show_company_contacts(company_name):
    """Display all contacts for specific company"""
    st.subheader(f"Contacts at {company_name}")
    
    company_data = company_db.get_company_data(company_name)
    contacts = company_data.get('contacts', [])
    
    if not contacts:
        st.info("No contacts found for this company")
        return
    
    # Contacts table
    df_contacts = pd.DataFrame(contacts)
    st.dataframe(df_contacts, use_container_width=True)

def show_company_analytics(company_name):
    """Display analytics for specific company"""
    st.subheader(f"Analytics for {company_name}")
    
    company_data = company_db.get_company_data(company_name)
    
    # Deal analytics
    deals = company_data.get('deals', [])
    if deals:
        st.subheader("Deal Analytics")
        df_deals = pd.DataFrame(deals)
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Deal value distribution
            fig = px.histogram(df_deals, x='Value', title="Deal Value Distribution")
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Engagement score distribution
            if 'Engagement_Score' in df_deals.columns:
                fig = px.histogram(df_deals, x='Engagement_Score', title="Engagement Score Distribution")
                st.plotly_chart(fig, use_container_width=True)
    
    # Meeting analytics
    meetings = company_data.get('meetings', [])
    if meetings:
        st.subheader("Meeting Analytics")
        
        # Meeting frequency over time
        meeting_dates = [datetime.fromisoformat(m.get('date', '').replace('Z', '+00:00')) for m in meetings if m.get('date')]
        if meeting_dates:
            df_meetings = pd.DataFrame({'date': meeting_dates})
            df_meetings['month'] = df_meetings['date'].dt.to_period('M')
            monthly_meetings = df_meetings.groupby('month').size()
            
            fig = px.line(x=monthly_meetings.index.astype(str), y=monthly_meetings.values, title="Meeting Frequency Over Time")
            fig.update_xaxes(title="Month")
            fig.update_yaxes(title="Number of Meetings")
            st.plotly_chart(fig, use_container_width=True)

def show_company_timeline(company_name):
    """Display a unified company timeline across meetings/interactions/communications."""
    st.subheader(f"Timeline for {company_name}")
    timeline = company_db.get_company_timeline(company_name)
    if not timeline:
        st.info("No timeline events available.")
        return
    for event in timeline:
        event_type = event.get("type", "event").title()
        title = event.get("title", "")
        timestamp = event.get("timestamp", "")
        summary = event.get("summary", "")
        with st.expander(f"{event_type}: {title} ({str(timestamp)[:19]})"):
            st.write(summary if summary else "No summary provided.")
            st.json(event.get("meta", {}))

def show_mapping_correction(company_name):
    """Manual mapping correction UI for communication events."""
    st.subheader("Manual Mapping Correction")
    company_data = company_db.get_company_data(company_name)
    communications = company_data.get("communications", [])
    if not communications:
        st.info("No communication events available for remapping.")
        return
    target_companies = company_db.get_all_companies()
    for comm in communications:
        comm_id = comm.get("communication_id", "")
        subject = comm.get("subject", "") or comm.get("summary", "")
        current_company = company_name
        col1, col2 = st.columns([3, 2])
        with col1:
            st.write(f"**{subject or 'Untitled communication'}**")
            st.caption(f"ID: {comm_id} | Current: {current_company}")
        with col2:
            new_company = st.selectbox(
                "Reassign to",
                options=target_companies,
                index=target_companies.index(current_company) if current_company in target_companies else 0,
                key=f"remap_target_{comm_id}",
            )
            if st.button("Apply", key=f"remap_apply_{comm_id}") and new_company != current_company:
                moved = company_db.reassign_communication_company(comm_id, new_company)
                if moved:
                    st.success(f"Moved communication to {new_company}")
                    st.rerun()
                else:
                    st.error("Failed to remap communication.")
