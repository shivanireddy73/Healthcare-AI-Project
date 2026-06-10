import streamlit as st
import pandas as pd
import sqlite3

from sklearn.ensemble import RandomForestClassifier
from pypdf import PdfReader
from azure.storage.blob import BlobServiceClient

# =====================================================
# PAGE CONFIG
# =====================================================
st.set_page_config(
    page_title="Healthcare AI Hospital System",
    layout="wide"
)

# =====================================================
# USERS (ADMIN + DOCTOR)
# =====================================================
USERS = {
    "admin": {
        "password": "admin123",
        "role": "admin"
    },
    "doctor": {
        "password": "doc123",
        "role": "doctor"
    }
}

# =====================================================
# SESSION STATE
# =====================================================
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "user" not in st.session_state:
    st.session_state.user = None

if "role" not in st.session_state:
    st.session_state.role = None

# =====================================================
# SQLITE DATABASE
# =====================================================
conn = sqlite3.connect(
    "hospital.db",
    check_same_thread=False
)

c = conn.cursor()

c.execute("""
CREATE TABLE IF NOT EXISTS patients (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    age INTEGER,
    sugar INTEGER,
    bp INTEGER,
    risk TEXT
)
""")

conn.commit()

# =====================================================
# MACHINE LEARNING MODEL
# =====================================================
data = pd.read_csv("diabetes_data.csv")

X = data[["Age", "Sugar", "BP"]]
y = data["Risk"]

model = RandomForestClassifier()

model.fit(X, y)

# =====================================================
# AZURE BLOB STORAGE
# =====================================================
try:

    connection_string = st.secrets["AZURE_CONNECTION_STRING"]

    blob_service_client = BlobServiceClient.from_connection_string(
        connection_string
    )

    container_client = blob_service_client.get_container_client(
        "reports"
    )

except:
    container_client = None

# =====================================================
# LOGIN FUNCTION
# =====================================================
def login():

    st.title("🏥 Hospital Login System")

    username = st.text_input(
        "Username"
    ).strip()

    password = st.text_input(
        "Password",
        type="password"
    ).strip()

    if st.button("Login"):

        if username in USERS:

            if USERS[username]["password"] == password:

                st.session_state.logged_in = True
                st.session_state.user = username
                st.session_state.role = USERS[username]["role"]

                st.success(
                    f"Welcome {username} ({st.session_state.role})"
                )

                st.rerun()

            else:
                st.error("Wrong Password")

        else:
            st.error("User Not Found")

# =====================================================
# LOGOUT FUNCTION
# =====================================================
def logout():

    st.session_state.logged_in = False
    st.session_state.user = None
    st.session_state.role = None

    st.rerun()

# =====================================================
# SIDEBAR
# =====================================================
st.sidebar.title("🏥 Healthcare AI System")

if st.session_state.logged_in:

    st.sidebar.success(
        f"Logged in as {st.session_state.user}"
    )

    st.sidebar.info(
        f"Role: {st.session_state.role}"
    )

    if st.sidebar.button("Logout"):
        logout()

    menu = st.sidebar.radio(
        "Navigation",
        [
            "Dashboard",
            "Doctor Panel",
            "Upload PDF",
            "AI Chatbot",
            "Admin Panel"
        ]
    )

else:
    menu = "Login"

# =====================================================
# LOGIN PAGE
# =====================================================
if menu == "Login":

    login()

# =====================================================
# DASHBOARD
# =====================================================
elif menu == "Dashboard":

    if not st.session_state.logged_in:

        st.warning("Please login first")

    else:

        st.title("🏥 Hospital AI Dashboard")

        df = pd.read_sql(
            "SELECT * FROM patients",
            conn
        )

        total_patients = len(df)

        high_risk = len(
            df[df["risk"] == "High Risk"]
        )

        low_risk = len(
            df[df["risk"] == "Low Risk"]
        )

        # KPI CARDS
        col1, col2, col3 = st.columns(3)

        col1.metric(
            "👨‍⚕️ Total Patients",
            total_patients
        )

        col2.metric(
            "⚠ High Risk",
            high_risk
        )

        col3.metric(
            "✅ Low Risk",
            low_risk
        )

        st.markdown("---")

        # CHART
        st.subheader("📊 Risk Analytics")

        if not df.empty:

            st.bar_chart(
                df["risk"].value_counts()
            )

        st.markdown("---")

        # TABLE
        st.subheader("📋 Patient Records")

        st.dataframe(df)

# =====================================================
# DOCTOR PANEL
# =====================================================
elif menu == "Doctor Panel":

    if not st.session_state.logged_in:

        st.warning("Please login first")

    elif st.session_state.role != "doctor":

        st.error("Access Denied: Doctor Only")

    else:

        st.title("🧠 Disease Prediction System")

        col1, col2, col3 = st.columns(3)

        age = col1.number_input(
            "Age",
            0,
            120
        )

        sugar = col2.number_input(
            "Blood Sugar",
            0,
            500
        )

        bp = col3.number_input(
            "Blood Pressure",
            0,
            200
        )

        if st.button("Predict Risk"):

            prediction = model.predict(
                [[age, sugar, bp]]
            )

            probability = model.predict_proba(
                [[age, sugar, bp]]
            )

            if prediction[0] == 1:

                risk = "High Risk"

                st.error(
                    "⚠ High Diabetes Risk"
                )

            else:

                risk = "Low Risk"

                st.success(
                    "✅ Low Diabetes Risk"
                )

            # SAVE TO DATABASE
            c.execute("""
                INSERT INTO patients
                (age, sugar, bp, risk)
                VALUES (?, ?, ?, ?)
            """, (
                age,
                sugar,
                bp,
                risk
            ))

            conn.commit()

            st.subheader(
                "Prediction Confidence"
            )

            st.write(probability)

# =====================================================
# PDF UPLOAD PAGE
# =====================================================
elif menu == "Upload PDF":

    if not st.session_state.logged_in:

        st.warning("Please login first")

    else:

        st.title("📄 Upload Medical Report")

        uploaded_file = st.file_uploader(
            "Upload PDF File",
            type=["pdf"]
        )

        if uploaded_file is not None:

            st.success(
                "PDF uploaded successfully"
            )

            # READ PDF
            reader = PdfReader(uploaded_file)

            text = ""

            for page in reader.pages:

                extracted = page.extract_text()

                if extracted:
                    text += extracted

            # DISPLAY PDF TEXT
            st.subheader(
                "📑 Extracted Medical Report"
            )

            st.write(text)

            # SAVE TO AZURE
            if container_client:

                try:

                    uploaded_file.seek(0)

                    container_client.upload_blob(
                        name=uploaded_file.name,
                        data=uploaded_file,
                        overwrite=True
                    )

                    st.success(
                        "Uploaded to Azure Blob Storage ☁"
                    )

                except Exception as e:

                    st.error(
                        f"Azure Upload Failed: {e}"
                    )

# =====================================================
# FREE AI CHATBOT
# =====================================================
elif menu == "AI Chatbot":

    if not st.session_state.logged_in:

        st.warning("Please login first")

    else:

        st.title("🤖 Healthcare Assistant")

        st.write(
            "Ask healthcare-related questions"
        )

        user_question = st.text_input(
            "Enter your question"
        )

        if st.button("Ask AI"):

            question = user_question.lower()

            # DIABETES
            if "diabetes" in question:

                st.success("""
                Diabetes is a condition where blood sugar
                levels become too high.

                Common symptoms:
                • Increased thirst
                • Frequent urination
                • Fatigue
                """)

            # BLOOD PRESSURE
            elif "blood pressure" in question:

                st.success("""
                High blood pressure can increase
                heart disease risk.

                Tips:
                • Reduce salt
                • Exercise regularly
                • Eat healthy food
                """)

            # FEVER
            elif "fever" in question:

                st.success("""
                Fever may occur due to infection.

                Recommendations:
                • Drink fluids
                • Take rest
                • Consult doctor if severe
                """)

            # HEART
            elif "heart" in question:

                st.success("""
                Heart health tips:
                • Exercise daily
                • Avoid smoking
                • Maintain healthy diet
                """)

            # DEFAULT
            else:

                st.info("""
                Sorry, I currently support:
                • diabetes
                • blood pressure
                • fever
                • heart health
                """)

# =====================================================
# ADMIN PANEL
# =====================================================
elif menu == "Admin Panel":

    if not st.session_state.logged_in:

        st.warning("Please login first")

    elif st.session_state.role != "admin":

        st.error("Access Denied: Admin Only")

    else:

        st.title("🛡 Admin Control Panel")

        df = pd.read_sql(
            "SELECT * FROM patients",
            conn
        )

        st.subheader(
            "📋 All Patient Records"
        )

        st.dataframe(df)

        st.markdown("---")

        st.subheader(
            "📈 Hospital Analytics"
        )

        if not df.empty:

            st.bar_chart(
                df["risk"].value_counts()
            )

        col1, col2 = st.columns(2)

        col1.metric(
            "Total Patients",
            len(df)
        )

        col2.metric(
            "High Risk Cases",
            len(
                df[df["risk"] == "High Risk"]
            )
        )

# =====================================================
# DEFAULT
# =====================================================
else:

    st.info(
        "Please login to continue"
    )