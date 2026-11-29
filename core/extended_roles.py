"""
CareerLens AI - Extended Market Data
Provides skill data for 12 target roles.
Data is project-curated for educational purposes.
Roles are labeled accordingly.
"""
from __future__ import annotations

# This data supplements the existing Excel dataset with 10 additional roles.
# Demand percentages are curated based on common industry patterns
# and are intended for educational demonstration purposes.
# They are NOT externally validated market statistics.

EXTENDED_ROLES_DATA = [
    # ── Product Manager ──────────────────────────────────────────
    {"Role": "Product Manager", "Standardized_Skill": "Product Roadmap", "Skill_Category": "Product Management", "JD_Frequency": 42, "Demand_Percentage": 84, "Demand_Level": "High", "Use_In_Fit_Score": "Yes"},
    {"Role": "Product Manager", "Standardized_Skill": "Stakeholder Management", "Skill_Category": "Business", "JD_Frequency": 38, "Demand_Percentage": 76, "Demand_Level": "High", "Use_In_Fit_Score": "Yes"},
    {"Role": "Product Manager", "Standardized_Skill": "Agile", "Skill_Category": "Methodology", "JD_Frequency": 35, "Demand_Percentage": 70, "Demand_Level": "High", "Use_In_Fit_Score": "Yes"},
    {"Role": "Product Manager", "Standardized_Skill": "User Research", "Skill_Category": "Product Management", "JD_Frequency": 32, "Demand_Percentage": 64, "Demand_Level": "High", "Use_In_Fit_Score": "Yes"},
    {"Role": "Product Manager", "Standardized_Skill": "Requirements Gathering", "Skill_Category": "Business Analysis", "JD_Frequency": 30, "Demand_Percentage": 60, "Demand_Level": "High", "Use_In_Fit_Score": "Yes"},
    {"Role": "Product Manager", "Standardized_Skill": "Data Analysis", "Skill_Category": "Analytical", "JD_Frequency": 28, "Demand_Percentage": 56, "Demand_Level": "High", "Use_In_Fit_Score": "Yes"},
    {"Role": "Product Manager", "Standardized_Skill": "Communication", "Skill_Category": "Soft Skill", "JD_Frequency": 27, "Demand_Percentage": 54, "Demand_Level": "High", "Use_In_Fit_Score": "Yes"},
    {"Role": "Product Manager", "Standardized_Skill": "SQL", "Skill_Category": "Technical", "JD_Frequency": 22, "Demand_Percentage": 44, "Demand_Level": "Medium", "Use_In_Fit_Score": "Yes"},
    {"Role": "Product Manager", "Standardized_Skill": "Market Research", "Skill_Category": "Business", "JD_Frequency": 20, "Demand_Percentage": 40, "Demand_Level": "Medium", "Use_In_Fit_Score": "Yes"},
    {"Role": "Product Manager", "Standardized_Skill": "Jira", "Skill_Category": "Tool", "JD_Frequency": 18, "Demand_Percentage": 36, "Demand_Level": "Medium", "Use_In_Fit_Score": "Yes"},
    {"Role": "Product Manager", "Standardized_Skill": "Problem Solving", "Skill_Category": "Soft Skill", "JD_Frequency": 17, "Demand_Percentage": 34, "Demand_Level": "Medium", "Use_In_Fit_Score": "Yes"},
    {"Role": "Product Manager", "Standardized_Skill": "Project Management", "Skill_Category": "Business", "JD_Frequency": 16, "Demand_Percentage": 32, "Demand_Level": "Medium", "Use_In_Fit_Score": "Yes"},
    {"Role": "Product Manager", "Standardized_Skill": "Scrum", "Skill_Category": "Methodology", "JD_Frequency": 15, "Demand_Percentage": 30, "Demand_Level": "Medium", "Use_In_Fit_Score": "Yes"},
    {"Role": "Product Manager", "Standardized_Skill": "Analytical Thinking", "Skill_Category": "Soft Skill", "JD_Frequency": 14, "Demand_Percentage": 28, "Demand_Level": "Medium", "Use_In_Fit_Score": "Yes"},
    {"Role": "Product Manager", "Standardized_Skill": "Presentation", "Skill_Category": "Soft Skill", "JD_Frequency": 13, "Demand_Percentage": 26, "Demand_Level": "Medium", "Use_In_Fit_Score": "Yes"},
    {"Role": "Product Manager", "Standardized_Skill": "Critical Thinking", "Skill_Category": "Soft Skill", "JD_Frequency": 12, "Demand_Percentage": 24, "Demand_Level": "Low", "Use_In_Fit_Score": "Yes"},
    {"Role": "Product Manager", "Standardized_Skill": "Python", "Skill_Category": "Technical", "JD_Frequency": 10, "Demand_Percentage": 20, "Demand_Level": "Low", "Use_In_Fit_Score": "Yes"},
    {"Role": "Product Manager", "Standardized_Skill": "Excel", "Skill_Category": "Technical", "JD_Frequency": 10, "Demand_Percentage": 20, "Demand_Level": "Low", "Use_In_Fit_Score": "Yes"},
    {"Role": "Product Manager", "Standardized_Skill": "A/B Testing", "Skill_Category": "Analytical", "JD_Frequency": 9, "Demand_Percentage": 18, "Demand_Level": "Low", "Use_In_Fit_Score": "Yes"},
    {"Role": "Product Manager", "Standardized_Skill": "Collaboration", "Skill_Category": "Soft Skill", "JD_Frequency": 8, "Demand_Percentage": 16, "Demand_Level": "Low", "Use_In_Fit_Score": "Yes"},
    {"Role": "Product Manager", "Standardized_Skill": "Leadership", "Skill_Category": "Soft Skill", "JD_Frequency": 8, "Demand_Percentage": 16, "Demand_Level": "Low", "Use_In_Fit_Score": "Yes"},
    {"Role": "Product Manager", "Standardized_Skill": "Change Management", "Skill_Category": "Business", "JD_Frequency": 6, "Demand_Percentage": 12, "Demand_Level": "Low", "Use_In_Fit_Score": "Yes"},
    {"Role": "Product Manager", "Standardized_Skill": "Risk Management", "Skill_Category": "Business", "JD_Frequency": 5, "Demand_Percentage": 10, "Demand_Level": "Low", "Use_In_Fit_Score": "Yes"},
    {"Role": "Product Manager", "Standardized_Skill": "Confluence", "Skill_Category": "Tool", "JD_Frequency": 5, "Demand_Percentage": 10, "Demand_Level": "Low", "Use_In_Fit_Score": "Yes"},

    # ── Project Manager ───────────────────────────────────────────
    {"Role": "Project Manager", "Standardized_Skill": "Project Management", "Skill_Category": "Business", "JD_Frequency": 45, "Demand_Percentage": 90, "Demand_Level": "High", "Use_In_Fit_Score": "Yes"},
    {"Role": "Project Manager", "Standardized_Skill": "Agile", "Skill_Category": "Methodology", "JD_Frequency": 38, "Demand_Percentage": 76, "Demand_Level": "High", "Use_In_Fit_Score": "Yes"},
    {"Role": "Project Manager", "Standardized_Skill": "Stakeholder Management", "Skill_Category": "Business Analysis", "JD_Frequency": 35, "Demand_Percentage": 70, "Demand_Level": "High", "Use_In_Fit_Score": "Yes"},
    {"Role": "Project Manager", "Standardized_Skill": "Risk Management", "Skill_Category": "Business", "JD_Frequency": 33, "Demand_Percentage": 66, "Demand_Level": "High", "Use_In_Fit_Score": "Yes"},
    {"Role": "Project Manager", "Standardized_Skill": "Communication", "Skill_Category": "Soft Skill", "JD_Frequency": 32, "Demand_Percentage": 64, "Demand_Level": "High", "Use_In_Fit_Score": "Yes"},
    {"Role": "Project Manager", "Standardized_Skill": "Scrum", "Skill_Category": "Methodology", "JD_Frequency": 28, "Demand_Percentage": 56, "Demand_Level": "High", "Use_In_Fit_Score": "Yes"},
    {"Role": "Project Manager", "Standardized_Skill": "SDLC", "Skill_Category": "Methodology", "JD_Frequency": 25, "Demand_Percentage": 50, "Demand_Level": "Medium", "Use_In_Fit_Score": "Yes"},
    {"Role": "Project Manager", "Standardized_Skill": "Change Management", "Skill_Category": "Business", "JD_Frequency": 23, "Demand_Percentage": 46, "Demand_Level": "Medium", "Use_In_Fit_Score": "Yes"},
    {"Role": "Project Manager", "Standardized_Skill": "Jira", "Skill_Category": "Tool", "JD_Frequency": 21, "Demand_Percentage": 42, "Demand_Level": "Medium", "Use_In_Fit_Score": "Yes"},
    {"Role": "Project Manager", "Standardized_Skill": "Microsoft Project", "Skill_Category": "Tool", "JD_Frequency": 20, "Demand_Percentage": 40, "Demand_Level": "Medium", "Use_In_Fit_Score": "Yes"},
    {"Role": "Project Manager", "Standardized_Skill": "Leadership", "Skill_Category": "Soft Skill", "JD_Frequency": 18, "Demand_Percentage": 36, "Demand_Level": "Medium", "Use_In_Fit_Score": "Yes"},
    {"Role": "Project Manager", "Standardized_Skill": "Budget Management", "Skill_Category": "Business", "JD_Frequency": 16, "Demand_Percentage": 32, "Demand_Level": "Medium", "Use_In_Fit_Score": "Yes"},
    {"Role": "Project Manager", "Standardized_Skill": "Problem Solving", "Skill_Category": "Soft Skill", "JD_Frequency": 15, "Demand_Percentage": 30, "Demand_Level": "Medium", "Use_In_Fit_Score": "Yes"},
    {"Role": "Project Manager", "Standardized_Skill": "Collaboration", "Skill_Category": "Soft Skill", "JD_Frequency": 14, "Demand_Percentage": 28, "Demand_Level": "Medium", "Use_In_Fit_Score": "Yes"},
    {"Role": "Project Manager", "Standardized_Skill": "Reporting", "Skill_Category": "Analytical", "JD_Frequency": 13, "Demand_Percentage": 26, "Demand_Level": "Medium", "Use_In_Fit_Score": "Yes"},
    {"Role": "Project Manager", "Standardized_Skill": "Presentation", "Skill_Category": "Soft Skill", "JD_Frequency": 12, "Demand_Percentage": 24, "Demand_Level": "Low", "Use_In_Fit_Score": "Yes"},
    {"Role": "Project Manager", "Standardized_Skill": "Waterfall", "Skill_Category": "Methodology", "JD_Frequency": 11, "Demand_Percentage": 22, "Demand_Level": "Low", "Use_In_Fit_Score": "Yes"},
    {"Role": "Project Manager", "Standardized_Skill": "Confluence", "Skill_Category": "Tool", "JD_Frequency": 10, "Demand_Percentage": 20, "Demand_Level": "Low", "Use_In_Fit_Score": "Yes"},
    {"Role": "Project Manager", "Standardized_Skill": "Microsoft Office", "Skill_Category": "Tool", "JD_Frequency": 9, "Demand_Percentage": 18, "Demand_Level": "Low", "Use_In_Fit_Score": "Yes"},
    {"Role": "Project Manager", "Standardized_Skill": "Critical Thinking", "Skill_Category": "Soft Skill", "JD_Frequency": 8, "Demand_Percentage": 16, "Demand_Level": "Low", "Use_In_Fit_Score": "Yes"},

    # ── Operations Manager ────────────────────────────────────────
    {"Role": "Operations Manager", "Standardized_Skill": "Process Optimization", "Skill_Category": "Business Analysis", "JD_Frequency": 40, "Demand_Percentage": 80, "Demand_Level": "High", "Use_In_Fit_Score": "Yes"},
    {"Role": "Operations Manager", "Standardized_Skill": "Leadership", "Skill_Category": "Soft Skill", "JD_Frequency": 38, "Demand_Percentage": 76, "Demand_Level": "High", "Use_In_Fit_Score": "Yes"},
    {"Role": "Operations Manager", "Standardized_Skill": "Project Management", "Skill_Category": "Business", "JD_Frequency": 35, "Demand_Percentage": 70, "Demand_Level": "High", "Use_In_Fit_Score": "Yes"},
    {"Role": "Operations Manager", "Standardized_Skill": "Change Management", "Skill_Category": "Business", "JD_Frequency": 30, "Demand_Percentage": 60, "Demand_Level": "High", "Use_In_Fit_Score": "Yes"},
    {"Role": "Operations Manager", "Standardized_Skill": "Stakeholder Management", "Skill_Category": "Business", "JD_Frequency": 28, "Demand_Percentage": 56, "Demand_Level": "High", "Use_In_Fit_Score": "Yes"},
    {"Role": "Operations Manager", "Standardized_Skill": "Data Analysis", "Skill_Category": "Analytical", "JD_Frequency": 25, "Demand_Percentage": 50, "Demand_Level": "Medium", "Use_In_Fit_Score": "Yes"},
    {"Role": "Operations Manager", "Standardized_Skill": "Reporting", "Skill_Category": "Analytical", "JD_Frequency": 22, "Demand_Percentage": 44, "Demand_Level": "Medium", "Use_In_Fit_Score": "Yes"},
    {"Role": "Operations Manager", "Standardized_Skill": "Budget Management", "Skill_Category": "Business", "JD_Frequency": 20, "Demand_Percentage": 40, "Demand_Level": "Medium", "Use_In_Fit_Score": "Yes"},
    {"Role": "Operations Manager", "Standardized_Skill": "Communication", "Skill_Category": "Soft Skill", "JD_Frequency": 18, "Demand_Percentage": 36, "Demand_Level": "Medium", "Use_In_Fit_Score": "Yes"},
    {"Role": "Operations Manager", "Standardized_Skill": "Risk Management", "Skill_Category": "Business", "JD_Frequency": 16, "Demand_Percentage": 32, "Demand_Level": "Medium", "Use_In_Fit_Score": "Yes"},
    {"Role": "Operations Manager", "Standardized_Skill": "Process Mapping", "Skill_Category": "Business Analysis", "JD_Frequency": 14, "Demand_Percentage": 28, "Demand_Level": "Medium", "Use_In_Fit_Score": "Yes"},
    {"Role": "Operations Manager", "Standardized_Skill": "Excel", "Skill_Category": "Technical", "JD_Frequency": 13, "Demand_Percentage": 26, "Demand_Level": "Medium", "Use_In_Fit_Score": "Yes"},
    {"Role": "Operations Manager", "Standardized_Skill": "Collaboration", "Skill_Category": "Soft Skill", "JD_Frequency": 12, "Demand_Percentage": 24, "Demand_Level": "Low", "Use_In_Fit_Score": "Yes"},
    {"Role": "Operations Manager", "Standardized_Skill": "Problem Solving", "Skill_Category": "Soft Skill", "JD_Frequency": 11, "Demand_Percentage": 22, "Demand_Level": "Low", "Use_In_Fit_Score": "Yes"},
    {"Role": "Operations Manager", "Standardized_Skill": "SQL", "Skill_Category": "Technical", "JD_Frequency": 8, "Demand_Percentage": 16, "Demand_Level": "Low", "Use_In_Fit_Score": "Yes"},

    # ── Business Intelligence Analyst ─────────────────────────────
    {"Role": "Business Intelligence Analyst", "Standardized_Skill": "SQL", "Skill_Category": "Technical", "JD_Frequency": 44, "Demand_Percentage": 88, "Demand_Level": "High", "Use_In_Fit_Score": "Yes"},
    {"Role": "Business Intelligence Analyst", "Standardized_Skill": "Power BI", "Skill_Category": "Visualization", "JD_Frequency": 42, "Demand_Percentage": 84, "Demand_Level": "High", "Use_In_Fit_Score": "Yes"},
    {"Role": "Business Intelligence Analyst", "Standardized_Skill": "Data Analysis", "Skill_Category": "Analytical", "JD_Frequency": 40, "Demand_Percentage": 80, "Demand_Level": "High", "Use_In_Fit_Score": "Yes"},
    {"Role": "Business Intelligence Analyst", "Standardized_Skill": "Tableau", "Skill_Category": "Visualization", "JD_Frequency": 35, "Demand_Percentage": 70, "Demand_Level": "High", "Use_In_Fit_Score": "Yes"},
    {"Role": "Business Intelligence Analyst", "Standardized_Skill": "Business Intelligence", "Skill_Category": "Analytical", "JD_Frequency": 33, "Demand_Percentage": 66, "Demand_Level": "High", "Use_In_Fit_Score": "Yes"},
    {"Role": "Business Intelligence Analyst", "Standardized_Skill": "Reporting", "Skill_Category": "Analytical", "JD_Frequency": 30, "Demand_Percentage": 60, "Demand_Level": "High", "Use_In_Fit_Score": "Yes"},
    {"Role": "Business Intelligence Analyst", "Standardized_Skill": "Data Modeling", "Skill_Category": "Data Management", "JD_Frequency": 28, "Demand_Percentage": 56, "Demand_Level": "High", "Use_In_Fit_Score": "Yes"},
    {"Role": "Business Intelligence Analyst", "Standardized_Skill": "Dashboard Development", "Skill_Category": "Visualization", "JD_Frequency": 26, "Demand_Percentage": 52, "Demand_Level": "High", "Use_In_Fit_Score": "Yes"},
    {"Role": "Business Intelligence Analyst", "Standardized_Skill": "Excel", "Skill_Category": "Technical", "JD_Frequency": 24, "Demand_Percentage": 48, "Demand_Level": "Medium", "Use_In_Fit_Score": "Yes"},
    {"Role": "Business Intelligence Analyst", "Standardized_Skill": "Data Warehousing", "Skill_Category": "Data Engineering", "JD_Frequency": 20, "Demand_Percentage": 40, "Demand_Level": "Medium", "Use_In_Fit_Score": "Yes"},
    {"Role": "Business Intelligence Analyst", "Standardized_Skill": "Python", "Skill_Category": "Technical", "JD_Frequency": 18, "Demand_Percentage": 36, "Demand_Level": "Medium", "Use_In_Fit_Score": "Yes"},
    {"Role": "Business Intelligence Analyst", "Standardized_Skill": "Analytical Thinking", "Skill_Category": "Soft Skill", "JD_Frequency": 16, "Demand_Percentage": 32, "Demand_Level": "Medium", "Use_In_Fit_Score": "Yes"},
    {"Role": "Business Intelligence Analyst", "Standardized_Skill": "Communication", "Skill_Category": "Soft Skill", "JD_Frequency": 15, "Demand_Percentage": 30, "Demand_Level": "Medium", "Use_In_Fit_Score": "Yes"},
    {"Role": "Business Intelligence Analyst", "Standardized_Skill": "Database", "Skill_Category": "Technical", "JD_Frequency": 14, "Demand_Percentage": 28, "Demand_Level": "Medium", "Use_In_Fit_Score": "Yes"},
    {"Role": "Business Intelligence Analyst", "Standardized_Skill": "ETL", "Skill_Category": "Data Engineering", "JD_Frequency": 12, "Demand_Percentage": 24, "Demand_Level": "Low", "Use_In_Fit_Score": "Yes"},
    {"Role": "Business Intelligence Analyst", "Standardized_Skill": "KPI Analysis", "Skill_Category": "Business", "JD_Frequency": 10, "Demand_Percentage": 20, "Demand_Level": "Low", "Use_In_Fit_Score": "Yes"},
    {"Role": "Business Intelligence Analyst", "Standardized_Skill": "Data Quality", "Skill_Category": "Data Management", "JD_Frequency": 8, "Demand_Percentage": 16, "Demand_Level": "Low", "Use_In_Fit_Score": "Yes"},
    {"Role": "Business Intelligence Analyst", "Standardized_Skill": "Snowflake", "Skill_Category": "Tool", "JD_Frequency": 7, "Demand_Percentage": 14, "Demand_Level": "Low", "Use_In_Fit_Score": "Yes"},

    # ── Product Analyst ───────────────────────────────────────────
    {"Role": "Product Analyst", "Standardized_Skill": "Data Analysis", "Skill_Category": "Analytical", "JD_Frequency": 42, "Demand_Percentage": 84, "Demand_Level": "High", "Use_In_Fit_Score": "Yes"},
    {"Role": "Product Analyst", "Standardized_Skill": "SQL", "Skill_Category": "Technical", "JD_Frequency": 40, "Demand_Percentage": 80, "Demand_Level": "High", "Use_In_Fit_Score": "Yes"},
    {"Role": "Product Analyst", "Standardized_Skill": "A/B Testing", "Skill_Category": "Analytical", "JD_Frequency": 35, "Demand_Percentage": 70, "Demand_Level": "High", "Use_In_Fit_Score": "Yes"},
    {"Role": "Product Analyst", "Standardized_Skill": "Python", "Skill_Category": "Technical", "JD_Frequency": 30, "Demand_Percentage": 60, "Demand_Level": "High", "Use_In_Fit_Score": "Yes"},
    {"Role": "Product Analyst", "Standardized_Skill": "Analytical Thinking", "Skill_Category": "Soft Skill", "JD_Frequency": 28, "Demand_Percentage": 56, "Demand_Level": "High", "Use_In_Fit_Score": "Yes"},
    {"Role": "Product Analyst", "Standardized_Skill": "Market Research", "Skill_Category": "Business", "JD_Frequency": 25, "Demand_Percentage": 50, "Demand_Level": "Medium", "Use_In_Fit_Score": "Yes"},
    {"Role": "Product Analyst", "Standardized_Skill": "Dashboard Development", "Skill_Category": "Visualization", "JD_Frequency": 22, "Demand_Percentage": 44, "Demand_Level": "Medium", "Use_In_Fit_Score": "Yes"},
    {"Role": "Product Analyst", "Standardized_Skill": "Communication", "Skill_Category": "Soft Skill", "JD_Frequency": 20, "Demand_Percentage": 40, "Demand_Level": "Medium", "Use_In_Fit_Score": "Yes"},
    {"Role": "Product Analyst", "Standardized_Skill": "Excel", "Skill_Category": "Technical", "JD_Frequency": 18, "Demand_Percentage": 36, "Demand_Level": "Medium", "Use_In_Fit_Score": "Yes"},
    {"Role": "Product Analyst", "Standardized_Skill": "Presentation", "Skill_Category": "Soft Skill", "JD_Frequency": 15, "Demand_Percentage": 30, "Demand_Level": "Medium", "Use_In_Fit_Score": "Yes"},
    {"Role": "Product Analyst", "Standardized_Skill": "Reporting", "Skill_Category": "Analytical", "JD_Frequency": 14, "Demand_Percentage": 28, "Demand_Level": "Medium", "Use_In_Fit_Score": "Yes"},
    {"Role": "Product Analyst", "Standardized_Skill": "User Research", "Skill_Category": "Product Management", "JD_Frequency": 12, "Demand_Percentage": 24, "Demand_Level": "Low", "Use_In_Fit_Score": "Yes"},
    {"Role": "Product Analyst", "Standardized_Skill": "Power BI", "Skill_Category": "Visualization", "JD_Frequency": 10, "Demand_Percentage": 20, "Demand_Level": "Low", "Use_In_Fit_Score": "Yes"},
    {"Role": "Product Analyst", "Standardized_Skill": "Statistics", "Skill_Category": "Analytical", "JD_Frequency": 10, "Demand_Percentage": 20, "Demand_Level": "Low", "Use_In_Fit_Score": "Yes"},
    {"Role": "Product Analyst", "Standardized_Skill": "Critical Thinking", "Skill_Category": "Soft Skill", "JD_Frequency": 8, "Demand_Percentage": 16, "Demand_Level": "Low", "Use_In_Fit_Score": "Yes"},

    # ── Strategy Analyst ──────────────────────────────────────────
    {"Role": "Strategy Analyst", "Standardized_Skill": "Analytical Thinking", "Skill_Category": "Soft Skill", "JD_Frequency": 42, "Demand_Percentage": 84, "Demand_Level": "High", "Use_In_Fit_Score": "Yes"},
    {"Role": "Strategy Analyst", "Standardized_Skill": "Data Analysis", "Skill_Category": "Analytical", "JD_Frequency": 40, "Demand_Percentage": 80, "Demand_Level": "High", "Use_In_Fit_Score": "Yes"},
    {"Role": "Strategy Analyst", "Standardized_Skill": "Market Research", "Skill_Category": "Business", "JD_Frequency": 38, "Demand_Percentage": 76, "Demand_Level": "High", "Use_In_Fit_Score": "Yes"},
    {"Role": "Strategy Analyst", "Standardized_Skill": "Communication", "Skill_Category": "Soft Skill", "JD_Frequency": 35, "Demand_Percentage": 70, "Demand_Level": "High", "Use_In_Fit_Score": "Yes"},
    {"Role": "Strategy Analyst", "Standardized_Skill": "Critical Thinking", "Skill_Category": "Soft Skill", "JD_Frequency": 33, "Demand_Percentage": 66, "Demand_Level": "High", "Use_In_Fit_Score": "Yes"},
    {"Role": "Strategy Analyst", "Standardized_Skill": "Financial Analysis", "Skill_Category": "Business", "JD_Frequency": 30, "Demand_Percentage": 60, "Demand_Level": "High", "Use_In_Fit_Score": "Yes"},
    {"Role": "Strategy Analyst", "Standardized_Skill": "Problem Solving", "Skill_Category": "Soft Skill", "JD_Frequency": 28, "Demand_Percentage": 56, "Demand_Level": "High", "Use_In_Fit_Score": "Yes"},
    {"Role": "Strategy Analyst", "Standardized_Skill": "Presentation", "Skill_Category": "Soft Skill", "JD_Frequency": 25, "Demand_Percentage": 50, "Demand_Level": "Medium", "Use_In_Fit_Score": "Yes"},
    {"Role": "Strategy Analyst", "Standardized_Skill": "Excel", "Skill_Category": "Technical", "JD_Frequency": 22, "Demand_Percentage": 44, "Demand_Level": "Medium", "Use_In_Fit_Score": "Yes"},
    {"Role": "Strategy Analyst", "Standardized_Skill": "SQL", "Skill_Category": "Technical", "JD_Frequency": 18, "Demand_Percentage": 36, "Demand_Level": "Medium", "Use_In_Fit_Score": "Yes"},
    {"Role": "Strategy Analyst", "Standardized_Skill": "Stakeholder Management", "Skill_Category": "Business", "JD_Frequency": 16, "Demand_Percentage": 32, "Demand_Level": "Medium", "Use_In_Fit_Score": "Yes"},
    {"Role": "Strategy Analyst", "Standardized_Skill": "Business Intelligence", "Skill_Category": "Analytical", "JD_Frequency": 14, "Demand_Percentage": 28, "Demand_Level": "Medium", "Use_In_Fit_Score": "Yes"},
    {"Role": "Strategy Analyst", "Standardized_Skill": "Reporting", "Skill_Category": "Analytical", "JD_Frequency": 12, "Demand_Percentage": 24, "Demand_Level": "Low", "Use_In_Fit_Score": "Yes"},

    # ── Management Consultant ─────────────────────────────────────
    {"Role": "Management Consultant", "Standardized_Skill": "Problem Solving", "Skill_Category": "Soft Skill", "JD_Frequency": 44, "Demand_Percentage": 88, "Demand_Level": "High", "Use_In_Fit_Score": "Yes"},
    {"Role": "Management Consultant", "Standardized_Skill": "Communication", "Skill_Category": "Soft Skill", "JD_Frequency": 42, "Demand_Percentage": 84, "Demand_Level": "High", "Use_In_Fit_Score": "Yes"},
    {"Role": "Management Consultant", "Standardized_Skill": "Analytical Thinking", "Skill_Category": "Soft Skill", "JD_Frequency": 40, "Demand_Percentage": 80, "Demand_Level": "High", "Use_In_Fit_Score": "Yes"},
    {"Role": "Management Consultant", "Standardized_Skill": "Stakeholder Management", "Skill_Category": "Business", "JD_Frequency": 35, "Demand_Percentage": 70, "Demand_Level": "High", "Use_In_Fit_Score": "Yes"},
    {"Role": "Management Consultant", "Standardized_Skill": "Data Analysis", "Skill_Category": "Analytical", "JD_Frequency": 33, "Demand_Percentage": 66, "Demand_Level": "High", "Use_In_Fit_Score": "Yes"},
    {"Role": "Management Consultant", "Standardized_Skill": "Change Management", "Skill_Category": "Business", "JD_Frequency": 30, "Demand_Percentage": 60, "Demand_Level": "High", "Use_In_Fit_Score": "Yes"},
    {"Role": "Management Consultant", "Standardized_Skill": "Project Management", "Skill_Category": "Business", "JD_Frequency": 28, "Demand_Percentage": 56, "Demand_Level": "High", "Use_In_Fit_Score": "Yes"},
    {"Role": "Management Consultant", "Standardized_Skill": "Financial Analysis", "Skill_Category": "Business", "JD_Frequency": 25, "Demand_Percentage": 50, "Demand_Level": "Medium", "Use_In_Fit_Score": "Yes"},
    {"Role": "Management Consultant", "Standardized_Skill": "Market Research", "Skill_Category": "Business", "JD_Frequency": 22, "Demand_Percentage": 44, "Demand_Level": "Medium", "Use_In_Fit_Score": "Yes"},
    {"Role": "Management Consultant", "Standardized_Skill": "Presentation", "Skill_Category": "Soft Skill", "JD_Frequency": 20, "Demand_Percentage": 40, "Demand_Level": "Medium", "Use_In_Fit_Score": "Yes"},
    {"Role": "Management Consultant", "Standardized_Skill": "Excel", "Skill_Category": "Technical", "JD_Frequency": 18, "Demand_Percentage": 36, "Demand_Level": "Medium", "Use_In_Fit_Score": "Yes"},
    {"Role": "Management Consultant", "Standardized_Skill": "Critical Thinking", "Skill_Category": "Soft Skill", "JD_Frequency": 16, "Demand_Percentage": 32, "Demand_Level": "Medium", "Use_In_Fit_Score": "Yes"},
    {"Role": "Management Consultant", "Standardized_Skill": "Process Optimization", "Skill_Category": "Business Analysis", "JD_Frequency": 14, "Demand_Percentage": 28, "Demand_Level": "Medium", "Use_In_Fit_Score": "Yes"},
    {"Role": "Management Consultant", "Standardized_Skill": "SQL", "Skill_Category": "Technical", "JD_Frequency": 10, "Demand_Percentage": 20, "Demand_Level": "Low", "Use_In_Fit_Score": "Yes"},

    # ── Marketing Analyst ─────────────────────────────────────────
    {"Role": "Marketing Analyst", "Standardized_Skill": "Data Analysis", "Skill_Category": "Analytical", "JD_Frequency": 40, "Demand_Percentage": 80, "Demand_Level": "High", "Use_In_Fit_Score": "Yes"},
    {"Role": "Marketing Analyst", "Standardized_Skill": "Market Research", "Skill_Category": "Business", "JD_Frequency": 38, "Demand_Percentage": 76, "Demand_Level": "High", "Use_In_Fit_Score": "Yes"},
    {"Role": "Marketing Analyst", "Standardized_Skill": "SQL", "Skill_Category": "Technical", "JD_Frequency": 35, "Demand_Percentage": 70, "Demand_Level": "High", "Use_In_Fit_Score": "Yes"},
    {"Role": "Marketing Analyst", "Standardized_Skill": "Excel", "Skill_Category": "Technical", "JD_Frequency": 33, "Demand_Percentage": 66, "Demand_Level": "High", "Use_In_Fit_Score": "Yes"},
    {"Role": "Marketing Analyst", "Standardized_Skill": "Analytical Thinking", "Skill_Category": "Soft Skill", "JD_Frequency": 30, "Demand_Percentage": 60, "Demand_Level": "High", "Use_In_Fit_Score": "Yes"},
    {"Role": "Marketing Analyst", "Standardized_Skill": "Communication", "Skill_Category": "Soft Skill", "JD_Frequency": 28, "Demand_Percentage": 56, "Demand_Level": "High", "Use_In_Fit_Score": "Yes"},
    {"Role": "Marketing Analyst", "Standardized_Skill": "Reporting", "Skill_Category": "Analytical", "JD_Frequency": 25, "Demand_Percentage": 50, "Demand_Level": "Medium", "Use_In_Fit_Score": "Yes"},
    {"Role": "Marketing Analyst", "Standardized_Skill": "Dashboard Development", "Skill_Category": "Visualization", "JD_Frequency": 22, "Demand_Percentage": 44, "Demand_Level": "Medium", "Use_In_Fit_Score": "Yes"},
    {"Role": "Marketing Analyst", "Standardized_Skill": "Presentation", "Skill_Category": "Soft Skill", "JD_Frequency": 20, "Demand_Percentage": 40, "Demand_Level": "Medium", "Use_In_Fit_Score": "Yes"},
    {"Role": "Marketing Analyst", "Standardized_Skill": "A/B Testing", "Skill_Category": "Analytical", "JD_Frequency": 18, "Demand_Percentage": 36, "Demand_Level": "Medium", "Use_In_Fit_Score": "Yes"},
    {"Role": "Marketing Analyst", "Standardized_Skill": "Power BI", "Skill_Category": "Visualization", "JD_Frequency": 15, "Demand_Percentage": 30, "Demand_Level": "Medium", "Use_In_Fit_Score": "Yes"},
    {"Role": "Marketing Analyst", "Standardized_Skill": "Python", "Skill_Category": "Technical", "JD_Frequency": 14, "Demand_Percentage": 28, "Demand_Level": "Medium", "Use_In_Fit_Score": "Yes"},
    {"Role": "Marketing Analyst", "Standardized_Skill": "Collaboration", "Skill_Category": "Soft Skill", "JD_Frequency": 12, "Demand_Percentage": 24, "Demand_Level": "Low", "Use_In_Fit_Score": "Yes"},

    # ── Supply Chain Analyst ──────────────────────────────────────
    {"Role": "Supply Chain Analyst", "Standardized_Skill": "Data Analysis", "Skill_Category": "Analytical", "JD_Frequency": 40, "Demand_Percentage": 80, "Demand_Level": "High", "Use_In_Fit_Score": "Yes"},
    {"Role": "Supply Chain Analyst", "Standardized_Skill": "SQL", "Skill_Category": "Technical", "JD_Frequency": 35, "Demand_Percentage": 70, "Demand_Level": "High", "Use_In_Fit_Score": "Yes"},
    {"Role": "Supply Chain Analyst", "Standardized_Skill": "Excel", "Skill_Category": "Technical", "JD_Frequency": 33, "Demand_Percentage": 66, "Demand_Level": "High", "Use_In_Fit_Score": "Yes"},
    {"Role": "Supply Chain Analyst", "Standardized_Skill": "Reporting", "Skill_Category": "Analytical", "JD_Frequency": 30, "Demand_Percentage": 60, "Demand_Level": "High", "Use_In_Fit_Score": "Yes"},
    {"Role": "Supply Chain Analyst", "Standardized_Skill": "Process Optimization", "Skill_Category": "Business Analysis", "JD_Frequency": 28, "Demand_Percentage": 56, "Demand_Level": "High", "Use_In_Fit_Score": "Yes"},
    {"Role": "Supply Chain Analyst", "Standardized_Skill": "SAP", "Skill_Category": "Tool", "JD_Frequency": 25, "Demand_Percentage": 50, "Demand_Level": "Medium", "Use_In_Fit_Score": "Yes"},
    {"Role": "Supply Chain Analyst", "Standardized_Skill": "Forecasting", "Skill_Category": "Analytical", "JD_Frequency": 22, "Demand_Percentage": 44, "Demand_Level": "Medium", "Use_In_Fit_Score": "Yes"},
    {"Role": "Supply Chain Analyst", "Standardized_Skill": "Analytical Thinking", "Skill_Category": "Soft Skill", "JD_Frequency": 20, "Demand_Percentage": 40, "Demand_Level": "Medium", "Use_In_Fit_Score": "Yes"},
    {"Role": "Supply Chain Analyst", "Standardized_Skill": "Communication", "Skill_Category": "Soft Skill", "JD_Frequency": 18, "Demand_Percentage": 36, "Demand_Level": "Medium", "Use_In_Fit_Score": "Yes"},
    {"Role": "Supply Chain Analyst", "Standardized_Skill": "Risk Management", "Skill_Category": "Business", "JD_Frequency": 15, "Demand_Percentage": 30, "Demand_Level": "Medium", "Use_In_Fit_Score": "Yes"},
    {"Role": "Supply Chain Analyst", "Standardized_Skill": "ERP", "Skill_Category": "Tool", "JD_Frequency": 14, "Demand_Percentage": 28, "Demand_Level": "Medium", "Use_In_Fit_Score": "Yes"},
    {"Role": "Supply Chain Analyst", "Standardized_Skill": "Problem Solving", "Skill_Category": "Soft Skill", "JD_Frequency": 12, "Demand_Percentage": 24, "Demand_Level": "Low", "Use_In_Fit_Score": "Yes"},
    {"Role": "Supply Chain Analyst", "Standardized_Skill": "Python", "Skill_Category": "Technical", "JD_Frequency": 10, "Demand_Percentage": 20, "Demand_Level": "Low", "Use_In_Fit_Score": "Yes"},
    {"Role": "Supply Chain Analyst", "Standardized_Skill": "Power BI", "Skill_Category": "Visualization", "JD_Frequency": 9, "Demand_Percentage": 18, "Demand_Level": "Low", "Use_In_Fit_Score": "Yes"},

    # ── Process Manager ───────────────────────────────────────────
    {"Role": "Process Manager", "Standardized_Skill": "Process Optimization", "Skill_Category": "Business Analysis", "JD_Frequency": 44, "Demand_Percentage": 88, "Demand_Level": "High", "Use_In_Fit_Score": "Yes"},
    {"Role": "Process Manager", "Standardized_Skill": "Process Mapping", "Skill_Category": "Business Analysis", "JD_Frequency": 40, "Demand_Percentage": 80, "Demand_Level": "High", "Use_In_Fit_Score": "Yes"},
    {"Role": "Process Manager", "Standardized_Skill": "Change Management", "Skill_Category": "Business", "JD_Frequency": 35, "Demand_Percentage": 70, "Demand_Level": "High", "Use_In_Fit_Score": "Yes"},
    {"Role": "Process Manager", "Standardized_Skill": "Leadership", "Skill_Category": "Soft Skill", "JD_Frequency": 32, "Demand_Percentage": 64, "Demand_Level": "High", "Use_In_Fit_Score": "Yes"},
    {"Role": "Process Manager", "Standardized_Skill": "Data Analysis", "Skill_Category": "Analytical", "JD_Frequency": 28, "Demand_Percentage": 56, "Demand_Level": "High", "Use_In_Fit_Score": "Yes"},
    {"Role": "Process Manager", "Standardized_Skill": "Communication", "Skill_Category": "Soft Skill", "JD_Frequency": 26, "Demand_Percentage": 52, "Demand_Level": "High", "Use_In_Fit_Score": "Yes"},
    {"Role": "Process Manager", "Standardized_Skill": "Reporting", "Skill_Category": "Analytical", "JD_Frequency": 22, "Demand_Percentage": 44, "Demand_Level": "Medium", "Use_In_Fit_Score": "Yes"},
    {"Role": "Process Manager", "Standardized_Skill": "Collaboration", "Skill_Category": "Soft Skill", "JD_Frequency": 20, "Demand_Percentage": 40, "Demand_Level": "Medium", "Use_In_Fit_Score": "Yes"},
    {"Role": "Process Manager", "Standardized_Skill": "Risk Management", "Skill_Category": "Business", "JD_Frequency": 18, "Demand_Percentage": 36, "Demand_Level": "Medium", "Use_In_Fit_Score": "Yes"},
    {"Role": "Process Manager", "Standardized_Skill": "Excel", "Skill_Category": "Technical", "JD_Frequency": 16, "Demand_Percentage": 32, "Demand_Level": "Medium", "Use_In_Fit_Score": "Yes"},
    {"Role": "Process Manager", "Standardized_Skill": "Problem Solving", "Skill_Category": "Soft Skill", "JD_Frequency": 14, "Demand_Percentage": 28, "Demand_Level": "Medium", "Use_In_Fit_Score": "Yes"},
    {"Role": "Process Manager", "Standardized_Skill": "Project Management", "Skill_Category": "Business", "JD_Frequency": 12, "Demand_Percentage": 24, "Demand_Level": "Low", "Use_In_Fit_Score": "Yes"},
]


def get_extended_roles_df() -> "pd.DataFrame":
    """Return extended roles data as a DataFrame."""
    import pandas as pd
    return pd.DataFrame(EXTENDED_ROLES_DATA)


SUPPORTED_ROLES = [
    "Business Analyst",
    "Data Analyst",
    "Product Manager",
    "Project Manager",
    "Process Manager",
    "Operations Manager",
    "Business Intelligence Analyst",
    "Product Analyst",
    "Strategy Analyst",
    "Management Consultant",
    "Supply Chain Analyst",
    "Marketing Analyst",
]

# Role-specific emphasis keys for resume optimization
ROLE_EMPHASIS = {
    "Business Analyst": {
        "key_skills": ["Requirements Gathering", "Process Mapping", "SQL", "Stakeholder Management", "SDLC", "Agile"],
        "action_verbs": ["analyzed", "documented", "gathered", "mapped", "facilitated", "elicited", "translated"],
        "section_order": ["summary", "experience", "skills", "education", "projects", "certifications"],
    },
    "Data Analyst": {
        "key_skills": ["SQL", "Python", "Power BI", "Tableau", "Statistics", "Data Visualization", "Excel"],
        "action_verbs": ["analyzed", "visualized", "queried", "automated", "built", "identified", "reported"],
        "section_order": ["summary", "skills", "experience", "projects", "education", "certifications"],
    },
    "Product Manager": {
        "key_skills": ["Product Roadmap", "Agile", "User Research", "Stakeholder Management", "Data Analysis", "Jira"],
        "action_verbs": ["launched", "prioritized", "defined", "drove", "collaborated", "identified", "shipped"],
        "section_order": ["summary", "experience", "projects", "skills", "education", "certifications"],
    },
    "Project Manager": {
        "key_skills": ["Project Management", "Agile", "Stakeholder Management", "Risk Management", "Jira", "Scrum"],
        "action_verbs": ["managed", "delivered", "coordinated", "led", "planned", "monitored", "executed"],
        "section_order": ["summary", "experience", "skills", "education", "certifications", "projects"],
    },
    "Business Intelligence Analyst": {
        "key_skills": ["SQL", "Power BI", "Tableau", "Data Modeling", "Dashboard Development", "ETL"],
        "action_verbs": ["developed", "built", "designed", "automated", "queried", "visualized", "optimized"],
        "section_order": ["summary", "skills", "experience", "projects", "education", "certifications"],
    },
    "Marketing Analyst": {
        "key_skills": ["Market Research", "Data Analysis", "SQL", "A/B Testing", "Excel", "Power BI"],
        "action_verbs": ["analyzed", "optimized", "tracked", "reported", "identified", "measured", "improved"],
        "section_order": ["summary", "experience", "skills", "projects", "education", "certifications"],
    },
}

# Default for roles not specifically listed
DEFAULT_EMPHASIS = {
    "key_skills": [],
    "action_verbs": ["managed", "analyzed", "developed", "coordinated", "implemented", "improved"],
    "section_order": ["summary", "experience", "skills", "education", "projects", "certifications"],
}
