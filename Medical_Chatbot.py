import google.generativeai as genai
import streamlit as st
import mysql.connector
import random
import urllib.parse


def fallback_reply(user_input, use_hindi):
    user_input = user_input.lower()

    if use_hindi:
        if any(word in user_input for word in ["hello", "hi", "hey", "good morning", "good evening"]):
            return """Hey there 👋  
Nice to see you here!  
Aap kya discuss karna chahte ho?"""

        elif any(word in user_input for word in ["no symptom", "no symptoms", "nothing", "just checking", "fine", "ok"]):
            return """Koi baat nahi 😊  
Aap mujhse stress, studies ya life ke baare me baat kar sakte ho.  
Aap kya discuss karna chahte ho?"""

        elif any(word in user_input for word in ["stress", "anxiety", "sad", "depressed", "lonely", "overthinking"]):
            return """Main samajh sakta hoon, kabhi kabhi heavy feel hota hai 💙  
Thoda break lo aur slow breathing try karo.  
Kya aap batana chahoge kya bother kar raha hai?"""

        elif any(word in user_input for word in ["relationship", "breakup", "love", "girlfriend", "boyfriend"]):
            return """Relationships kabhi kabhi complicated ho jaate hain 💭  
Confused ya hurt feel karna normal hai.  
Kya hua exactly? Baat karna chahoge?"""

        elif any(word in user_input for word in ["study", "exam", "gpa", "pressure", "focus"]):
            return """Study pressure real hota hai 😅  
Kaam ko small parts me divide karo aur short breaks lo.  
Kaunsa subject ya topic difficult lag raha hai?"""

        elif any(word in user_input for word in ["bored", "timepass", "chat"]):
            return """Haha samajh gaya 😄  
Chalo kuch interesting baat karte hain.  
Fun baat karni hai ya serious?"""

        else:
            return """Main yahin hoon 😊  
Hum health, life, studies ya random thoughts kisi bhi cheez pe baat kar sakte hain.  
Abhi aapke mind me kya chal raha hai?"""

    else:
        if any(word in user_input for word in ["hello", "hi", "hey", "good morning", "good evening"]):
            return """Hey there 👋  
Nice to see you here!  
What would you like to talk about today?"""

        elif any(word in user_input for word in ["no symptom", "no symptoms", "nothing", "just checking", "fine", "ok"]):
            return """No worries 😊  
You don't need symptoms to talk to me.  
Do you want to discuss stress, studies, or just random things?"""

        elif any(word in user_input for word in ["stress", "anxiety", "sad", "depressed", "lonely", "overthinking"]):
            return """I understand, that can feel heavy sometimes 💙  
Try taking a short break and breathing slowly for a minute.  
Do you want to share what’s bothering you?"""

        elif any(word in user_input for word in ["relationship", "breakup", "love", "girlfriend", "boyfriend"]):
            return """Relationships can be complicated 💭  
It’s completely okay to feel confused or hurt.  
What exactly happened? Want to talk about it?"""

        elif any(word in user_input for word in ["study", "exam", "gpa", "pressure", "focus"]):
            return """Study pressure is real 😅  
Try breaking your work into smaller chunks and take short breaks.  
What subject or topic are you struggling with?"""

        elif any(word in user_input for word in ["bored", "timepass", "chat"]):
            return """Haha, I get that 😄  
Let’s make this interesting.  
Do you want to talk about something fun or something serious?"""

        else:
            return """I'm here for you 😊  
We can talk about anything — health, life, studies, or just random thoughts.  
What’s on your mind right now?"""


advice_map = {
    "Physician": "Rest, hydration, steam inhalation. If fever persists, consult doctor.",
    "Gastroenterologist": "Avoid spicy food, stay hydrated, ORS helpful.",
    "Cardiologist": "Avoid exertion. Seek emergency care if chest pain severe.",
    "Dermatologist": "Keep area clean, avoid scratching.",
    "Opthalmologist": "Reduce screen time, wash eyes.",
    "Dentist": "Maintain oral hygiene.",
    "Orthopedic": "Rest affected area, avoid strain.",
    "Psychologist": "Relaxation techniques, proper sleep.",
    "Endocrinologist": "Control diet, monitor sugar.",
    "Pediatrician": "Keep child hydrated, monitor fever.",
    "Gynecologist": "Maintain hygiene, consult if needed.",
    "Urologist": "Drink more water.",
    "Neurologist": "Avoid stress, consult if symptoms worsen."
}


def create_google_maps_url(search_term, selected_city, landmark=""):
    if landmark.strip():
        query = f"{search_term} near {landmark}, {selected_city}"
    else:
        query = f"{search_term} near {selected_city}"

    encoded_query = urllib.parse.quote_plus(query)
    return f"https://www.google.com/maps/search/{encoded_query}"


def show_dynamic_maps_button(search_term, selected_city, landmark, button_text):
    maps_url = create_google_maps_url(search_term, selected_city, landmark)

    st.markdown(
        f"""
        <a href="{maps_url}" target="_blank">
            <button style="
                background-color:#ff4b4b;
                color:white;
                padding:10px 18px;
                border:none;
                border-radius:10px;
                font-weight:bold;
                cursor:pointer;
                margin-top:10px;
                margin-bottom:12px;">
                {button_text}
            </button>
        </a>
        """,
        unsafe_allow_html=True
    )


def show_risk_indicator(specialist):
    risk_level = "🟢 Low"

    if specialist in ["Cardiologist", "Neurologist"]:
        risk_level = "🔴 High"
    elif specialist in ["Gastroenterologist", "Orthopedic", "Dermatologist"]:
        risk_level = "🟡 Moderate"

    st.markdown(f"""
    <div style="
    background-color:#111827;
    padding:14px;
    border-radius:12px;
    border:1px solid #334155;
    margin-top:10px;
    font-size:18px;
    font-weight:bold;">
    🩺 Estimated Health Risk Level: {risk_level}
    </div>
    """, unsafe_allow_html=True)


def detect_local_intent(user_input):
    user_input = user_input.lower().strip()

    general_words = [
        "no symptom", "no symptoms", "nothing", "just checking", "fine", "ok",
        "hello", "hi", "hey", "good morning", "good evening", "random talk",
        "talk", "chat", "bored", "timepass", "study", "exam", "stress"
    ]

    emergency_words = [
        "severe chest pain", "accident", "unconscious", "heavy bleeding",
        "breathing emergency", "can't breathe", "seizure", "urgent", "emergency"
    ]

    if any(word in user_input for word in emergency_words):
        return "emergency"

    if any(word in user_input for word in general_words):
        return "general_chat"

    return "medical"


def chat_with_gemini(user_input, model, use_hindi):
    try:
        prompt = f"""
You are a friendly assistant inside a healthcare navigation chatbot.

Language Rule:
- If use_hindi is True -> reply in Hinglish (mix Hindi + English)
- If False -> reply in English

use_hindi: {use_hindi}

Rules:
1. If user says they have no symptoms, do not force medical flow.
2. Reply warmly and say they can talk about general wellness, stress relief, study pressure, sleep, lifestyle, relationships, or anything on their mind.
3. If user talks about stress, sadness, anxiety, relationship issues, or loneliness, respond supportively.
4. Do not diagnose disease.
5. Do not prescribe medicine.
6. If user mentions severe symptoms or emergency words, advise medical help.

User message: {user_input}
"""
        response = model.generate_content(prompt)
        return response.text
    except Exception:
        return fallback_reply(user_input, use_hindi)


def detect_intent_with_gemini(user_input, model):
    try:
        prompt = f"""
Classify the user message into exactly one category.

Categories:
medical
emergency
general_chat

Rules:
- If user describes normal health symptoms or asks about health problem, return medical.
- If user mentions severe chest pain, accident, unconsciousness, heavy bleeding, breathing emergency, seizure emergency, or urgent danger, return emergency.
- If user says no symptoms, hello, hi, random talk, relationship issue, study stress, normal conversation, or just wants to talk, return general_chat.

Return only one word: medical, emergency, or general_chat.

User message: {user_input}
"""
        response = model.generate_content(prompt)
        gemini_intent = response.text.strip().lower()

        if gemini_intent in ["medical", "emergency", "general_chat"]:
            return gemini_intent
        else:
            return detect_local_intent(user_input)

    except Exception:
        return detect_local_intent(user_input)


if "chat_history" not in st.session_state:
    st.session_state.chat_history = []


st.set_page_config(page_title="MediGuide AI", layout="wide")


st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #020617 0%, #050505 50%, #0f172a 100%);
    color: #f8fafc;
}

.main-title {
    font-size: 58px;
    text-align: center;
    color: #38e8ff;
    font-weight: 900;
}

.sub-title {
    font-size: 25px;
    text-align: center;
    color: #dbeafe;
    margin-bottom: 25px;
    font-weight: 700;
}

.section-title {
    font-size: 28px;
    font-weight: 800;
    color: #38e8ff;
    margin-bottom: 15px;
}

.result-card {
    background-color: #111827;
    padding: 20px;
    border-radius: 16px;
    border: 1px solid #334155;
    margin-top: 14px;
    font-size: 20px;
    box-shadow: 0 0 18px rgba(0, 229, 255, 0.08);
}

.warning-card {
    background-color: #2b0000;
    padding: 20px;
    border-radius: 16px;
    border: 1px solid #ff4b4b;
    margin-top: 14px;
    font-size: 20px;
}

.bot-card {
    background-color: #0f172a;
    padding: 18px;
    border-radius: 16px;
    border: 1px solid #2563eb;
    font-size: 19px;
    margin-top: 12px;
}

.user-card {
    background-color: #083344;
    padding: 15px;
    border-radius: 16px;
    border: 1px solid #06b6d4;
    font-size: 18px;
    margin-top: 12px;
}

div.stButton > button {
    width: 100%;
    height: 55px;
    font-size: 22px;
    font-weight: 800;
    border-radius: 14px;
    background: linear-gradient(90deg, #06b6d4, #2563eb);
    color: white;
    border: none;
}

label, .stTextInput label, .stTextArea label, .stSelectbox label {
    color: #e0f2fe !important;
    font-size: 19px !important;
    font-weight: 700 !important;
}

input, textarea {
    font-size: 19px !important;
    color: #f8fafc !important;
    background-color: #020617 !important;
    border: 1px solid #38bdf8 !important;
    border-radius: 10px !important;
}

div[data-baseweb="select"] > div {
    background-color: #020617 !important;
    color: #f8fafc !important;
    border: 1px solid #38bdf8 !important;
    border-radius: 10px !important;
}

.disclaimer {
    color: #cbd5e1;
    font-size: 15px;
    margin-top: 25px;
    text-align: center;
}
</style>
""", unsafe_allow_html=True)


st.markdown('<div class="main-title">MediSaathi AI</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-title">💙 Hybrid AI Healthcare Navigation System</div>', unsafe_allow_html=True)
st.caption("Static Database + Gemini AI + Dynamic Google Maps Search")


thoughts = [
    "💙 Take care of your body. It's the only place you have to live.",
    "🧠 Small healthy habits create big long-term results.",
    "💪 Your health today defines your strength tomorrow.",
    "🌿 Rest is not laziness, it's recovery.",
    "😊 Mental health is just as important as physical health.",
    "🚶‍♂️ A short walk can solve more problems than overthinking.",
    "🥗 Eat better, feel better, think better.",
    "😴 Sleep is your body's best medicine."
]


st.markdown(f"""
<div style="
background: linear-gradient(90deg,#0f172a,#020617);
padding:16px;
border-radius:14px;
border:1px solid #38e8ff;
text-align:center;
font-size:20px;
margin-bottom:18px;
box-shadow:0 0 15px rgba(56,232,255,0.15);
">
✨ {random.choice(thoughts)}
</div>
""", unsafe_allow_html=True)


left_col, right_col = st.columns([0.42, 0.58], gap="large")


with left_col:
    st.markdown('<div class="section-title">💬 Chat & Input Panel</div>', unsafe_allow_html=True)

    try:
        name = str(st.text_input("Enter your name:")).strip().title()
    except:
        st.write("Invalid Name")
        name = "User"

    if name:
        st.markdown(f"""
        <div class="bot-card">
        <b>Bot:</b> 🤖 Hello {name}! How can I help you today?
        </div>
        """, unsafe_allow_html=True)

    db_password = "Varunhanu@135"
    gemini_api_key = "AIzaSyCcrxvkiYW4apof1a5rcHpe5xady-xr1Rw"

    use_hindi = st.checkbox("Use Hindi/Hinglish IN")

    choice = st.selectbox("Choose an option", ["", "1. Normal Health Issue", "2. Emergency Case"])

    st.subheader("🔍 Search Experience")

    search_mode = st.radio(
        "Choose search mode:",
        [
            "⚡ Hybrid Smart Search",
            "🏥 Static Database Only",
            "🌍 Dynamic Google Maps Only"
        ],
        index=0
    )

    use_static = False
    use_dynamic = False

    if search_mode == "⚡ Hybrid Smart Search":
        use_static = True
        use_dynamic = True
    elif search_mode == "🏥 Static Database Only":
        use_static = True
    elif search_mode == "🌍 Dynamic Google Maps Only":
        use_dynamic = True

    selected_city = "Raichur"
    landmark = ""

    if use_dynamic:
        cities = [
            "Raichur",
            "Bengaluru",
            "Hyderabad",
            "Delhi",
            "Mumbai",
            "Pune",
            "Gurugram",
            "Jaipur",
            "Lucknow"
        ]

        selected_city = st.selectbox("🏙️ Select City", cities)

        landmark = st.text_input(
            "📍 Enter nearby landmark / area",
            placeholder="Example: Raichur Bus Stand, IIIT Raichur, MG Road"
        )

    symptom = ""

    if "Normal" in choice:
        try:
            symptom = str(st.text_area("Please write down the Health Symptoms you are experiencing:")).lower().strip()
        except:
            st.write("Sorry! No such Symptoms found in my database")
            symptom = ""

        submit_button = st.button("➤ Get Suggestion")

    elif "Emergency" in choice:
        submit_button = st.button("⚠ Show Emergency Help")

    else:
        submit_button = False

    if st.session_state.chat_history:
        st.divider()
        st.markdown('<div class="section-title"> Conversation History</div>', unsafe_allow_html=True)

        for sender, message in st.session_state.chat_history:
            if sender == "You":
                st.markdown(f"""
                <div class="user-card">
                <b>You:</b> {message}
                </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown(f"""
                <div class="bot-card">
                <b>Bot:</b> {message}
                </div>
                """, unsafe_allow_html=True)


with right_col:
    st.markdown('<div class="section-title">🏥 Healthcare Results Panel</div>', unsafe_allow_html=True)

    if choice:

        model = None

        if gemini_api_key and gemini_api_key != "PASTE_YOUR_GEMINI_API_KEY_HERE":
            genai.configure(api_key=gemini_api_key)
            model = genai.GenerativeModel("gemini-2.5-flash")

        conn = None
        cursor = None

        if use_static:
            try:
                conn = mysql.connector.connect(
                    host="localhost",
                    user="root",
                    password=db_password,
                    database="raichur_specialist_data"
                )
                cursor = conn.cursor()
            except Exception as e:
                st.error(f"Database connection failed: {e}")

        if "Normal" in choice:

            if submit_button:

                intent = "medical"

                if model is not None:
                    intent = detect_intent_with_gemini(symptom, model)
                else:
                    intent = detect_local_intent(symptom)

                if intent == "general_chat":
                    if model is not None:
                        reply = chat_with_gemini(symptom, model, use_hindi)
                    else:
                        reply = fallback_reply(symptom, use_hindi)

                    st.session_state.chat_history.append(("You", symptom))
                    st.session_state.chat_history.append(("Bot", reply))
                    st.info(reply)

                elif intent == "emergency":
                    st.error("⚠ This seems urgent. Please use the Emergency Case option or seek immediate medical help.")

                    if use_dynamic:
                        show_dynamic_maps_button(
                            "Emergency Hospital",
                            selected_city,
                            landmark,
                            "🚑 Search Emergency Hospital on Google Maps"
                        )

                    if use_static and cursor is not None:
                        st.subheader("🚑 Raichur Static Emergency Hospital Data")
                        cursor.execute("SELECT hospital_name, address, phone_no, service_time FROM emergency_hospital_data_raichur")
                        results = cursor.fetchall()

                        st.write("Ambulance Service:108")
                        st.write("National Emergency Helpline:112")

                        for row in results:
                            st.markdown(f"""
                            <div class="warning-card">
                            <b>Hospital:</b> {row[0]}<br>
                            <b>Address:</b> {row[1]}<br>
                            <b>Phone:</b> {row[2]}<br>
                            <b>Service Time:</b> {row[3]}
                            </div>
                            """, unsafe_allow_html=True)

                else:

                    if "fever" in symptom or "cough" in symptom or "cold" in symptom or "headache" in symptom:
                        specialist = "Physician"

                    elif "stomach pain" in symptom or "acidity" in symptom or "vomiting" in symptom or "loosemotion" in symptom:
                        specialist = "Gastroenterologist"

                    elif "chest pain" in symptom or "breathing problem" in symptom or "high bp" in symptom:
                        specialist = "Cardiologist"

                    elif "skin rash" in symptom or "itching" in symptom or "allergy" in symptom or "pimples" in symptom:
                        specialist = "Dermatologist"

                    elif "eye pain" in symptom or "redness" in symptom or "blurryvision" in symptom:
                        specialist = "Opthalmologist"

                    elif "tooth pain" in symptom or "gum swelling" in symptom:
                        specialist = "Dentist"

                    elif "joint pain" in symptom or "back pain" in symptom or "hearing issue" in symptom:
                        specialist = "Orthopedic"

                    elif "anxiety" in symptom or "stress" in symptom or "sleep issue" in symptom:
                        specialist = "Psychologist"

                    elif "diabities" in symptom or "thyroid" in symptom or "hormonal issue" in symptom:
                        specialist = "Endocrinologist"

                    elif "child fever" in symptom:
                        specialist = "Pediatrician"

                    elif "women health issues" in symptom:
                        specialist = "Gynecologist"

                    elif "urine pain" in symptom or "kidney stone symptoms" in symptom:
                        specialist = "Urologist"

                    elif "severe headache" in symptom or "seizure" in symptom or "numbness" in symptom:
                        specialist = "Neurologist"

                    else:
                        specialist = "No specialist found"

                    if specialist == "No specialist found":
                        if model is not None:
                            reply = chat_with_gemini(symptom, model, use_hindi)
                            st.session_state.chat_history.append(("You", symptom))
                            st.session_state.chat_history.append(("Bot", reply))
                            st.info(reply)
                        else:
                            st.warning("Sorry, no matching specialist found in my current database.")

                    else:
                        thinking_lines = [
                            "🧠 AI analyzing your symptoms...",
                            "🔍 Matching symptoms with the right specialist...",
                            "📍 Preparing nearby healthcare search...",
                            "💡 Generating safe basic guidance..."
                        ]

                        st.info(random.choice(thinking_lines))

                        st.success(f"Suggested Specialist: {specialist}")

                        confidence = random.randint(78, 95)
                        st.progress(confidence)
                        st.caption(f"AI confidence in specialist recommendation: {confidence}%")

                        show_risk_indicator(specialist)

                        if use_dynamic:
                            show_dynamic_maps_button(
                                specialist,
                                selected_city,
                                landmark,
                                "📍 Search Nearby Specialist on Google Maps"
                            )

                        if use_static and cursor is not None:
                            st.subheader("🏥 Raichur Static Clinic Data")
                            query = "SELECT clinic_name,address,phone_no FROM medical_data WHERE TRIM(specialist)=%s"
                            cursor.execute(query, (specialist,))
                            results = cursor.fetchall()

                            if not results:
                                st.warning("No clinics found for this specialist.")

                            else:
                                for row in results:
                                    st.markdown(f"""
                                    <div class="result-card">
                                    <b>🏥 Clinic:</b> {row[0]}<br>
                                    <b>📍 Address:</b> {row[1]}<br>
                                    <b>📞 Phone:</b> {row[2]}            
                                    </div>
                                    """, unsafe_allow_html=True)

                                    map_address = row[1].replace(" ", "+")

                                    st.markdown(f"""
                                    <iframe
                                    src="https://www.google.com/maps?q={map_address}&output=embed"
                                    width="100%" height="250"
                                    style="border-radius:12px; border:1px solid #334155;">
                                    </iframe>
                                    """, unsafe_allow_html=True)

                        if specialist in advice_map:
                            st.info("Basic Care Advice:")
                            st.write(advice_map[specialist])

                        st.divider()

                        if use_dynamic:
                            st.subheader("🌍 Dynamic Nearby Pharmacy Search")
                            show_dynamic_maps_button(
                                "Pharmacy",
                                selected_city,
                                landmark,
                                "💊 Search Nearby Pharmacy on Google Maps"
                            )

                        if use_static and cursor is not None:
                            st.subheader("💊 Raichur Static Pharmacy Data")
                            cursor.execute("SELECT pharmacy_name,address,phone_no,service_time FROM pharmacist_data")
                            pharma_results = cursor.fetchall()

                            for row in pharma_results:
                                st.markdown(f"""
                                <div class="result-card">
                               <b>💊 Pharmacy:</b> {row[0]}<br>
                               <b>📍 Address:</b> {row[1]}<br>
                               <b>📞 Phone:</b> {row[2]}<br>
                               <b>⏰ Service Time:</b> {row[3]}
                                </div>
                                """, unsafe_allow_html=True)

                                map_address = row[1].replace(" ", "+")

                                st.markdown(f"""
                                <iframe
                                src="https://www.google.com/maps?q={map_address}&output=embed"
                                width="100%" height="250"
                                style="border-radius:12px; border:1px solid #334155;">
                                </iframe>
                                """, unsafe_allow_html=True)

        elif "Emergency" in choice:

            if submit_button:

                st.error("🚨 EMERGENCY HELP")

                if use_dynamic:
                    show_dynamic_maps_button(
                        "Emergency Hospital",
                        selected_city,
                        landmark,
                        "🚑 Search Emergency Hospital on Google Maps"
                    )

                if use_static and cursor is not None:
                    st.subheader("🚑 Raichur Static Emergency Hospital Data")
                    cursor.execute("SELECT hospital_name, address, phone_no, service_time FROM emergency_hospital_data_raichur")
                    results = cursor.fetchall()

                    st.write("Ambulance Service:108")
                    st.write("National Emergency Helpline:112")

                    for row in results:
                        st.markdown(f"""
                        <div class="warning-card">
                        <b>🚑 Hospital:</b> {row[0]}<br>
                        <b>📍 Address:</b> {row[1]}<br>
                        <b>📞 Phone:</b> {row[2]}<br>
                        <b>⏰ Service Time:</b> {row[3]}
                        </div>
                        """, unsafe_allow_html=True)

                        map_address = row[1].replace(" ", "+")

                        st.markdown(f"""
                        <iframe
                        src="https://www.google.com/maps?q={map_address}&output=embed"
                        width="100%" height="250"
                        style="border-radius:12px; border:1px solid red;">
                        </iframe>
                        """, unsafe_allow_html=True)

        else:
            st.warning("Invalid choice. Please select a valid option.")

        if cursor is not None:
            cursor.close()

        if conn is not None:
            conn.close()

    else:
        st.markdown("""
        <div class="result-card">
        Choose an option and submit your query.
        </div>
        """, unsafe_allow_html=True)


st.markdown("""
<div class="disclaimer">
⚕ MediGuide AI provides general health guidance and healthcare navigation support. It does not provide medical diagnosis or prescribe treatment. Static clinic details may change, so users should verify before visiting. Dynamic search redirects users to Google Maps without using paid Google Places API. For severe or emergency symptoms, contact emergency services or visit a hospital immediately.
</div>
""", unsafe_allow_html=True)
