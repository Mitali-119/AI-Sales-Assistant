from rag import get_answer
from intent import classify_intent

# Mock API
def mock_lead_capture(name, email, platform):
    print(f"\n Lead captured: {name}, {email}, {platform}\n")


def run_agent():
    print("AI Sales Assistant Started (type 'exit' to quit)\n")

    lead_data = {"name": None, "email": None, "platform": None}
    collecting = False
    step = 0   # IMPORTANT: track progress

    while True:
        user_input = input("User: ").strip()

        if user_input.lower() == "exit":
            break

        #  STEP 1: LEAD COLLECTION HAS TOP PRIORITY
        if collecting:

            if step == 0:
                lead_data["name"] = user_input
                step = 1
                print("Agent: Please provide your email.")
                continue

            elif step == 1:
                lead_data["email"] = user_input
                step = 2
                print("Agent: Which service or solution are you interested in?")
                continue

            elif step == 2:
                lead_data["platform"] = user_input

                mock_lead_capture(
                    lead_data["name"],
                    lead_data["email"],
                    lead_data["platform"]
                )

                # reset
                collecting = False
                step = 0
                lead_data = {"name": None, "email": None, "platform": None}
                continue

        # STEP 2: NORMAL INTENT FLOW
        intent = classify_intent(user_input)

        if intent == "greeting":
            print("Agent: Hello! How can I help you today?")

        elif intent == "product_query":
            answer = get_answer(user_input)
            print("Agent:", answer)

        elif intent == "high_intent":
            collecting = True
            step = 0
            print("Agent: Great! Can I have your name?")

        else:
            print("Agent: I didn’t understand.")

if __name__ == "__main__":
    run_agent()
