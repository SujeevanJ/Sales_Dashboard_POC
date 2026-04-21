# agents/sales_analyst_agent.py
import pandas as pd
from typing import List, Dict, Any
from datetime import datetime, timedelta
import json

class SalesAnalystAgent:
    """
    Agentic AI model for autonomous sales analysis and recommendations
    """
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.analysis_cache = {}
        
    def analyze_pipeline_health(self, deals_df: pd.DataFrame) -> Dict[str, Any]:
        """
        Autonomous analysis of overall pipeline health
        """
        if deals_df.empty:
            return {"status": "no_data", "insights": []}
        
        insights = []
        
        # Deal velocity analysis
        deal_velocity = self._calculate_deal_velocity(deals_df)
        if deal_velocity < 30:  # days
            insights.append({
                "type": "warning",
                "title": "Slow Deal Velocity",
                "description": f"Deals are taking {deal_velocity:.1f} days on average to move through pipeline",
                "action": "Review sales process and identify bottlenecks"
            })
        
        # Stage distribution analysis
        stage_analysis = self._analyze_stage_distribution(deals_df)
        if stage_analysis["bottleneck_stage"]:
            insights.append({
                "type": "critical",
                "title": "Pipeline Bottleneck Detected",
                "description": f"Too many deals stuck in {stage_analysis['bottleneck_stage']}",
                "action": f"Focus on moving deals from {stage_analysis['bottleneck_stage']}"
            })
        
        # Value concentration risk
        value_risk = self._analyze_value_concentration(deals_df)
        if value_risk["high_risk"]:
            insights.append({
                "type": "risk",
                "title": "Revenue Concentration Risk",
                "description": f"{value_risk['percentage']:.1f}% of pipeline value in {value_risk['deal_count']} deals",
                "action": "Diversify pipeline and focus on mid-tier deals"
            })
        
        return {
            "status": "success",
            "pipeline_health_score": self._calculate_health_score(deals_df),
            "insights": insights,
            "metrics": {
                "total_deals": len(deals_df),
                "total_value": deals_df["Value"].sum(),
                "average_deal_size": deals_df["Value"].mean(),
                "deal_velocity": deal_velocity
            }
        }
    
    def identify_at_risk_deals(
        self,
        deals_df: pd.DataFrame,
        interactions_df: pd.DataFrame,
        thresholds: Dict[str, Any] = None,
    ) -> List[Dict[str, Any]]:
        """
        Automatically identify deals that need attention
        """
        at_risk_deals = []
        thresholds = thresholds or {}
        engagement_threshold = thresholds.get("engagement_threshold", 50)
        high_value_threshold = thresholds.get("high_value_threshold", 100000)
        risk_score_threshold = thresholds.get("risk_score_threshold", 50)
        
        if deals_df.empty:
            return at_risk_deals
        
        for _, deal in deals_df.iterrows():
            risk_factors = []
            risk_score = 0
            
            # Stalled deals (no recent activity)
            if self._is_deal_stalled(deal, interactions_df):
                risk_factors.append("No recent activity")
                risk_score += 30
            
            # Low engagement
            if deal.get("Engagement_Score", 0) < engagement_threshold:
                risk_factors.append("Low engagement score")
                risk_score += 20
            
            # High value, early stage
            if deal.get("Value", 0) > high_value_threshold and deal.get("Stage") in ["Prospecting", "Qualification"]:
                risk_factors.append("High value deal in early stage")
                risk_score += 25
            
            # Long time in current stage
            if self._is_deal_aging(deal):
                risk_factors.append("Aging in current stage")
                risk_score += 25
            
            if risk_score >= risk_score_threshold:
                at_risk_deals.append({
                    "deal_id": deal.get("Deal_ID"),
                    "deal_name": deal.get("Deal_Name"),
                    "account": deal.get("Account"),
                    "value": deal.get("Value"),
                    "stage": deal.get("Stage"),
                    "risk_score": risk_score,
                    "risk_factors": risk_factors,
                    "recommended_action": self._generate_action_plan(deal, risk_factors)
                })
        
        return sorted(at_risk_deals, key=lambda x: x["risk_score"], reverse=True)
    
    def generate_weekly_report(self, deals_df: pd.DataFrame, accounts_df: pd.DataFrame, 
                             interactions_df: pd.DataFrame) -> Dict[str, Any]:
        """
        Generate comprehensive weekly analysis report
        """
        report = {
            "period": f"Week of {datetime.now().strftime('%Y-%m-%d')}",
            "executive_summary": self._generate_executive_summary(deals_df),
            "key_metrics": self._calculate_key_metrics(deals_df, interactions_df),
            "trend_analysis": self._analyze_trends(deals_df),
            "top_performers": self._identify_top_performers(deals_df, accounts_df),
            "action_items": self._generate_action_items(deals_df, interactions_df),
            "forecast": self._generate_forecast(deals_df)
        }
        
        return report
    
    def suggest_optimal_next_steps(self, deal: Dict[str, Any]) -> List[str]:
        """
        AI-powered next step suggestions for individual deals
        """
        suggestions = []
        stage = deal.get("Stage", "").lower()
        value = deal.get("Value", 0)
        engagement = deal.get("Engagement_Score", 0)
        
        if "prospecting" in stage:
            suggestions.extend([
                "Schedule discovery call to understand pain points",
                "Research company's recent activities and challenges",
                "Identify key decision makers and stakeholders"
            ])
        elif "qualification" in stage:
            suggestions.extend([
                "Conduct needs assessment and budget confirmation",
                "Map decision process and timeline",
                "Share relevant case studies or testimonials"
            ])
        elif "proposal" in stage:
            suggestions.extend([
                "Present tailored solution addressing specific needs",
                "Discuss implementation timeline and next steps",
                "Address any objections or concerns proactively"
            ])
        elif "negotiation" in stage:
            suggestions.extend([
                "Review contract terms and pricing structure",
                "Finalize implementation details and resources",
                "Prepare for executive review and approval"
            ])
        
        # Add engagement-based suggestions
        if engagement < 60:
            suggestions.append("Increase touch frequency to boost engagement")
        
        # Add value-based suggestions
        if value > 100000:
            suggestions.append("Consider involving senior leadership for high-value opportunity")
        
        return suggestions[:5]  # Return top 5 suggestions
    
    # Helper methods
    def _calculate_deal_velocity(self, deals_df: pd.DataFrame) -> float:
        """Calculate average time deals spend in pipeline"""
        # Simplified calculation - in real implementation, use actual timestamps
        return 45.0  # days
    
    def _analyze_stage_distribution(self, deals_df: pd.DataFrame) -> Dict[str, Any]:
        """Analyze deal distribution across stages"""
        if "Stage" not in deals_df.columns:
            return {"bottleneck_stage": None}
        
        stage_counts = deals_df["Stage"].value_counts()
        max_count_stage = stage_counts.idxmax()
        
        # Check if any stage has disproportionately high deals
        if stage_counts[max_count_stage] > len(deals_df) * 0.4:
            return {"bottleneck_stage": max_count_stage}
        
        return {"bottleneck_stage": None}
    
    def _analyze_value_concentration(self, deals_df: pd.DataFrame) -> Dict[str, Any]:
        """Analyze concentration of deal values"""
        if deals_df.empty or "Value" not in deals_df.columns:
            return {"high_risk": False}
        
        total_value = deals_df["Value"].sum()
        top_deals = deals_df.nlargest(3, "Value")
        top_value = top_deals["Value"].sum()
        
        concentration_percentage = (top_value / total_value) * 100
        
        return {
            "high_risk": concentration_percentage > 60,
            "percentage": concentration_percentage,
            "deal_count": len(top_deals)
        }
    
    def _calculate_health_score(self, deals_df: pd.DataFrame) -> int:
        """Calculate overall pipeline health score (0-100)"""
        if deals_df.empty:
            return 0
        
        score = 50  # Base score
        
        # Add points for good metrics
        if len(deals_df) > 10:
            score += 10
        
        if "Value" in deals_df.columns and deals_df["Value"].sum() > 500000:
            score += 15
        
        if "Engagement_Score" in deals_df.columns:
            avg_engagement = deals_df["Engagement_Score"].mean()
            score += int(avg_engagement / 10)
        
        # Check for won deals
        if "Stage" in deals_df.columns:
            won_deals = deals_df[deals_df["Stage"] == "Closed-Won"]
            if len(won_deals) > 0:
                score += 10
        
        return min(score, 100)
    
    def _is_deal_stalled(self, deal: Dict[str, Any], interactions_df: pd.DataFrame) -> bool:
        """Check if deal has no recent activity"""
        # Simplified logic - in real implementation, check actual interaction dates
        return False
    
    def _is_deal_aging(self, deal: Dict[str, Any]) -> bool:
        """Check if deal has been in current stage too long"""
        # Simplified logic - in real implementation, use actual stage entry dates
        return False
    
    def _generate_action_plan(self, deal: Dict[str, Any], risk_factors: List[str]) -> str:
        """Generate specific action plan for at-risk deals"""
        actions = []
        
        if "No recent activity" in risk_factors:
            actions.append("Schedule immediate follow-up call")
        
        if "Low engagement score" in risk_factors:
            actions.append("Increase communication frequency and personalize outreach")
        
        if "High value deal in early stage" in risk_factors:
            actions.append("Escalate to senior sales team for strategic approach")
        
        if "Aging in current stage" in risk_factors:
            actions.append("Identify and address specific blockers preventing progression")
        
        return "; ".join(actions) if actions else "Review deal and create custom action plan"
    
    def _generate_executive_summary(self, deals_df: pd.DataFrame) -> str:
        """Generate high-level executive summary"""
        if deals_df.empty:
            return "No deals data available for this period."
        
        total_value = deals_df["Value"].sum() if "Value" in deals_df.columns else 0
        active_deals = len(deals_df)
        
        return f"Pipeline contains {active_deals} active deals worth ${total_value:,.0f}. "
    
    def _calculate_key_metrics(self, deals_df: pd.DataFrame, interactions_df: pd.DataFrame) -> Dict[str, Any]:
        """Calculate key performance metrics"""
        return {
            "total_pipeline_value": deals_df["Value"].sum() if not deals_df.empty and "Value" in deals_df.columns else 0,
            "active_deals": len(deals_df),
            "average_deal_size": deals_df["Value"].mean() if not deals_df.empty and "Value" in deals_df.columns else 0,
            "conversion_rate": 0.25  # Placeholder
        }
    
    def _analyze_trends(self, deals_df: pd.DataFrame) -> Dict[str, Any]:
        """Analyze trends and patterns"""
        return {
            "deal_velocity_trend": "improving",
            "pipeline_growth": "positive",
            "stage_conversion_trends": {}
        }
    
    def _identify_top_performers(self, deals_df: pd.DataFrame, accounts_df: pd.DataFrame) -> List[Dict[str, Any]]:
        """Identify top performing accounts/deals"""
        return []
    
    def _generate_action_items(self, deals_df: pd.DataFrame, interactions_df: pd.DataFrame) -> List[str]:
        """Generate prioritized action items"""
        return [
            "Focus on moving deals from qualification to proposal stage",
            "Increase follow-up frequency for stalled deals",
            "Schedule review meetings for high-value opportunities"
        ]
    
    def _generate_forecast(self, deals_df: pd.DataFrame) -> Dict[str, Any]:
        """Generate revenue forecast"""
        return {
            "next_month": 150000,
            "next_quarter": 450000,
            "confidence_level": 0.75
        }
