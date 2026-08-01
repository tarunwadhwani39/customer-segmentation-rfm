import streamlit as st
import pandas as pd
import plotly.express as px
import google.generativeai as genai
import os
import json
from dotenv import load_dotenv

# ============================================================
# PAGE CONFIG
# ============================================================
st.set_page_config(page_title="Customer Segmentation Dashboard", layout="wide", page_icon="🎯")

# ============================================================
# AI SETUP
# ============================================================
load_dotenv()

AI_AVAILABLE = True
try:
    genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
    model = genai.GenerativeModel('gemini-flash-latest')
except Exception:
    AI_AVAILABLE = False

def safe_ai_call(prompt):
    """Wraps AI calls so the app never crashes if the API key is missing or the call fails."""
    if not AI_AVAILABLE:
        return "⚠️ AI assistant is currently unavailable — API key not configured."
    try:
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        return f"⚠️ AI assistant couldn't process this request right now. ({str(e)[:120]})"

# ============================================================
# LOAD DATA (cached so it doesn't reload on every interaction)
# ============================================================
@st.cache_data
def load_data():
    df = pd.read_csv('customer_segments_full.csv')
    cluster_labels = {
        0: "Regular/Core Customers",
        1: "Lost/Inactive Customers",
        2: "High-Value Loyal Customers",
        3: "VIP/Champions"
    }
    df['Segment'] = df['Cluster'].map(cluster_labels)
    return df, cluster_labels

@st.cache_data
def compute_summaries(df):
    segment_counts = df['Segment'].value_counts().reset_index()
    segment_counts.columns = ['Segment', 'count']

    segment_avg_monetary = df.groupby('Segment')['Monetary'].mean().sort_values(ascending=False).reset_index()

    segment_summary = df.groupby('Segment').agg({
        'Recency': 'mean',
        'Frequency': 'mean',
        'Monetary': 'mean',
        'Customer ID': 'count'
    }).rename(columns={'Customer ID': 'Customer Count'}).round(2)

    return segment_counts, segment_avg_monetary, segment_summary

@st.cache_data
def load_saved_strategies():
    try:
        with open('marketing_strategies.json', 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        return None

@st.cache_data
def generate_executive_summary(_summary_text):
    prompt = f"""
    You are a data analyst. Here is a customer segmentation summary table:

    {_summary_text}

    Write a concise, 3-4 sentence executive summary of the key business insight from this data,
    written for a non-technical business stakeholder. Highlight the most important opportunity or risk.
    """
    return safe_ai_call(prompt)

rfm_data, cluster_labels = load_data()
segment_counts, segment_avg_monetary, segment_summary = compute_summaries(rfm_data)
saved_strategies = load_saved_strategies()

COLOR_MAP = px.colors.qualitative.Set2

# ============================================================
# HEADER
# ============================================================
st.title("🎯 Customer Segmentation & RFM Analysis")
st.markdown("### AI-Powered Customer Insights Dashboard")

with st.expander("ℹ️ How this analysis works"):
    st.write("""
    This dashboard uses **RFM analysis** (Recency, Frequency, Monetary) to measure customer behavior,
    followed by **K-Means clustering** to group similar customers into segments.
    An **AI assistant** (Google Gemini) is grounded in this real data to answer natural language questions —
    it won't fabricate numbers it can't actually calculate from the dataset.
    """)

# Executive summary (auto-generated once, then cached)
with st.spinner("Generating executive summary..."):
    exec_summary = generate_executive_summary(segment_summary.to_string())
exec_summary_clean = exec_summary.replace("Executive Summary:", "").strip()
st.info(f"**📌 Executive Summary:** {exec_summary_clean}")

st.markdown("---")

# ============================================================
# SIDEBAR
# ============================================================
with st.sidebar:
    st.header("📁 About This Project")
    st.write(
        "This dashboard segments customers using RFM analysis and K-Means clustering, "
        "with an AI assistant for natural language insights."
    )
    st.metric("Dataset Size", f"{len(rfm_data):,} customers")
    st.markdown("---")
    st.markdown("**Segments:**")
    for label in cluster_labels.values():
        st.markdown(f"- {label}")
    st.markdown("---")
    st.caption("Built with Python, scikit-learn, Streamlit & Gemini API")

# ============================================================
# TOP-LEVEL KPI CARDS
# ============================================================
col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric("Total Customers", f"{len(rfm_data):,}")
with col2:
    st.metric("VIP Customers", len(rfm_data[rfm_data['Cluster'] == 3]))
with col3:
    st.metric("At-Risk Customers", len(rfm_data[rfm_data['Cluster'] == 1]))
with col4:
    st.metric("Avg Order Value", f"₹{rfm_data['Monetary'].mean():,.0f}")

st.markdown("---")

# ============================================================
# TABS
# ============================================================
tab1, tab2, tab3, tab4, tab5 = st.tabs(
    ["📊 Overview", "🔍 Customer Lookup", "🤖 AI Assistant", "🎯 Segment Strategies", "📥 Downloads"]
)

# ------------------------------------------------------------
# TAB 1: OVERVIEW
# ------------------------------------------------------------
with tab1:
    st.subheader("📊 Segment Overview")

    segment_filter = st.selectbox(
        "Filter by segment (optional):",
        ["All Segments"] + list(cluster_labels.values())
    )

    if segment_filter != "All Segments":
        filtered_data = rfm_data[rfm_data['Segment'] == segment_filter]
    else:
        filtered_data = rfm_data

    chart_col1, chart_col2 = st.columns(2)

    with chart_col1:
        fig1 = px.bar(
            segment_counts,
            x='Segment', y='count',
            color='Segment',
            title='Customers per Segment',
            color_discrete_sequence=COLOR_MAP
        )
        st.plotly_chart(fig1, use_container_width=True)

    with chart_col2:
        fig2 = px.bar(
            segment_avg_monetary,
            x='Segment', y='Monetary',
            color='Segment',
            title='Average Monetary Value per Segment',
            color_discrete_sequence=COLOR_MAP
        )
        st.plotly_chart(fig2, use_container_width=True)

    st.markdown(f"**Recency vs Monetary — {segment_filter}** (bubble size = Frequency)")
    fig3 = px.scatter(
        filtered_data, x='Recency', y='Monetary',
        color='Segment', size='Frequency',
        hover_data=['Customer ID'],
        color_discrete_sequence=COLOR_MAP
    )
    st.plotly_chart(fig3, use_container_width=True)

    st.subheader("📋 Segment Profiles")
    st.dataframe(segment_summary, use_container_width=True)

    if segment_filter != "All Segments":
        st.markdown(f"**Showing {len(filtered_data):,} customers in '{segment_filter}'**")
        st.dataframe(filtered_data, use_container_width=True)

# ------------------------------------------------------------
# TAB 2: CUSTOMER LOOKUP
# ------------------------------------------------------------
with tab2:
    st.subheader("🔍 Customer Lookup")
    st.markdown("Enter a Customer ID to see which segment they belong to.")

    customer_id_input = st.text_input("Customer ID:")

    if customer_id_input:
        try:
            customer_row = rfm_data[rfm_data['Customer ID'] == float(customer_id_input)]
            if not customer_row.empty:
                st.success(f"Segment: {customer_row['Segment'].values[0]}")
                st.dataframe(customer_row, use_container_width=True)
            else:
                st.warning("Customer ID not found.")
        except ValueError:
            st.error("Please enter a valid numeric Customer ID.")

# ------------------------------------------------------------
# TAB 3: AI ASSISTANT
# ------------------------------------------------------------
with tab3:
    st.subheader("🤖 Ask the AI Data Assistant")
    st.markdown(
        "Ask anything about the customer segments — e.g., "
        "*'Which segment should I prioritize?'* or *'What's the risk in Cluster 1?'*"
    )

    st.markdown("**Try a sample question:**")
    sample_questions = [
        "Which segment should I prioritize with a limited budget?",
        "What percentage of customers are VIPs?",
        "What's the biggest risk in my customer base right now?"
    ]
    chip_cols = st.columns(len(sample_questions))
    clicked_question = None
    for i, q in enumerate(sample_questions):
        with chip_cols[i]:
            if st.button(q, key=f"chip_{i}"):
                clicked_question = q

    def ask_ai_assistant(user_question):
        context = segment_summary.to_string()
        prompt = f"""
        You are a data analyst assistant for a customer segmentation project.
        Here is the customer segment data you have access to:

        {context}

        Answer the following question based on this data. If the question can't be
        answered from this data, say so honestly rather than making things up.

        Question: {user_question}
        """
        return safe_ai_call(prompt)

    if "messages" not in st.session_state:
        st.session_state.messages = []

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    user_input = st.chat_input("Ask a question about your customer segments...")
    final_input = clicked_question or user_input

    if final_input:
        st.session_state.messages.append({"role": "user", "content": final_input})
        with st.chat_message("user"):
            st.markdown(final_input)

        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                response = ask_ai_assistant(final_input)
                st.markdown(response)
        st.session_state.messages.append({"role": "assistant", "content": response})

# ------------------------------------------------------------
# TAB 4: SEGMENT STRATEGIES (pre-generated, cached)
# ------------------------------------------------------------
with tab4:
    st.subheader("🎯 AI-Generated Marketing Strategies per Segment")
    st.markdown("Pre-generated strategic recommendations for each customer segment.")

    if saved_strategies:
        for segment_name, strategy_text in saved_strategies.items():
            with st.expander(f"📌 {segment_name}"):
                st.write(strategy_text)
    else:
        st.warning(
            "No saved strategies found. Run the strategy-generation step in your notebook "
            "and export it to 'marketing_strategies.json' in this project folder."
        )
        if st.button("Generate strategies now instead"):
            for cluster_num, profile in segment_summary.reset_index().iterrows():
                prompt = f"""
                You are a marketing strategist. Segment: {profile['Segment']}
                Average Recency: {profile['Recency']} days
                Average Frequency: {profile['Frequency']} orders
                Average Monetary Value: ₹{profile['Monetary']}
                Number of customers: {profile['Customer Count']}

                Suggest a specific, actionable marketing strategy for this segment in 3-4 sentences.
                """
                with st.expander(f"📌 {profile['Segment']}"):
                    with st.spinner("Generating..."):
                        st.write(safe_ai_call(prompt))

# ------------------------------------------------------------
# TAB 5: DOWNLOADS
# ------------------------------------------------------------
with tab5:
    st.subheader("📥 Download Segment Lists")
    st.markdown("Export ready-to-use customer lists for marketing outreach.")

    st.download_button(
        "⬇️ Download VIP Customer List",
        rfm_data[rfm_data['Cluster'] == 3].to_csv(index=False),
        "vip_customers.csv"
    )
    st.download_button(
        "⬇️ Download At-Risk / Lost Customer List",
        rfm_data[rfm_data['Cluster'] == 1].to_csv(index=False),
        "lost_customers.csv"
    )
    st.download_button(
        "⬇️ Download Full Segmented Dataset",
        rfm_data.to_csv(index=False),
        "customer_segments_full.csv"
    )

    if saved_strategies:
        st.download_button(
            "⬇️ Download Marketing Strategies (JSON)",
            json.dumps(saved_strategies, indent=4),
            "marketing_strategies.json"
        )

# ============================================================
# FOOTER
# ============================================================
st.markdown("---")
st.markdown(
    """
    <div style='text-align: center; color: gray; padding: 10px;'>
        Built by <b>Tarun Wadhwani</b> &nbsp;|&nbsp;
        <a href='https://www.linkedin.com/in/tarunwadhwani56' target='_blank'>LinkedIn</a>
    </div>
    """,
    unsafe_allow_html=True
)