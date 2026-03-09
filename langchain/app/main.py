from general_agent import general_agent
from game_agent import game_agent
from utils import is_game_request
from router_agent import route_query
from dataset_agent import dataset_agent
from langchain_core.prompts import MessagesPlaceholder
from langchain_core.messages import AIMessage, HumanMessage

# Initialise une liste pour stocker l'historique
chat_history = []

def chat():
    print("\n🎮 GameAgent")
    print("Tapez 'quit' pour quitter\n")

    while True:
        user_input = input("🎮 Vous : ").strip()

        if not user_input:
            continue

        if user_input.lower() in ["quit", "exit", "q"]:
            print("À bientôt ! 🎮")
            break

        # Ajoute l'entrée utilisateur à l'historique
        chat_history.append(("user", user_input))

        # Utilisation du router
        route = route_query(user_input)

        if route == "recommendation":
            response = game_agent(user_input)
        elif route == "dataset":
            response = dataset_agent(user_input)
        else:
            # Passe l'historique à l'agent général
            response = general_agent(user_input, chat_history)

        # Ajoute la réponse de l'agent à l'historique
        chat_history.append(("assistant", response))

        print("\n" + "="*50)
        print(response)
        print("="*50 + "\n")


        
if __name__ == "__main__":
    chat()