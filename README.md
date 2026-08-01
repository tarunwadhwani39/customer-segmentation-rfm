# Customer Segmentation & RFM Analysis — AI-Powered Dashboard

🔗 **Live App:** [Add your Streamlit app URL here — e.g., https://your-app-name.streamlit.app]
📂 **GitHub Repo:** https://github.com/tarunwadhwani39/customer-segmentation-rfm

---

## Overview
An end-to-end customer segmentation system that identifies distinct customer groups — VIPs, high-value loyal customers, regular/core customers, and at-risk/lost customers — using RFM analysis (Recency, Frequency, Monetary) and K-Means clustering, applied to a real-world e-commerce transaction dataset of over 1 million records. The project includes an interactive Streamlit web application with live data visualizations, a customer lookup tool, and an AI assistant (Google Gemini) that answers natural language questions grounded in the actual segmentation data.

## Problem Statement
Not all customers are equally valuable, and treating them identically wastes marketing budget and misses retention opportunities. This project answers: **which customers matter most, which are at risk of leaving, and what should be done about each group?**

## Dataset
- **Source:** Online Retail II (UCI/Kaggle) — UK-based online retailer transactions, 2009-2011
- **Raw size:** ~1.07 million transaction rows
- **After cleaning:** ~793,000 valid transactions across 5,860 unique customers (removed missing customer IDs, cancelled orders, and invalid quantities/prices)

## Tech Stack
- **Python (pandas)** — data cleaning and RFM calculation
- **scikit-learn** — K-Means clustering, feature scaling
- **Google Gemini API** — natural language AI assistant, grounded in real segment data
- **Streamlit + Plotly** — interactive web dashboard with live charts
- **Power BI** *(optional companion visualization, if built)*

## Methodology

### 1. Data Cleaning
Removed transactions with missing Customer IDs (~22% of raw data), cancelled orders, and invalid quantity/price values — a realistic cleaning process reflecting genuine data quality issues, unlike a pre-cleaned academic dataset.

### 2. RFM Calculation
For each customer, calculated:
- **Recency** — days since their last purchase
- **Frequency** — number of distinct orders placed
- **Monetary** — total amount spent

### 3. Feature Scaling & Clustering
Standardized RFM values using `StandardScaler` (to prevent Monetary's larger numeric scale from dominating distance calculations), then applied K-Means clustering. Used the elbow method to determine the optimal number of clusters (k=4).

### 4. Segment Profiles

| Segment | Recency (days) | Frequency (orders) | Monetary (₹) | Customer Count |
|---|---|---|---|---|
| VIP/Champions | 6.75 | 209.25 | 4,29,456.91 | 4 |
| High-Value Loyal Customers | 26.82 | 105.62 | 79,311.73 | 34 |
| Regular/Core Customers | 67.80 | 7.23 | 2,980.59 | 3,824 |
| Lost/Inactive Customers | 459.24 | 2.20 | 757.12 | 1,998 |

### 5. AI Marketing Assistant
Built a natural-language assistant using the Gemini API, grounded in the actual segment data (not a fixed set of canned responses). The assistant:
- Generates specific, actionable marketing strategies per segment
- Answers open-ended questions (budget prioritization, segment comparisons, risk analysis)
- Explicitly declines to fabricate answers when data doesn't support a claim (e.g., true Customer Lifetime Value isn't calculable from this dataset alone, and the assistant says so rather than inventing a number)

### 6. Interactive Dashboard (Streamlit)
- KPI cards (total customers, VIP count, at-risk count, average order value)
- Auto-generated executive summary on load
- Interactive Plotly visualizations, including a Recency-vs-Monetary bubble chart (bubble size = Frequency)
- Customer lookup tool (search by Customer ID)
- Live AI chat assistant with sample question shortcuts
- Pre-generated segment strategy library
- Downloadable customer lists (VIP, at-risk, full dataset)

## Key Business Insights
- **A tiny segment of just 4 customers (0.07% of the base) generates over ₹4.2 lakh each in total spend** — disproportionate value concentrated in an extremely small group.
- **Nearly 2,000 customers (34% of the base) haven't purchased in over a year on average** — a substantial win-back opportunity.
- **The 3,824-strong Regular/Core segment represents the largest total revenue pool** (~₹1.14 crore collectively) — the best target for scalable growth campaigns, since reaching this group is more cost-effective per customer than deep personalization for a handful of VIPs.

## What This Project Demonstrates
- Real-world data cleaning on a large, messy dataset (not a pre-cleaned academic one)
- Unsupervised machine learning (K-Means clustering) and the reasoning behind feature scaling and cluster count selection
- Practical AI integration — using an LLM as a grounded reasoning tool over real data, with explicit safeguards against hallucination
- Full-stack data product development — from raw data to a deployed, interactive, AI-powered web application
- End-to-end deployment (GitHub + Streamlit Community Cloud), including secure secrets management

## Future Improvements
- Incorporate true Customer Lifetime Value modeling (requires churn/retention rate and margin data)
- A/B test AI-generated marketing strategies against control groups to measure real impact
- Add cohort analysis to track how customers move between segments over time
- Extend the AI assistant to draft ready-to-send marketing copy per segment, not just strategy descriptions

## How to Run Locally
```bash
git clone https://github.com/tarunwadhwani39/customer-segmentation-rfm.git
cd customer-segmentation-rfm
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```
Create a `.env` file with:
```
GEMINI_API_KEY=your-key-here
```
Then run:
```bash
streamlit run app.py
```