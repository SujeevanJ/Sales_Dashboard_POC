# data_sources/web_scraper_fetcher.py
import pandas as pd
import requests
from bs4 import BeautifulSoup
import json
import streamlit as st
import random
from datetime import datetime, timedelta
import time
import re

def fetch_web_scraper_data(target_urls=None, scrape_type="company_info"):
    """
    Fetch sales intelligence data from web sources
    """
    if not target_urls:
        # Use default sample URLs for demonstration
        target_urls = [
            "https://news.ycombinator.com",
            "https://techcrunch.com",
            "https://www.crunchbase.com"
        ]
    
    try:
        all_data = []
        
        for url in target_urls:
            st.info(f"Scraping data from: {url}")
            try:
                data = scrape_website(url, scrape_type)
                if data:
                    all_data.extend(data)
                time.sleep(1)  # Be respectful to websites
            except Exception as e:
                st.warning(f"Could not scrape {url}: {str(e)}")
                continue
        
        if not all_data:
            st.warning("No data scraped from provided URLs. Using sample data.")
            return _generate_sample_web_data()
        
        st.success(f"Successfully scraped data from {len(target_urls)} sources")
        
        # Transform scraped data to expected format
        deals_df, accounts_df, interactions_df = _transform_web_data(all_data)
        
        # Generate revenue time series
        revenue_ts = _generate_web_revenue_ts(deals_df)
        
        return deals_df, accounts_df, interactions_df, revenue_ts
        
    except Exception as e:
        st.error(f"Error in web scraping: {str(e)}")
        st.info("Using sample web data for demonstration...")
        return _generate_sample_web_data()

def scrape_website(url, scrape_type="company_info"):
    """
    Scrape data from a specific website
    """
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.content, 'html.parser')
        
        if scrape_type == "company_info":
            return extract_company_info(soup, url)
        elif scrape_type == "market_trends":
            return extract_market_trends(soup, url)
        elif scrape_type == "competitor_data":
            return extract_competitor_data(soup, url)
        else:
            return extract_general_data(soup, url)
            
    except Exception as e:
        st.error(f"Error scraping {url}: {str(e)}")
        return []

def extract_company_info(soup, url):
    """
    Extract company information from website
    """
    data = []
    
    # Try to find company names, descriptions, etc.
    title = soup.find('title')
    if title:
        company_name = title.get_text().strip().split('|')[0].split('-')[0]
        
        # Look for common company info patterns
        description = ""
        desc_tags = soup.find_all(['p', 'div'], class_=re.compile(r'desc|about|summary', re.I))
        if desc_tags:
            description = desc_tags[0].get_text().strip()[:200]
        
        # Look for pricing information
        price_text = ""
        price_tags = soup.find_all(text=re.compile(r'\$\d+|\d+\$|price|pricing', re.I))
        if price_tags:
            price_text = str(price_tags[0])
        
        company_data = {
            "source_url": url,
            "company_name": company_name,
            "description": description,
            "price_info": price_text,
            "scraped_at": datetime.now().isoformat()
        }
        
        data.append(company_data)
    
    return data

def extract_market_trends(soup, url):
    """
    Extract market trends and news
    """
    data = []
    
    # Look for headlines, articles, news items
    headlines = soup.find_all(['h1', 'h2', 'h3'], limit=10)
    
    for headline in headlines:
        text = headline.get_text().strip()
        if len(text) > 10:  # Filter out very short texts
            trend_data = {
                "source_url": url,
                "headline": text,
                "type": "market_trend",
                "scraped_at": datetime.now().isoformat()
            }
            data.append(trend_data)
    
    return data

def extract_competitor_data(soup, url):
    """
    Extract competitor information
    """
    data = []
    
    # Look for competitor mentions, comparisons, etc.
    competitor_keywords = ['competitor', 'alternative', 'vs', 'comparison', 'review']
    
    for keyword in competitor_keywords:
        elements = soup.find_all(text=re.compile(keyword, re.I))
        for element in elements[:5]:  # Limit to avoid too much data
            competitor_data = {
                "source_url": url,
                "competitor_info": str(element).strip(),
                "keyword": keyword,
                "scraped_at": datetime.now().isoformat()
            }
            data.append(competitor_data)
    
    return data

def extract_general_data(soup, url):
    """
    Extract general business data
    """
    data = []
    
    # Extract text content that might be business-relevant
    business_keywords = ['revenue', 'sales', 'customer', 'client', 'market', 'growth']
    
    for keyword in business_keywords:
        elements = soup.find_all(text=re.compile(keyword, re.I))
        for element in elements[:3]:  # Limit results
            text = str(element).strip()
            if len(text) > 20:  # Filter for meaningful content
                business_data = {
                    "source_url": url,
                    "business_info": text,
                    "keyword": keyword,
                    "scraped_at": datetime.now().isoformat()
                }
                data.append(business_data)
    
    return data

def _transform_web_data(scraped_data):
    """
    Transform web scraped data to expected format
    """
    deals_df = pd.DataFrame()
    accounts_df = pd.DataFrame()
    interactions_df = pd.DataFrame()
    
    if not scraped_data:
        return deals_df, accounts_df, interactions_df
    
    # Create deals from scraped company info
    deals_data = []
    accounts_data = []
    interactions_data = []
    
    for item in scraped_data:
        # Create deals from company information
        if 'company_name' in item:
            deal = {
                "Deal_ID": f"WEB_{random.randint(1000, 9999)}",
                "Account": item.get('company_name', 'Unknown Company'),
                "Deal_Name": f"Lead from {item.get('source_url', 'Web Source')}",
                "Stage": "Prospecting",
                "Value": random.randint(25000, 150000),
                "Close_Date": (datetime.now() + timedelta(days=random.randint(30, 90))).strftime("%Y-%m-%d"),
                "Health": "Good",
                "Risk_Alerts": "Web-generated lead",
                "Engagement_Score": random.randint(40, 80),
                "Playbook_Adherence": f"{random.randint(60, 85)}%",
                "Last_Activity": datetime.now().strftime("%Y-%m-%d"),
                "Competitor_Signals": item.get('price_info', '')
            }
            deals_data.append(deal)
            
            # Create corresponding account
            account = {
                "Account": item.get('company_name', 'Unknown Company'),
                "Industry": "Technology",  # Default industry
                "ARR": random.randint(50000, 300000),
                "Health": "Good",
                "Engagement_Score": random.randint(60, 85),
                "Domain": item.get('source_url', '')
            }
            accounts_data.append(account)
        
        # Create interactions from market trends
        if 'headline' in item:
            interaction = {
                "Date": datetime.now().strftime("%Y-%m-%d"),
                "Type": "Market Research",
                "Account": "Market Intelligence",
                "Deal_ID": None,
                "Contact": "Web Scraper",
                "Summary": f"Trend: {item.get('headline', '')[:100]}",
                "Mapped_By_AI": "Web Scraper"
            }
            interactions_data.append(interaction)
        
        # Create interactions from competitor data
        if 'competitor_info' in item:
            interaction = {
                "Date": datetime.now().strftime("%Y-%m-%d"),
                "Type": "Competitive Analysis",
                "Account": "Competitive Intelligence",
                "Deal_ID": None,
                "Contact": "Web Scraper",
                "Summary": f"Competitor Info: {item.get('competitor_info', '')[:100]}",
                "Mapped_By_AI": "Web Scraper"
            }
            interactions_data.append(interaction)
    
    # Convert to DataFrames
    if deals_data:
        deals_df = pd.DataFrame(deals_data)
    
    if accounts_data:
        accounts_df = pd.DataFrame(accounts_data)
    
    if interactions_data:
        interactions_df = pd.DataFrame(interactions_data)
    
    return deals_df, accounts_df, interactions_df

def _generate_web_revenue_ts(deals_df):
    """
    Generate revenue time series from web scraped data
    """
    if deals_df.empty:
        return pd.DataFrame()
    
    # Generate revenue data based on web leads
    dates = pd.date_range(start=datetime.now() - pd.Timedelta(days=90), periods=13, freq="7D")
    base_revenue = len(deals_df) * 15000  # Estimate based on number of web leads
    
    revenue_data = {
        "Week": dates.strftime("%Y-%m-%d"),
        "Captured_Revenue": [base_revenue + random.randint(-10000, 20000) for _ in range(13)],
        "Target_Revenue": [base_revenue * 1.3 + random.randint(-5000, 15000) for _ in range(13)]
    }
    
    return pd.DataFrame(revenue_data)

def _generate_sample_web_data():
    """
    Generate sample web scraped data for demonstration
    """
    st.info("Using sample web scraped data for demonstration")
    
    # Sample deals from web sources
    deals_data = []
    web_companies = ["DataTech", "CloudFirst", "AI Startup", "FinTech Pro", "HealthTech Plus"]
    
    for i, company in enumerate(web_companies):
        deal = {
            "Deal_ID": f"WEB_SAMPLE_{i+1}",
            "Account": company,
            "Deal_Name": f"Web Lead - {company}",
            "Stage": random.choice(["Prospecting", "Qualification"]),
            "Value": random.randint(30000, 120000),
            "Close_Date": (datetime.now() + timedelta(days=random.randint(45, 120))).strftime("%Y-%m-%d"),
            "Health": "Good",
            "Risk_Alerts": "New web lead",
            "Engagement_Score": random.randint(40, 75),
            "Playbook_Adherence": f"{random.randint(60, 80)}%",
            "Last_Activity": datetime.now().strftime("%Y-%m-%d"),
            "Competitor_Signals": "Web research indicates competition"
        }
        deals_data.append(deal)
    
    deals_df = pd.DataFrame(deals_data)
    
    # Sample accounts
    accounts_data = []
    for company in web_companies:
        account = {
            "Account": company,
            "Industry": random.choice(["SaaS", "FinTech", "HealthTech", "E-commerce"]),
            "ARR": random.randint(80000, 600000),
            "Health": "Good",
            "Engagement_Score": random.randint(65, 85),
            "Domain": f"www.{company.lower().replace(' ', '')}.com"
        }
        accounts_data.append(account)
    
    accounts_df = pd.DataFrame(accounts_data)
    
    # Sample interactions (market intelligence)
    interactions_data = []
    market_topics = ["AI trends", "Cloud adoption", "Digital transformation", "Market growth", "Competitor analysis"]
    
    for i, topic in enumerate(market_topics):
        interaction = {
            "Date": (datetime.now() - timedelta(days=random.randint(0, 30))).strftime("%Y-%m-%d"),
            "Type": "Market Intelligence",
            "Account": "Market Research",
            "Deal_ID": None,
            "Contact": "Web Scraper",
            "Summary": f"Web research: {topic} insights gathered",
            "Mapped_By_AI": "Web Scraper"
        }
        interactions_data.append(interaction)
    
    interactions_df = pd.DataFrame(interactions_data)
    
    # Sample revenue
    revenue_ts = pd.DataFrame({
        "Week": pd.date_range(start=datetime.now() - pd.Timedelta(days=90), periods=13, freq="7D").strftime("%Y-%m-%d"),
        "Captured_Revenue": [random.randint(60000, 120000) for _ in range(13)],
        "Target_Revenue": [random.randint(80000, 150000) for _ in range(13)]
    })
    
    return deals_df, accounts_df, interactions_df, revenue_ts

def fetch_company_intelligence(company_name=None):
    """
    Fetch specific company intelligence from web sources
    """
    if not company_name:
        return {}
    
    # This would integrate with multiple free APIs
    # For now, return sample intelligence
    intelligence = {
        "company_name": company_name,
        "industry": random.choice(["Technology", "Healthcare", "Finance", "Retail"]),
        "estimated_revenue": f"${random.randint(10, 500)}M",
        "employee_count": f"{random.randint(50, 5000)}",
        "recent_news": f"Recent funding round of ${random.randint(1, 50)}M",
        "competitors": [f"Competitor {i}" for i in range(1, 4)],
        "technologies": ["Cloud", "AI", "Mobile"],
        "market_position": random.choice(["Leader", "Challenger", "Visionary"]),
        "growth_rate": f"{random.randint(10, 100)}%",
        "scraped_at": datetime.now().isoformat()
    }
    
    return intelligence
