import streamlit as st
import pandas as pd

# --- 1. PAGE CONFIGURATION ---
st.set_page_config(
    page_title="PRP Precision Planner Pro",
    page_icon="🧪",
    layout="centered"
)

# --- 2. SECURITY & LOGIN LAYER ---
def check_password():
    """Returns True if the user had the correct password."""
    def password_entered():
        """Checks whether a password entered by the user is correct."""
        if st.session_state["password"] == "PRP_PRO_2026":
            st.session_state["password_correct"] = True
            del st.session_state["password"]  # Remove password from session state
        else:
            st.session_state["password_correct"] = False

    if "password_correct" not in st.session_state:
        st.title("🔐 Secure Access Required")
        st.text_input(
            "Enter Team Access Code", type="password", on_change=password_entered, key="password"
        )
        st.info("Authorized Personnel Only. Contact your administrator for the code.")
        return False
    elif not st.session_state["password_correct"]:
        st.title("🔐 Secure Access Required")
        st.text_input(
            "Enter Team Access Code", type="password", on_change=password_entered, key="password"
        )
        st.error("😕 Invalid Code. Access Denied.")
        return False
    else:
        return True

# --- 3. MAIN APP CODE ---
if check_password():
    st.title("🧪 PRP Precision Dosing Planner")
    
    # --- DISCLAIMER ---
    with st.expander("⚖️ Clinical Disclaimer & Terms of Use"):
        st.write("""
            This calculator is a clinical decision support tool intended for use by trained healthcare professionals. 
            The results are based on mathematical models of platelet recovery and are not a guarantee of individual patient outcomes. 
            Clinical judgment regarding patient safety and anatomic limits should always take precedence.
        """)
        agreed = st.checkbox("I acknowledge that I am a trained professional and agree to the terms.")

    if agreed:
        # --- SIDEBAR: SYSTEM & TARGETS ---
        st.sidebar.header("⚙️ Global Settings")
        sys_eff = st.sidebar.slider("System Mechanical Efficiency (%)", 50, 100, 85, help="Mechanical capture rate of the kit/centrifuge.") / 100
        
        st.sidebar.divider()
        st.sidebar.header("🎯 Target Dose Finder")
        target_goal = st.sidebar.number_input("Desired Platelet Dose (Billions)", value=5.0, step=0.5)

        # --- STEP 1: PATIENT BASELINE ---
        st.subheader("Step 1: Patient Baseline")
        base_options = {
            "Low (150M/ml)": 150,
            "Medium (300M/ml)": 300,
            "High (450M/ml)": 450,
            "Enter Custom Blood Test": 0
        }
        base_choice = st.selectbox("Select Baseline Type", list(base_options.keys()))

        if base_choice == "Enter Custom Blood Test":
            base_count = st.number_input("← Enter Custom Amount (Millions/ml)", value=200)
        else:
            base_count = base_options[base_choice]

        # --- STEP 2: ANATOMIC SITE ---
        st.subheader("Step 2: Anatomic Site & Harvest")
        proc_lib = {
            "Finger / Small Joint (1ml)": 1.0,
            "Ankle / Wrist (2ml)": 2.0,
            "Elbow / Tendon (3ml)": 3.0,
            "Knee / Shoulder (5ml)": 5.0,
            "Hip / Large Muscle (10ml)": 10.0,
            "Custom Manual Entry": 0.0
        }
        proc_choice = st.selectbox("Select Injection Site", list(proc_lib.keys()))

        if proc_choice == "Custom Manual Entry":
            harvest_vol = st.number_input("← Enter Custom Injection Volume (ml)", value=5.0)
        else:
            harvest_vol = proc_lib[proc_choice]

        # LOGIC: Gradient Recovery based on Harvest Volume
        if harvest_vol <= 1.0: grad_rec = 0.70
        elif harvest_vol <= 3.0: grad_rec = 0.85
        elif harvest_vol <= 5.0: grad_rec = 0.92
        else: grad_rec = 0.98

        combined_yield = sys_eff * grad_rec

        # --- STEP 3: DRAW INPUT ---
        st.subheader("Step 3: Blood Draw Volume")
        draw_vol = st.slider("Total Whole Blood Draw (ml)", 10, 120, 60)

        # --- MATH ENGINE ---
        # Total Dose = (Draw * (Base/1000)) * Combined Yield
        total_dose = (draw_vol * (base_count / 1000)) * combined_yield
        concentration = total_dose / harvest_vol
        fold = concentration / (base_count / 1000)
        req_draw = (target_goal * 1000) / (base_count * combined_yield)

        # --- RESULTS DISPLAY ---
        st.divider()
        res1, res2, res3 = st.columns(3)
        
        with res1:
            st.metric("TOTAL DOSE", f"{total_dose:.2f} B", delta="Billions")
        with res2:
            st.metric("POTENCY", f"{fold:.1f}x", delta="Baseline")
        with res3:
            st.metric("COMBINED YIELD", f"{combined_yield*100:.0f}%", delta="Efficiency")

        # --- TARGET FINDER OUTPUT ---
        st.success(f"**PRESCRIPTION DRAW:** To deliver {target_goal} Billion platelets into this space, you must draw **{req_draw:.1f} ml** of whole blood.")

        # --- REFERENCE TABLE ---
        with st.expander("📊 Compare Different Draw Volumes"):
            ref_vols = [10, 20, 30, 60, 100, 120]
            ref_data = []
            for v in ref_vols:
                d = (v * (base_count / 1000)) * combined_yield
                c = d / harvest_vol
                f = c / (base_count / 1000)
                ref_data.append([v, f"{d:.2f} B", f"{c:.2f} B/ml", f"{f:.1f}x"])
            
            df = pd.DataFrame(ref_data, columns=["Draw Vol (ml)", "Total Dose", "Conc.", "Fold"])
            st.table(df)
            
    else:
        st.warning("Please review and acknowledge the Clinical Disclaimer to proceed.")
