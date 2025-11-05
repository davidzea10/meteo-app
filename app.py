import streamlit as st
import requests
from openai import OpenAI
from dotenv import load_dotenv
import os

# Charger variables d'environnement
load_dotenv()

# --- 🔑 Clés API ---
WEATHER_API_KEY = os.getenv("WEATHER_API_KEY", "4cc73e80b917411287e140435253110")
OPENAI_API_KEY = os.getenv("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")

client = OpenAI(api_key=OPENAI_API_KEY)

# --- 🌦️ Fonction pour obtenir la météo ---
def get_weather(city):
    try:
        url = f"http://api.weatherapi.com/v1/current.json?key={WEATHER_API_KEY}&q={city}&lang=fr"
        response = requests.get(url)
        if response.status_code != 200:
            return None
        data = response.json()
        temp = data["current"]["temp_c"]
        condition = data["current"]["condition"]["text"]
        return f"À {city}, il fait {temp}°C et le ciel est {condition.lower()}."
    except Exception as e:
        print("Erreur météo :", e)
        return None

# --- 💬 ChatGPT : compréhension + réponse ---
def chat_with_openai(prompt):
    try:
        completion = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": (
                    "Tu es un assistant météo amical. "
                    "Si l'utilisateur demande la météo d'une ville, "
                    "réponds avec 'WEATHER:<ville>' pour indiquer la ville concernée."
                )},
                {"role": "user", "content": prompt}
            ]
        )
        return completion.choices[0].message.content.strip()
    except Exception as e:
        print("Erreur OpenAI :", e)
        return "Je n’ai pas pu répondre pour le moment."

# --- 🧠 Application Streamlit ---
st.set_page_config(page_title="Assistant Météo IA", page_icon="🌤", layout="centered")

st.title("🌤 Assistant Météo Intelligent")
st.write("Discutez avec l'IA et obtenez la météo de n'importe quelle ville !")

# Historique des messages
if "messages" not in st.session_state:
    st.session_state.messages = []

# Affichage des messages
for msg in st.session_state.messages:
    st.chat_message(msg["role"]).markdown(msg["content"])

# Zone d’entrée utilisateur
if prompt := st.chat_input("Écrivez votre message ici..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    st.chat_message("user").markdown(prompt)

    ai_reply = chat_with_openai(prompt)

    if ai_reply.startswith("WEATHER:"):
        city = ai_reply.split(":", 1)[1].strip()
        weather_text = get_weather(city)
        if weather_text:
            reformulated = chat_with_openai(f"Reformule joliment cette phrase météo : {weather_text}")
            ai_reply = reformulated
        else:
            ai_reply = f"Je ne trouve pas la météo pour {city}."

    st.session_state.messages.append({"role": "assistant", "content": ai_reply})
    st.chat_message("assistant").markdown(ai_reply)
