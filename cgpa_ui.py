import streamlit as st
import pandas as pd
from grading_utils import convert_marks_to_grade
from utils import calculate_gpa, calculate_cgpa
from ml_models import gpa_model, cgpa_model
import plotly.graph_objs as go

st.set_page_config(page_title="Student CGPA Calculator", layout="wide", page_icon="🎓")

# ---------- Mobile Optimization & PWA Setup ----------
st.markdown("""
<!-- Mobile Responsiveness & PWA Meta Tags -->
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
<meta name="theme-color" content="#4F8BF9">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta name="apple-mobile-web-app-title" content="CGPA Calculator">
<link rel="apple-touch-icon" href="https://cdn-icons-png.flaticon.com/512/3135/3135768.png">

<!-- PWA Manifest (Inline Data URL) -->
<link rel="manifest" href='data:application/manifest+json,{"name":"CGPA Calculator","short_name":"CGPA Calc","start_url":"/","display":"standalone","background_color":"#ffffff","theme_color":"#4F8BF9","icons":[{"src":"https://cdn-icons-png.flaticon.com/512/3135/3135768.png","sizes":"512x512","type":"image/png"}]}'>

<style>
/* General Mobile Responsiveness */
@media only screen and (max-width: 768px) {
    /* Stack all columns vertically on mobile */
    .stColumn, .st-emotion-cache-1r6slb0, .st-emotion-cache-12w0qpk {
        width: 100% !important;
        margin-right: 0 !important;
        margin-bottom: 1rem !important;
    }

    /* Remove fixed heights for containers */
    .stContainer [data-testid="stVerticalBlock"] {
        height: auto !important;
        padding: 0.5rem !important;
    }

    /* Adjust font sizes for mobile */
    h1 {
        font-size: 1.8rem !important;
    }
    h2 {
        font-size: 1.4rem !important;
    }
    h3 {
        font-size: 1.2rem !important;
    }
    h5 {
        font-size: 1rem !important;
    }
    .stMarkdown p, .stMarkdown div {
        font-size: 0.95rem !important;
    }

    /* Larger touch targets for buttons */
    .stButton > button {
        padding: 0.75rem 1rem !important;
        font-size: 1rem !important;
        width: 100% !important;
        margin-bottom: 0.5rem !important;
    }

    /* Adjust input field sizes for mobile */
    .stNumberInput input, .stTextInput input, .stSelectbox select, .stCheckbox label {
        padding: 0.75rem !important;
        font-size: 1rem !important;
    }

    /* Compact course expander content */
    .streamlit-expanderContent {
        padding: 0.5rem !important;
    }

    /* Adjust progress bar height */
    .stProgress > div {
        height: 1rem !important;
    }

    /* Responsive tables on mobile */
    .stTable {
        overflow-x: auto !important;
        font-size: 0.9rem !important;
    }
}

/* Improve touch target size for all interactive elements */
button, input, select, .stCheckbox {
    min-height: 48px !important;
    min-width: 48px !important;
}

/* Fix for Streamlit's default padding on wide layout */
.st-emotion-cache-16txtl3 {
    padding: 1rem !important;
}

/* Style for target CGPA containers */
.target-box {
    padding: 1rem !important;
    text-align: center !important;
}
</style>

<!-- JavaScript for A2HS Prompt -->
<script>
let deferredPrompt;

window.addEventListener('beforeinstallprompt', (e) => {
  e.preventDefault();
  deferredPrompt = e;
  
  const a2hsBanner = document.createElement('div');
  a2hsBanner.style.cssText = `
    position: fixed;
    bottom: 20px;
    left: 20px;
    right: 20px;
    background: #4F8BF9;
    color: white;
    padding: 1rem;
    border-radius: 8px;
    box-shadow: 0 2px 10px rgba(0,0,0,0.2);
    z-index: 1000;
    text-align: center;
  `;
  a2hsBanner.innerHTML = `
    Add CGPA Calculator to your Home Screen! 
    <button style="margin-left: 1rem; padding: 0.5rem 1rem; border: none; border-radius: 4px; background: white; color: #4F8BF9; font-weight: bold;">
      Add
    </button>
    <button style="margin-left: 0.5rem; padding: 0.5rem 1rem; border: none; border-radius: 4px; background: transparent; color: white;">
      Close
    </button>
  `;
  
  document.body.appendChild(a2hsBanner);
  
  a2hsBanner.querySelectorAll('button')[0].addEventListener('click', () => {
    deferredPrompt.prompt();
    deferredPrompt.userChoice.then((choiceResult) => {
      deferredPrompt = null;
      a2hsBanner.remove();
    });
  });
  
  a2hsBanner.querySelectorAll('button')[1].addEventListener('click', () => {
    a2hsBanner.remove();
  });
});

window.addEventListener('appinstalled', (evt) => {
  const banners = document.querySelectorAll('div[style*="position: fixed; bottom: 20px"]');
  banners.forEach(banner => banner.remove());
});
</script>
""", unsafe_allow_html=True)

st.title("📊 CGPA Calculator with ML Predictions")

# ---------- Grading Table ----------
st.subheader("📖 Grading Scale")
grading_table = {
    "Percentage (Marks)": [
        "93% & Above","89% - <93%","86% - <89%","82% - <86%","79% - <82%",
        "75% - <79%","72% - <75%","69% - <72%","65% - <69%","60% - <65%","<59%"
    ],
    "Letter Grades": ["A","A-","B+","B","B-","C+","C","C-","D+","D","F"],
    "G.P.A": [4.0,3.7,3.3,3.0,2.7,2.3,2.0,1.7,1.3,1.0,0.0]
}
st.table(pd.DataFrame(grading_table))

# ---------- Session State ----------
if "history" not in st.session_state:
    st.session_state.history = []
if "future_semesters" not in st.session_state:
    st.session_state.future_semesters = []
if "future_gpa" not in st.session_state:
    st.session_state.future_gpa = []
if "future_cgpa" not in st.session_state:
    st.session_state.future_cgpa = []
if "num_courses" not in st.session_state:
    st.session_state.num_courses = 3

# ---------- Dynamic Course Input ----------
current_semester = len(st.session_state.history) + 1
if current_semester <= 8:
    st.subheader(f"📌 Enter Courses for Semester {current_semester}")
else:
    st.subheader("✅ All Semesters Completed!")

col1, col2 = st.columns([1,1])
if current_semester <= 8:
    with col1:
        if st.button("+ Add Course"):
            st.session_state.num_courses += 1
    with col2:
        if st.session_state.num_courses > 1 and st.button("- Remove Course"):
            st.session_state.num_courses -= 1

grades, credits, course_names = [], [], []

if current_semester <= 8:
    for i in range(st.session_state.num_courses):
        with st.expander(f"Course {i+1} Details", expanded=True):
            # Responsive columns: optimized for mobile
            col1, col2, col3 = st.columns([3,1,1])
            with col1:
                course_name = st.text_input(f"Course {i+1} Name", f"Course_{i+1}", key=f"name{current_semester}_{i}")
                course_names.append(course_name)
                marks = st.number_input(f"Marks (%)", 0, 100, 85, key=f"marks{current_semester}_{i}")
                letter, gpa = convert_marks_to_grade(marks)
                grades.append(gpa)
            with col2:
                is_thesis = st.checkbox("Thesis/Project (6 credits)", key=f"thesis{current_semester}_{i}")
                credit = 6 if is_thesis else st.selectbox("Credits", [1.5,3,4], index=1, key=f"credit{current_semester}_{i}")
                credits.append(credit)
            with col3:
                color = "green" if gpa>=3.7 else "blue" if gpa>=3.0 else "orange" if gpa>=2.0 else "red"
                st.markdown(f"**Grade:** <span style='color:{color}'>{letter} ({gpa})</span>", unsafe_allow_html=True)

# ---------- Calculate Semester GPA ----------
if current_semester <= 8 and st.button("Calculate Semester GPA"):
    semester_gpa = calculate_gpa(grades, credits)
    total_credits = sum(credits)
    st.session_state.history.append((semester_gpa, total_credits))
    cgpa = calculate_cgpa(st.session_state.history)

    # ---------- Progress Bars ----------
    st.markdown(f"🎯 **Semester {current_semester} GPA: {semester_gpa} / 4.0**")
    st.progress(int((semester_gpa/4.0)*100))
    st.markdown(f"📊 **Cumulative CGPA: {cgpa} / 4.0**")
    st.progress(int((cgpa/4.0)*100))

    # ---------- Interactive Trend Chart ----------
    semesters = list(range(1, len(st.session_state.history)+1))
    gpas = [x[0] for x in st.session_state.history]
    c_gpas = [calculate_cgpa(st.session_state.history[:i+1]) for i in range(len(st.session_state.history))]

    fig = go.Figure()
    fig.add_trace(go.Scatter(x=semesters, y=gpas, mode='lines+markers', name="Semester GPA", line=dict(color='blue')))
    fig.add_trace(go.Scatter(x=semesters, y=c_gpas, mode='lines+markers', name="Cumulative CGPA", line=dict(color='green')))

    # Predicted future semesters (if any)
    if st.session_state.future_semesters:
        fig.add_trace(go.Scatter(x=st.session_state.future_semesters, y=st.session_state.future_gpa, 
                                 mode='lines+markers', name="Predicted Semester GPA", line=dict(color='blue', dash='dash')))
        fig.add_trace(go.Scatter(x=st.session_state.future_semesters, y=st.session_state.future_cgpa, 
                                 mode='lines+markers', name="Predicted CGPA", line=dict(color='green', dash='dash')))

    fig.update_layout(title="📈 GPA & CGPA Trend with Predictions",
                      xaxis_title="Semester",
                      yaxis_title="GPA / CGPA",
                      yaxis=dict(range=[0,4]),
                      legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1))
    st.plotly_chart(fig, use_container_width=True)

    # ---------- Semester History Table ----------
    df_history = pd.DataFrame(st.session_state.history, columns=["Semester GPA","Credits"])
    df_history["CGPA"] = [calculate_cgpa(st.session_state.history[:i+1]) for i in range(len(st.session_state.history))]
    df_history.index += 1
    df_history.index.name = "Semester"
    st.subheader("📋 Semester History")
    st.table(df_history)

    # ---------- Next Semester Button ----------
    if current_semester < 8:
        if st.button("Go to Next Semester ➡️"):
            st.session_state.num_courses = 3  # reset courses
            st.rerun()
    else:
        st.success(f"🎉 Final CGPA after 8 semesters: **{cgpa:.2f} / 4.0**")

# ---------- ML Prediction ----------
st.subheader("🤖 Predict Future GPA & CGPA")
num_future = st.number_input("Number of Future Semesters", 1, 8, 1)
expected_avg = st.number_input("Expected Average Grade Point", 0.0, 4.0, 3.2)
expected_credits = st.number_input("Expected Credit Hours", 1, 30, 18)

if st.button("Predict Future Performance"):
    future_semesters = list(range(len(st.session_state.history)+1, len(st.session_state.history)+1+num_future))
    future_gpa = []
    future_cgpa = []
    temp_history = st.session_state.history.copy()

    for sem in future_semesters:
        features = [[sem, expected_avg, expected_credits]]
        pred_gpa = gpa_model.predict(features)[0]
        pred_cgpa = cgpa_model.predict(features)[0]
        temp_history.append((pred_gpa, expected_credits))
        future_gpa.append(pred_gpa)
        future_cgpa.append(pred_cgpa)

    st.session_state.future_semesters = future_semesters
    st.session_state.future_gpa = future_gpa
    st.session_state.future_cgpa = future_cgpa

    st.markdown("📈 **Predicted Future Performance**")
    for i, sem in enumerate(st.session_state.future_semesters):
        st.markdown(f"Semester {sem} GPA: {future_gpa[i]:.2f} / 4.0")
        st.progress(int((future_gpa[i]/4.0)*100))
        st.markdown(f"Predicted CGPA up to Semester {sem}: {future_cgpa[i]:.2f} / 4.0")
        st.progress(int((future_cgpa[i]/4.0)*100))


# ---------- NEW FEATURE: Target CGPA Calculator ----------
st.subheader("🎯 Target CGPA Calculator")

# Calculate current metrics for target CGPA calculation
current_total_quality_points = sum(gpa * credits for gpa, credits in st.session_state.history)
current_total_credits = sum(credits for _, credits in st.session_state.history)
completed_semesters = len(st.session_state.history)
remaining_semesters = 8 - completed_semesters  # Max 8 semesters as per university norms
default_avg_credits = 18  # Average credit hours per semester

# Create two equal-width columns for target CGPA and remaining semesters
col_target, col_remaining = st.columns(2, gap="large")

# Target CGPA Input Box
with col_target:
    with st.container(border=True):
        st.markdown("<div class='target-box'>", unsafe_allow_html=True)
        st.markdown("<h5>Desired Target CGPA</h5>", unsafe_allow_html=True)
        target_cgpa = st.number_input(
            label="Enter target CGPA",
            min_value=0.0,
            max_value=4.0,
            value=3.5,
            step=0.01,
            key="target_cgpa_input",
            label_visibility="collapsed"
        )
        # Display target CGPA prominently
        st.markdown(f"""
        <div style='font-size: 2.2rem; font-weight: 700; margin-top: 10px;'>
            {target_cgpa:.2f}
        </div>
        </div>
        """, unsafe_allow_html=True)

# Remaining Semesters Display Box
with col_remaining:
    with st.container(border=True):
        st.markdown("<div class='target-box'>", unsafe_allow_html=True)
        st.markdown("<h5>Remaining Semesters</h5>", unsafe_allow_html=True)
        # Display remaining semesters prominently
        st.markdown(f"""
        <div style='font-size: 2.2rem; font-weight: 700; margin-top: 10px;'>
            {remaining_semesters}
        </div>
        """, unsafe_allow_html=True)
        if remaining_semesters == 0:
            st.caption("<p style='color: #666; margin-top: 10px;'>All 8 semesters completed!</p>", unsafe_allow_html=True)
        else:
            st.caption(f"<p style='color: #666; margin-top: 10px;'>Out of maximum 8 semesters</p>", unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

# Calculate Required GPA Button and Logic
if st.button("🔍 Calculate Required Semester GPA", key="calc_required_gpa_btn"):
    if remaining_semesters == 0:
        st.warning("⚠️ You have no semesters left to improve your CGPA!")
    elif current_total_credits == 0:
        st.info("ℹ️ You haven't completed any semesters yet. Your target CGPA will be your average GPA across all semesters.")
    else:
        current_cgpa = calculate_cgpa(st.session_state.history)
        
        if target_cgpa <= current_cgpa:
            st.success(f"""
            🎉 Great! Your current CGPA ({current_cgpa:.2f}) is already higher than or equal to your target ({target_cgpa:.2f})!
            """)
        else:
            # Calculate required metrics
            total_credits_final = current_total_credits + (remaining_semesters * default_avg_credits)
            required_total_quality = target_cgpa * total_credits_final
            remaining_quality_needed = required_total_quality - current_total_quality_points
            required_avg_gpa_per_sem = remaining_quality_needed / (remaining_semesters * default_avg_credits)
            
            # Create result container
            with st.container(border=True):
                st.markdown("<h5 style='text-align: center;'>📊 Required Performance Details</h5>", unsafe_allow_html=True)
                
                # Result table
                result_data = {
                    "Metric": ["Current CGPA", "Target CGPA", "Remaining Semesters", "Required Avg GPA per Semester"],
                    "Value": [
                        f"{current_cgpa:.2f}",
                        f"{target_cgpa:.2f}",
                        f"{remaining_semesters}",
                        f"<b>{required_avg_gpa_per_sem:.2f}</b> / 4.0"
                    ]
                }
                st.markdown(pd.DataFrame(result_data).to_html(index=False, escape=False), unsafe_allow_html=True)
                
                # Advisory message
                if required_avg_gpa_per_sem > 4.0:
                    st.error(f"""
                    ❌ Warning: To reach {target_cgpa:.2f} CGPA in {remaining_semesters} semesters, you need an average GPA of {required_avg_gpa_per_sem:.2f} per semester, which is above the maximum possible (4.0)!
                    """)
                else:
                    st.info(f"""
                    💡 If you maintain a GPA of {required_avg_gpa_per_sem:.2f} for the remaining {remaining_semesters} semesters, you will reach your target CGPA!
                    """)