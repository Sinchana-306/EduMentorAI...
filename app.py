import streamlit as st
from datetime import datetime
import os
import PyPDF2
from reportlab.pdfgen import canvas

# =========================================
# CONFIG
# =========================================
st.set_page_config(
    page_title="EduMentor AI",
    page_icon="📚",
    layout="wide"
)

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# =========================================
# CSS
# =========================================
st.markdown("""
<style>
.main { background-color: #0f172a; }
h1,h2,h3,h4,h5,p,label { color: white; }
.stButton button {
    background-color: #2563eb;
    color: white;
    border-radius: 10px;
    height: 45px;
    width: 100%;
}
</style>
""", unsafe_allow_html=True)

# =========================================
# TITLE
# =========================================
st.title("📚 EduMentor AI")
st.subheader("Smart PDF-Based Learning Platform")

# =========================================
# SIDEBAR
# =========================================
role = st.sidebar.selectbox("Select Role", ["Student", "Faculty"])

feature = st.sidebar.selectbox(
    "Choose Feature",
    [
        "Study Planner",
        "Notes Summarizer",
        "Quiz Generator",
        "Doubt Solver",
        "Productivity Assistant",
        "File Sharing",
        "File Converter"
    ]
)

# =========================================
# PDF READER FUNCTION
# =========================================
def read_pdf(file):
    if file is not None:
        reader = PyPDF2.PdfReader(file)
        text = ""
        for page in reader.pages:
            text += page.extract_text() or ""
        return text
    return ""

# =========================================
# STUDY PLANNER (FIXED)
# =========================================
if feature == "Study Planner":

    st.header("📅 Smart Study Planner")

    subjects = st.text_area("Enter subjects (comma separated)")
    days = st.slider("Number of Days", 1, 14, 5)
    total_hours = st.slider("Total Study Hours", 1, 12, 6)

    if st.button("Generate Plan"):

        if subjects.strip() == "":
            st.error("Please enter subjects")
        else:

            subject_list = [s.strip() for s in subjects.split(",") if s.strip()]

            if len(subject_list) == 0:
                st.error("Invalid subjects")
            else:

                st.success("Your Study Plan is Ready 📚")

                base_time = total_hours * 60  # convert to minutes

                # Give weight (first subject = more focus)
                weights = []
                for i in range(len(subject_list)):
                    weights.append(len(subject_list) - i)

                total_weight = sum(weights)

                minutes_per_subject = [
                    (w / total_weight) * base_time
                    for w in weights
                ]

                index = 0

                for d in range(1, days + 1):

                    st.subheader(f"Day {d}")

                    for i, s in enumerate(subject_list):

                        hrs = minutes_per_subject[i] / 60

                        st.write(f"📘 {s} → {hrs:.2f} hrs")

# =========================================
# NOTES SUMMARIZER (PDF)
# =========================================
elif feature == "Notes Summarizer":

    st.header("📝 Notes Summarizer (PDF)")

    file = st.file_uploader("Upload PDF Notes", type=["pdf"])

    if st.button("Summarize"):

        text = read_pdf(file)

        if text.strip() == "":
            st.error("Upload a valid PDF")
        else:

            sentences = [s.strip() for s in text.split(".") if len(s.strip()) > 20]

            st.success("Summary Ready")

            for s in sentences[:15]:
                st.write("•", s)

# =========================================
# QUIZ GENERATOR (PDF)
# =========================================
elif feature == "Quiz Generator":

    st.header("❓ Short Answer Quiz Generator (PDF)")

    file = st.file_uploader("Upload PDF for Quiz", type=["pdf"])

    if "quiz_data" not in st.session_state:
        st.session_state.quiz_data = []

    if "user_answers" not in st.session_state:
        st.session_state.user_answers = {}

    if st.button("Generate Quiz"):

        text = read_pdf(file)

        if text.strip() == "":
            st.error("Upload a valid PDF")
        else:

            st.session_state.quiz_data = [
                x.strip() for x in text.split(".") if len(x.strip()) > 10
            ][:5]

            st.session_state.user_answers = {}

    # ================= SHOW SHORT ANSWER QUESTIONS =================
    if st.session_state.quiz_data:

        st.subheader("✍️ Answer the Questions")

        for i, q in enumerate(st.session_state.quiz_data):

            st.write(f"**Q{i+1}: {q}?**")

            st.session_state.user_answers[i] = st.text_input(
                f"Answer {i+1}",
                key=f"ans_{i}"
            )

        # ================= CHECK ANSWERS =================
        if st.button("Submit Quiz"):

            st.subheader("📊 Results")

            score = 0

            for i, q in enumerate(st.session_state.quiz_data):

                user_ans = st.session_state.user_answers.get(i, "").lower()
                keywords = q.lower().split()

                # simple keyword matching
                if any(word in user_ans for word in keywords[:3]):
                    st.success(f"Q{i+1}: Good Answer ✅")
                    score += 1
                else:
                    st.error(f"Q{i+1}: Needs Improvement ❌")

            st.write(f"### 🎯 Final Score: {score}/5")

# =========================================
# DOUBT SOLVER (PDF)
# =========================================
elif feature == "Doubt Solver":

    st.header("🤖 Doubt Solver (PDF)")

    file = st.file_uploader("Upload PDF Notes", type=["pdf"])
    doubt = st.text_input("Enter Your Doubt")

    if st.button("Solve"):

        text = read_pdf(file)

        if text.strip() == "" or doubt.strip() == "":
            st.error("Upload PDF and enter doubt")
        else:

            sentences = text.split(".")
            words = doubt.lower().split()

            results = [
                s.strip()
                for s in sentences
                if any(w in s.lower() for w in words)
            ]

            if results:
                for r in results[:10]:
                    st.write("•", r)
            else:
                st.warning("No matching answer found")

# =========================================
# PRODUCTIVITY ASSISTANT
# =========================================
elif feature == "Productivity Assistant":

    st.header("⏳ Productivity Assistant")

    study = st.slider("Study Time (min)", 15, 60, 25)
    brk = st.slider("Break Time (min)", 5, 20, 5)

    st.info(f"Study {study} min → Break {brk} min")

    st.write("🕒", datetime.now().strftime("%H:%M:%S"))

# =========================================
# FILE SHARING (PDF ONLY)
# =========================================
elif feature == "File Sharing":

    st.header("📁 File Sharing System")

    if role == "Faculty":

        st.subheader("👨‍🏫 Faculty Dashboard")

        file = st.file_uploader("Upload PDF Only", type=["pdf"])

        if st.button("Upload PDF"):

            if file is None:
                st.error("Select a PDF file")
            else:

                file_path = os.path.join(UPLOAD_FOLDER, file.name)

                with open(file_path, "wb") as f:
                    f.write(file.getbuffer())

                st.success("PDF Uploaded Successfully ✅")

    else:

        st.subheader("🎓 Student Dashboard")

        files = [f for f in os.listdir(UPLOAD_FOLDER) if f.endswith(".pdf")]

        if not files:
            st.warning("No PDFs uploaded yet")
        else:

            st.success("Available PDFs:")

            for f in files:

                file_path = os.path.join(UPLOAD_FOLDER, f)

                st.write("📄", f)

                with open(file_path, "rb") as file_data:
                    st.download_button(
                        label=f"Download {f}",
                        data=file_data,
                        file_name=f,
                        mime="application/pdf"
                    )

# =========================================
# FILE CONVERTER (TXT → PDF OPTIONAL)
# =========================================
elif feature == "File Converter":

    st.header("📄 TXT → PDF Converter")

    file = st.file_uploader("Upload TXT File", type=["txt"])

    if st.button("Convert"):

        if file is None:
            st.error("Upload TXT file")
        else:

            text = file.getvalue().decode("utf-8")

            pdf_path = os.path.join(UPLOAD_FOLDER, "converted.pdf")

            c = canvas.Canvas(pdf_path)

            y = 800

            for line in text.split("\n"):
                c.drawString(50, y, line[:100])
                y -= 20

                if y < 50:
                    c.showPage()
                    y = 800

            c.save()

            st.success("PDF Created Successfully ✅")

            with open(pdf_path, "rb") as f:
                st.download_button(
                    "Download PDF",
                    f,
                    file_name="converted.pdf",
                    mime="application/pdf"
                )

# =========================================
# FOOTER
# =========================================
st.markdown("---")
st.caption("EduMentor AI • PDF-Based Smart Learning System")