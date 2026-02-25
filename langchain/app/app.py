import streamlit as st
from router_agent import route_query
from general_agent import general_agent
from game_agent import game_agent
from dataset_agent import dataset_agent

st.set_page_config(
    page_title="🎮 GameAgent",
    page_icon="🎮",
    layout="wide"
)

st.title("🎮 GameAgent - Multi-Agent System")

query = st.text_area("Entrez votre question :", height=120)

if st.button("Envoyer"):

    if not query.strip():
        st.warning("Veuillez entrer une question.")
    else:
        with st.spinner("Analyse en cours..."):

            route = route_query(query)

            if route == "recommendation":
                response = game_agent(query)

            elif route == "dataset":
                response = dataset_agent(query)

            else:
                response = general_agent(query)

        st.success(response)