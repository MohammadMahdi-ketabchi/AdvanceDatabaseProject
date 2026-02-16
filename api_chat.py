import streamlit as st
import pandas as pd
import re
from sqlalchemy import create_engine, text
import g4f
import re

def clean_sql_query(query: str) -> str:
    """
    Remove markdown code fences like ```sql ... ```
    """
    if not query:
        return query

    # حذف ```sql و ```
    query = re.sub(r"```sql", "", query, flags=re.IGNORECASE)
    query = query.replace("```", "")

    return query.strip()
# -----------------------------
# DATABASE
# -----------------------------
engine = create_engine("sqlite:///gold.db")

# -----------------------------
# SCHEMA
# -----------------------------
SCHEMA = """
Table: dataset_gold

Columns:
id INTEGER PRIMARY KEY
Booking_ID TEXT
Customer_ID TEXT
Timestamp TEXT
Booking_Status TEXT
Vehicle_Type TEXT
Hour INTEGER
Day_of_Week TEXT
Month TEXT
Booking_Value REAL
Ride_Distance REAL
Revenue_Per_Km REAL
Payment_Method TEXT
Driver_Ratings REAL
Customer_Rating REAL
Unified_Cancellation_Reason TEXT
"""

# -----------------------------
# AI → SQL
# -----------------------------
def generate_sql(question):

    prompt = f"""
You are a SQL expert.

Database schema:
{SCHEMA}

Rules:
- Only generate SELECT queries
- Never generate UPDATE, DELETE, INSERT, DROP
- Use LIMIT 10 if user didn't specify limit
- Return ONLY SQL query
- Table name is dataset_gold

User question:
{question}
"""

    response = g4f.ChatCompletion.create(
        model="gpt-4",
        messages=[{"role": "user", "content": prompt}]
    )

    return response.strip()


# -----------------------------
# SECURITY VALIDATION
# -----------------------------
def validate_sql(sql):

    sql_lower = sql.lower()

    forbidden = ["update", "delete", "insert", "drop", "alter"]

    for word in forbidden:
        if word in sql_lower:
            return False, "Dangerous command detected"

    if "select" not in sql_lower:
        return False, "Only SELECT allowed"

    # add LIMIT if not exists
    if "limit" not in sql_lower:
        sql += " LIMIT 10"

    return True, sql


# -----------------------------
# EXECUTE QUERY
# -----------------------------
def run_query(sql):
    with engine.connect() as conn:
        df = pd.read_sql(text(sql), conn)
    return df


# -----------------------------
# STREAMLIT UI
# -----------------------------
st.title(" AI Database Chat")

st.write("Ask questions about ride business data in English")

user_question = st.text_input("Your Question")

if st.button("Ask"):

    if not user_question:
        st.warning("Please enter a question")
        st.stop()

    # Domain check
    domain_keywords = [
        "booking", "ride", "revenue", "customer",
        "vehicle", "payment", "rating", "cancel"
    ]

    if not any(k in user_question.lower() for k in domain_keywords):
        st.error("Question خارج از حوزه دیتابیس است")
        st.stop()

    with st.spinner("Generating SQL..."):

        sql = generate_sql(user_question)
        sql = clean_sql_query(sql)

        st.subheader("Generated SQL")
        st.code(sql, language="sql")

        valid, result = validate_sql(sql)

        if not valid:
            st.error(result)
            st.stop()

        safe_sql = result

        try:
            df = run_query(safe_sql)

            st.subheader("Result")
            st.dataframe(df)

        except Exception as e:
            st.error(str(e))
