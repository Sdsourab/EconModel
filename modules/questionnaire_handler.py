import streamlit as st
import json
from utils import db_functions
from modules import data_export

# --- Part 1: For Researchers/Admins to Create Questionnaires ---
def show_create_questionnaire_page():
    """
    Displays the interface for creating a new questionnaire with various question types.
    """
    st.header("Create New Questionnaire")

    with st.form("new_questionnaire_form"):
        questionnaire_title = st.text_input("Questionnaire Title")
        questionnaire_description = st.text_area("Questionnaire Description")

        # Initialize a list in session state to hold questions dynamically
        if 'questions' not in st.session_state:
            st.session_state.questions = []

        st.subheader("Add Questions")

        # Display questions added so far
        for i, q in enumerate(st.session_state.questions):
            st.markdown(f"**Q{i+1}:** {q['text']} `({q['type']})`")

        # Inputs for a new question
        with st.expander("Add a New Question", expanded=True):
            question_text = st.text_input("Question Text", key="q_text")
            question_type = st.selectbox(
                "Question Type",
                ["Multiple Choice", "Likert Scale", "Open-ended Text", "Numerical Input", "Rank Order"],
                key="q_type"
            )
            
            options_text = ""
            if question_type in ["Multiple Choice", "Likert Scale", "Rank Order"]:
                options_text = st.text_area(
                    "Options (one per line)",
                    help="Enter each choice on a new line.",
                    key="q_options"
                )

            if st.form_submit_button("Add Question to List"):
                if question_text:
                    new_question = {
                        "text": question_text,
                        "type": question_type,
                        "options": [opt.strip() for opt in options_text.split('\n') if opt.strip()]
                    }
                    st.session_state.questions.append(new_question)
                    st.success(f"Added '{question_text}' to the questionnaire.")
                else:
                    st.warning("Question text cannot be empty.")
        
        st.markdown("---")
        submitted = st.form_submit_button("Save Full Questionnaire")
        if submitted:
            if not questionnaire_title or not st.session_state.questions:
                st.error("A title and at least one question are required to save.")
            else:
                user_id = st.session_state['user_id']
                success = db_functions.save_questionnaire(
                    questionnaire_title,
                    questionnaire_description,
                    user_id,
                    st.session_state.questions
                )
                if success:
                    st.success("Questionnaire saved successfully!")
                    # Clear the list after saving
                    st.session_state.questions = []
                    st.rerun()
                else:
                    st.error("Failed to save the questionnaire.")


# --- Part 2: For Respondents to Take Questionnaires ---
def show_take_questionnaire_page():
    """
    Displays the interface for users to select and complete a questionnaire.
    """
    st.header("Take a Questionnaire")
    
    all_questionnaires = db_functions.get_all_questionnaires()
    
    if not all_questionnaires:
        st.info("There are no questionnaires available at the moment.")
        return

    # Create a list of titles for the selectbox
    questionnaire_titles = [q['title'] for q in all_questionnaires]
    selected_title = st.selectbox("Choose a questionnaire to begin:", questionnaire_titles)

    if selected_title:
        # Find the corresponding ID
        selected_id = next((q['id'] for q in all_questionnaires if q['title'] == selected_title), None)
        
        if selected_id:
            details, questions = db_functions.get_questionnaire_details(selected_id)
            
            st.subheader(details['title'])
            st.markdown(details['description'])
            st.markdown("---")

            with st.form(f"questionnaire_form_{selected_id}"):
                answers_dict = {}
                for question in questions:
                    st.markdown(f"**{question['question_text']}**")
                    q_id = question['id']
                    q_type = question['question_type']
                    options = json.loads(question['options_json'])

                    if q_type == "Multiple Choice":
                        answers_dict[q_id] = st.radio("", options, key=f"q_{q_id}")
                    elif q_type == "Likert Scale":
                        answers_dict[q_id] = st.radio("", options, key=f"q_{q_id}", horizontal=True)
                    elif q_type == "Open-ended Text":
                        answers_dict[q_id] = st.text_area("Your answer:", key=f"q_{q_id}")
                    elif q_type == "Numerical Input":
                        answers_dict[q_id] = st.number_input("Enter a number:", key=f"q_{q_id}")
                    elif q_type == "Rank Order":
                        # For rank order, we can use a multiselect
                        st.write("Select in your preferred order:")
                        ranked_options = st.multiselect("", options, key=f"q_{q_id}")
                        answers_dict[q_id] = ", ".join(ranked_options) # Store as a comma-separated string
                
                submit_button = st.form_submit_button("Submit Response")
                if submit_button:
                    user_id = st.session_state['user_id']
                    response_id = db_functions.save_response(selected_id, user_id, answers_dict)
                    
                    if response_id:
                        st.success("Thank you! Your response has been recorded.")
                        # Trigger the individual Excel export
                        try:
                            data_export.export_single_response_to_excel(response_id)
                            st.info("An Excel file of your response has been generated for our records.")
                        except Exception as e:
                            st.warning(f"Could not generate individual Excel file. Error: {e}")
                    else:
                        st.error("There was an issue saving your response. Please try again.")
