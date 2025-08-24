import sqlite3
import json
import pandas as pd
from datetime import datetime

# --- Database Connection and Setup ---

def setup_database():
    """
    Connects to the SQLite database and creates all necessary tables if they don't exist.
    This function is the single point of entry for database schema creation.
    """
    conn = sqlite3.connect('data/questionnaire.db')
    cursor = conn.cursor()
    
    # Create users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Create questionnaires table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS questionnaires (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            created_by_id INTEGER,
            FOREIGN KEY (created_by_id) REFERENCES users(id)
        )
    ''')
    
    # Create questions table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS questions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            questionnaire_id INTEGER,
            question_text TEXT NOT NULL,
            question_type TEXT NOT NULL,
            options_json TEXT,
            FOREIGN KEY (questionnaire_id) REFERENCES questionnaires(id)
        )
    ''')
    
    # Create responses table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS responses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            questionnaire_id INTEGER,
            user_id INTEGER,
            submitted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (questionnaire_id) REFERENCES questionnaires(id),
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    ''')
    
    # Create answers table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS answers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            response_id INTEGER,
            question_id INTEGER,
            answer_text TEXT NOT NULL,
            FOREIGN KEY (response_id) REFERENCES responses(id),
            FOREIGN KEY (question_id) REFERENCES questions(id)
        )
    ''')
    
    conn.commit()
    conn.close()

# --- User Functions ---

def add_user(name, email):
    """Adds a new user to the database."""
    try:
        conn = sqlite3.connect('data/questionnaire.db')
        cursor = conn.cursor()
        cursor.execute("INSERT INTO users (name, email) VALUES (?, ?)", (name, email))
        conn.commit()
        conn.close()
        return True
    except sqlite3.IntegrityError: # This error occurs if the email is not unique
        return False
    except Exception as e:
        print(f"Database error: {e}")
        return False

def check_user_credentials(email):
    """Retrieves user data based on email for login validation."""
    conn = sqlite3.connect('data/questionnaire.db')
    conn.row_factory = sqlite3.Row # Allows accessing columns by name
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE email = ?", (email,))
    user_data = cursor.fetchone()
    conn.close()
    return user_data

def get_user_by_id(user_id):
    """Retrieves a user's data by their ID."""
    conn = sqlite3.connect('data/questionnaire.db')
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
    user_data = cursor.fetchone()
    conn.close()
    return user_data

# --- Questionnaire & Question Functions ---

def save_questionnaire(title, description, created_by_id, questions_list):
    """Saves a new questionnaire and its associated questions to the database."""
    try:
        conn = sqlite3.connect('data/questionnaire.db')
        cursor = conn.cursor()
        
        # Insert the questionnaire
        cursor.execute("INSERT INTO questionnaires (title, description, created_by_id) VALUES (?, ?, ?)", 
                       (title, description, created_by_id))
        questionnaire_id = cursor.lastrowid # Get the ID of the newly inserted questionnaire
        
        # Insert all associated questions
        for question in questions_list:
            options_json = json.dumps(question.get('options', []))
            cursor.execute("INSERT INTO questions (questionnaire_id, question_text, question_type, options_json) VALUES (?, ?, ?, ?)",
                           (questionnaire_id, question['text'], question['type'], options_json))
        
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"Database error: {e}")
        return False

def get_all_questionnaires():
    """Fetches a list of all available questionnaires."""
    conn = sqlite3.connect('data/questionnaire.db')
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("SELECT id, title FROM questionnaires ORDER BY id DESC")
    questionnaires = cursor.fetchall()
    conn.close()
    return questionnaires

def get_questionnaire_details(questionnaire_id):
    """Fetches the main details of a questionnaire and all its questions."""
    conn = sqlite3.connect('data/questionnaire.db')
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    # Get questionnaire details
    cursor.execute("SELECT * FROM questionnaires WHERE id = ?", (questionnaire_id,))
    questionnaire_data = cursor.fetchone()
    
    # Get associated questions
    cursor.execute("SELECT * FROM questions WHERE questionnaire_id = ?", (questionnaire_id,))
    questions_list = cursor.fetchall()
    
    conn.close()
    return questionnaire_data, questions_list

# --- Response & Answer Functions ---

def save_response(questionnaire_id, user_id, answers_dict):
    """Saves a user's complete response to a questionnaire."""
    try:
        conn = sqlite3.connect('data/questionnaire.db')
        cursor = conn.cursor()
        
        # Create a response entry
        cursor.execute("INSERT INTO responses (questionnaire_id, user_id) VALUES (?, ?)", (questionnaire_id, user_id))
        response_id = cursor.lastrowid
        
        # Save each individual answer
        for question_id, answer_text in answers_dict.items():
            cursor.execute("INSERT INTO answers (response_id, question_id, answer_text) VALUES (?, ?, ?)",
                           (response_id, question_id, str(answer_text)))
                           
        conn.commit()
        conn.close()
        return response_id
    except Exception as e:
        print(f"Database error: {e}")
        return None

# --- Data Retrieval for Dashboard & Export ---

def get_all_responses_with_details():
    """
    Performs a complex JOIN query to fetch all data for the dashboard and master export.
    Returns a pandas DataFrame.
    """
    conn = sqlite3.connect('data/questionnaire.db')
    query = """
        SELECT
            r.id as response_id,
            r.submitted_at,
            u.name as respondent_name,
            u.email as respondent_email,
            qn.title as questionnaire_title,
            qs.question_text,
            a.answer_text
        FROM answers a
        JOIN responses r ON a.response_id = r.id
        JOIN users u ON r.user_id = u.id
        JOIN questions qs ON a.question_id = qs.id
        JOIN questionnaires qn ON r.questionnaire_id = qn.id
        ORDER BY r.submitted_at DESC
    """
    df = pd.read_sql_query(query, conn)
    conn.close()
    return df

def get_response_details_by_id(response_id):
    """
    Fetches the details for a single response, used for individual exports.
    Returns a pandas DataFrame.
    """
    conn = sqlite3.connect('data/questionnaire.db')
    query = f"""
        SELECT
            u.name as respondent_name,
            qn.title as questionnaire_title,
            r.submitted_at,
            qs.question_text,
            a.answer_text
        FROM answers a
        JOIN responses r ON a.response_id = r.id
        JOIN users u ON r.user_id = u.id
        JOIN questions qs ON a.question_id = qs.id
        JOIN questionnaires qn ON r.questionnaire_id = qn.id
        WHERE a.response_id = {response_id}
    """
    df = pd.read_sql_query(query, conn)
    conn.close()
    return df
