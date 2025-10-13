import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from wordcloud import WordCloud
import os

# ---------------------------
# Page Config
# ---------------------------
st.set_page_config(page_title="College Feedback System", layout="wide")

st.sidebar.title("🎓 College Feedback System")
menu = st.sidebar.radio("Go to", ["Feedback Form", "Dashboard"])

FILE_PATH = "feedback_data.csv"

# ---------------------------
# Ensure CSV exists with sample data
# ---------------------------
if not os.path.exists(FILE_PATH):
    sample_data = [
        {"Name":"Alice","Department":"BSc","Faculty":"Dr. Smith","Punctuality":8,"Teaching":9,
         "Interaction":7,"LabFacilities":8,"Syllabus":9,"Overall":8,"Comments":"Great teaching!"},
        {"Name":"Bob","Department":"BBA","Faculty":"Prof. Johnson","Punctuality":7,"Teaching":6,
         "Interaction":8,"LabFacilities":7,"Syllabus":6,"Overall":7,"Comments":"Needs more interaction"}
    ]
    pd.DataFrame(sample_data).to_csv(FILE_PATH, index=False)

# ---------------------------
# Feedback Form (Visible to all)
# ---------------------------
if menu == "Feedback Form":
    st.title("📝 Student Feedback Form")
    st.write("Please provide your honest feedback to help improve our college.")

    name = st.text_input("Student Name")
    department = st.selectbox("Department", ["BSc", "BBA", "BCA", "BCom", "BA", "MBA"])
    faculty = st.text_input("Faculty Name")

    st.subheader("Rate the following (out of 10):")
    punctuality = st.slider("Punctuality of Faculty", 1, 10, 5)
    teaching = st.slider("Teaching Quality", 1, 10, 5)
    interaction = st.slider("Interaction with Students", 1, 10, 5)
    lab = st.slider("Lab/Practical Facilities", 1, 10, 5)
    syllabus = st.slider("Syllabus Coverage", 1, 10, 5)
    overall = st.slider("Overall Satisfaction", 1, 10, 5)

    comments = st.text_area("Additional Comments")

    if st.button("Submit Feedback"):
        new_data = {
            "Name": name,
            "Department": department,
            "Faculty": faculty,
            "Punctuality": punctuality,
            "Teaching": teaching,
            "Interaction": interaction,
            "LabFacilities": lab,
            "Syllabus": syllabus,
            "Overall": overall,
            "Comments": comments
        }

        df = pd.read_csv(FILE_PATH)
        df = pd.concat([df, pd.DataFrame([new_data])], ignore_index=True)
        df.to_csv(FILE_PATH, index=False)

        st.success("✅ Feedback submitted successfully! Thank you for your time.")
        st.balloons()

# ---------------------------
# Dashboard (Login required)
# ---------------------------
elif menu == "Dashboard":
    st.title("📊 Feedback Dashboard")

    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if st.button("Login"):
        USERS = {"admin":"admin123", "hod":"hod123", "principal":"prin123", "faculty":"fac123"}

        if USERS.get(username.lower()) == password:
            st.success(f"Welcome {username.upper()}!")

            df = pd.read_csv(FILE_PATH)
            df.columns = df.columns.str.strip()  # remove any spaces from column names

            if len(df) == 0:
                st.info("No feedback available yet.")
            else:
                st.subheader("📁 Feedback Data Preview")
                st.dataframe(df)

                numeric_cols = ['Punctuality','Teaching','Interaction','LabFacilities','Syllabus','Overall']
                # Safe numeric conversion
                for col in numeric_cols:
                    if col in df.columns:
                        df[col] = pd.to_numeric(df[col], errors='coerce')

                # Average Ratings
                st.subheader("⭐ Average Ratings")
                avg_ratings = df[[col for col in numeric_cols if col in df.columns]].mean().round(2)

                col1, col2 = st.columns(2)
                with col1:
                    st.bar_chart(avg_ratings)
                with col2:
                    fig, ax = plt.subplots()
                    ax.pie(avg_ratings, labels=avg_ratings.index, autopct="%1.1f%%", startangle=90)
                    ax.set_title("Average Ratings Pie Chart")
                    st.pyplot(fig)

                # Department-wise Analysis
                if "Department" in df.columns and "Overall" in df.columns:
                    st.subheader("🏫 Department-wise Average (Overall Rating)")
                    dept_avg = df.groupby("Department")["Overall"].mean().sort_values(ascending=False)
                    fig, ax = plt.subplots()
                    dept_avg.plot(kind="bar", ax=ax)
                    ax.set_ylabel("Average Overall Rating")
                    st.pyplot(fig)
                else:
                    dept_avg = pd.Series()

                # Sentiment Icons
                def get_sentiment_icon(rating):
                    if rating >= 8:
                        return "😊 Excellent"
                    elif rating >= 5:
                        return "😐 Average"
                    else:
                        return "😞 Poor"

                st.subheader("📈 Summary with Sentiment Icons")
                avg_overall = avg_ratings["Overall"] if "Overall" in avg_ratings.index else 0
                total_feedback = len(df)
                best_dept = dept_avg.idxmax() if not dept_avg.empty else "N/A"
                sentiment = get_sentiment_icon(avg_overall)

                c1, c2, c3 = st.columns(3)
                c1.metric("Overall Average", f"{avg_overall:.2f}/10", sentiment)
                c2.metric("Highest Rated Dept", best_dept)
                c3.metric("Total Feedbacks", total_feedback)

                # Word Cloud
                st.subheader("💬 Word Cloud from Comments")
                if "Comments" in df.columns:
                    comments_text = " ".join(str(c) for c in df["Comments"].dropna())
                else:
                    comments_text = ""
                if not comments_text.strip():
                    comments_text = "No comments yet"
                wordcloud = WordCloud(width=800, height=400, background_color='white').generate(comments_text)
                fig, ax = plt.subplots(figsize=(10, 5))
                ax.imshow(wordcloud, interpolation='bilinear')
                ax.axis("off")
                st.pyplot(fig)

        else:
            st.error("Invalid login credentials.")