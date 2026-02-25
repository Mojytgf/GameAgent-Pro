from general_agent import general_agent
from game_agent import game_agent
from utils import is_game_request
from router_agent import route_query
from dataset_agent import dataset_agent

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

        # Utilisation du router
        route = route_query(user_input)

        if route == "recommendation":
            response = game_agent(user_input)
        elif route == "dataset":
            response = dataset_agent(user_input)
        else:
            response = general_agent(user_input)

        print("\n" + "="*50)
        print(response)
        print("="*50 + "\n")

        
if __name__ == "__main__":
    chat()