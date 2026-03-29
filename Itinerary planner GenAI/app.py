import streamlit as st
import os, json, re, dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage, SystemMessage
from prompt import build_system_prompt
import re, json, requests
dotenv.load_dotenv()

# ---- LLM ----
llm = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash",
    google_api_key=os.environ["GOOGLE_API_KEY"]
)

def format_itinerary(itinerary):
    output = f"##  {itinerary.get('city')} Travel Plan\n\n"
    output += f"🌤 Weather: {itinerary.get('weather')}\n\n"

    for day in itinerary.get("itinerary", []):
        output += f"###  {day.get('day')}\n"
        
        for act in day.get("activities", []):
            output += f"-  {act.get('time')} |  **{act.get('place')}**\n"
            output += f"  /n {act.get('description')}\n"
            output += f"  /n [View on Map]({act.get('maps_link')})\n\n"

    output += f"💡 Notes: {itinerary.get('notes')}\n"    
    return output


# ---- WEATHER FUNCTION ----
def fetch_weather(city):
    try:
        weather_key = os.getenv("WEATHER_API_KEY")
        url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={weather_key}&units=metric"
        response = requests.get(url)
        data = response.json()

        temp = data["main"]["temp"]
        desc = data["weather"][0]["description"]

        return f"{temp}°C with {desc}"
    except:
        return "Weather unavailable"


st.set_page_config(page_title="AI Travel Planner")
st.title("🌍 AI Travel Planner Chatbot")

# ---- SESSION STATE ----
if "messages" not in st.session_state:
    st.session_state.messages = []

if "itinerary" not in st.session_state:
    st.session_state.itinerary = None

if "city" not in st.session_state:
    st.session_state.city = None

if "interests" not in st.session_state:
    st.session_state.interests = None


# ---- DISPLAY CHAT ----
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])


# ---- FIRST STEP (CITY + INTERESTS) ----
if not st.session_state.city:
    city = st.text_input("Enter city")
    interests = st.text_input("Enter interests (comma-separated)")

    if st.button("Start Planning"):
        if city and interests:
            st.session_state.city = city
            st.session_state.interests = [i.strip() for i in interests.split(",")]

            weather = fetch_weather(city)

            state = {
                "city": city,
                "interests": st.session_state.interests,
                "weather": weather
            }

            messages = [
                build_system_prompt(state),
                HumanMessage(content="Generate itinerary.")
            ]

            response = llm.invoke(messages)

            itinerary_content = re.sub(
                r"^```json\s*|^```\s*|\s*```$", "",
                response.content.strip()
            )

            st.session_state.itinerary = json.loads(itinerary_content)

            formatted = format_itinerary(st.session_state.itinerary)
            bot_msg = formatted

            st.session_state.messages.append({"role": "assistant", "content": bot_msg})
            st.info(f"💡 {st.session_state.itinerary.get('notes')}")

            st.rerun()

        else:
            st.warning("Enter both fields")


# ---- CHAT LOOP ----
else:
    user_input = st.chat_input("Ask anything about your trip...")

    if user_input:
        # show user msg
        st.session_state.messages.append({"role": "user", "content": user_input})

        itinerary_context = json.dumps(st.session_state.itinerary, indent=2)

        # ---- HANDLE SPECIAL COMMANDS ----
        if "new trip" in user_input.lower():
            st.session_state.clear()
            st.rerun()

        elif match := re.search(r"\bplan (?:it )?for (\d+) days?", user_input.lower()):
            days = int(match.group(1))

            weather = fetch_weather(st.session_state.city)

            modified_prompt = SystemMessage(content=f"""
You are a travel assistant.
Create a {days}-day itinerary for {st.session_state.city}
based on: {', '.join(st.session_state.interests)}.

Return JSON format only.
""")

            response = llm.invoke([
                modified_prompt,
                HumanMessage(content="Generate itinerary")
            ])

            itinerary_content = re.sub(
                r"^```json\s*|^```\s*|\s*```$", "",
                response.content.strip()
            )

            st.session_state.itinerary = json.loads(itinerary_content)

            bot_reply = format_itinerary(st.session_state.itinerary)

        elif "itinerary" in user_input.lower():
            bot_reply = format_itinerary(st.session_state.itinerary)

        else:
            # ---- NORMAL CHAT ----
            response = llm.invoke([
                SystemMessage(content="""
You are a travel assistant.
Answer based on the user's itinerary and help improve it.
"""),
                HumanMessage(content=itinerary_context),
                HumanMessage(content=user_input)
            ])

            bot_reply = response.content

        # show bot msg
        st.session_state.messages.append({"role": "assistant", "content": bot_reply})
        st.rerun()