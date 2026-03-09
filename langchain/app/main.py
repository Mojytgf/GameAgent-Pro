from general_agent import general_agent
from game_agent import game_agent
from router_agent import route_query
from dataset_agent import dataset_agent
from sqlite_store import init_db, create_conversation, close_conversation, add_message

# Initialise une liste pour stocker l'historique
chat_history = []

def chat():
    init_db()
    conversation_id = create_conversation("cli")

    print("\n🎮 GameAgent")
    print("Tapez 'quit' pour quitter\n")

    while True:
        user_input = input("🎮 Vous : ").strip()

        if not user_input:
            continue

        if user_input.lower() in ["quit", "exit", "q"]:
            print("À bientôt ! 🎮")
            close_conversation(conversation_id)
            break

        # Ajoute l'entrée utilisateur à l'historique
        chat_history.append(("user", user_input))

        # Utilisation du router
        route = route_query(user_input)
        add_message(conversation_id, "user", user_input, route)

        if route == "recommendation":
            response = game_agent(user_input)
        elif route == "dataset":
            response = dataset_agent(user_input)
        else:
            # Passe l'historique à l'agent général
            response = general_agent(user_input, chat_history)

        # Ajoute la réponse de l'agent à l'historique
        chat_history.append(("assistant", response))
        add_message(conversation_id, "assistant", response, route)

        print("\n" + "="*50)
        print(response)
        print("="*50 + "\n")


        
if __name__ == "__main__":
    chat()