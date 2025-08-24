import streamlit as st
import pandas as pd
import plotly.express as px
from utils import db_functions

def show_dashboard_page():
    """
    Displays the main dashboard with metrics and visualizations of the collected data.
    """
    st.title("📊 Research Dashboard")

    # Fetch all data and convert to a Pandas DataFrame
    df = db_functions.get_all_responses_with_details()

    if df.empty:
        st.info("No responses have been collected yet. The dashboard will populate as data comes in.")
        return

    st.markdown("---")

    # --- Display Key Metrics ---
    st.header("Overall Metrics")
    col1, col2, col3 = st.columns(3)
    
    total_responses = df['response_id'].nunique()
    total_users = df['respondent_email'].nunique()
    total_questionnaires = df['questionnaire_title'].nunique()

    col1.metric("Total Responses", total_responses)
    col2.metric("Unique Respondents", total_users)
    col3.metric("Questionnaires", total_questionnaires)

    st.markdown("---")
    st.header("Response Analysis")

    # --- Visualization 1: Responses Over Time ---
    st.subheader("Responses Over Time")
    df['date'] = pd.to_datetime(df['submitted_at']).dt.date
    responses_per_day = df.groupby('date')['response_id'].nunique().reset_index()
    responses_per_day.rename(columns={'response_id': 'count'}, inplace=True)
    
    fig_line = px.line(responses_per_day, x='date', y='count', title="Daily Response Volume", markers=True)
    fig_line.update_layout(xaxis_title="Date", yaxis_title="Number of Responses")
    st.plotly_chart(fig_line, use_container_width=True)

    # --- Visualization 2: Responses per Questionnaire ---
    st.subheader("Responses per Questionnaire")
    responses_per_q = df.groupby('questionnaire_title')['response_id'].nunique().reset_index()
    responses_per_q.rename(columns={'response_id': 'count'}, inplace=True)

    fig_bar = px.bar(responses_per_q, x='questionnaire_title', y='count', title="Total Responses for Each Questionnaire")
    fig_bar.update_layout(xaxis_title="Questionnaire", yaxis_title="Number of Responses")
    st.plotly_chart(fig_bar, use_container_width=True)

    st.markdown("---")
    
    # --- Detailed Answer Analysis ---
    st.header("Detailed Answer Breakdown")
    
    # Allow user to select a questionnaire to analyze
    selected_q_title = st.selectbox("Select a questionnaire to see detailed answers:", df['questionnaire_title'].unique())
    
    if selected_q_title:
        q_df = df[df['questionnaire_title'] == selected_q_title]
        
        # Allow user to select a question from that questionnaire
        selected_question = st.selectbox("Select a question:", q_df['question_text'].unique())
        
        if selected_question:
            ans_df = q_df[q_df['question_text'] == selected_question]
            answer_counts = ans_df['answer_text'].value_counts().reset_index()
            answer_counts.columns = ['answer', 'count']
            
            fig_pie = px.pie(answer_counts, names='answer', values='count', title=f"Distribution of Answers for: '{selected_question}'")
            st.plotly_chart(fig_pie, use_container_width=True)

    # --- Raw Data View ---
    st.markdown("---")
    with st.expander("View Raw Data Table"):
        st.dataframe(df)
