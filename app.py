#!/usr/bin/env python3
"""
Conversational AI Agent - Entry Point

This is the main entry point for the conversational AI agent application.
It initializes the agent and handles user interactions.

Requirements: Python 3.9+
"""

import sys
from agent import process_message


def main():
    """
    Main function to run the conversational AI agent.
    
    Returns:
        None
    """
    print("=== AI Sales Assistant ===")
    print("Welcome! I can answer sales questions, recommend services, qualify leads, and capture follow-up details.")
    print("Type 'exit' or 'quit' to end the conversation.\n")
    
    # Initialize empty state for conversation memory
    state = {}
    
    try:
        # Main conversation loop
        while True:
            # Get user input
            user_input = input("You: ").strip()
            
            # Check for exit commands
            if user_input.lower() in ['exit', 'quit', 'bye', 'goodbye']:
                print("\nAgent: Thank you for chatting with me! Have a great day!")
                break
            
            # Skip empty input
            if not user_input:
                print("Agent: I didn't catch that. Could you please say something?")
                continue
            
            try:
                # Process message through agent
                response, state = process_message(user_input, state)
                
                # Print agent response
                print(f"Agent: {response}")
                
            except Exception as e:
                print(f"Agent: I encountered an error processing your message. Please try again.")
                print(f"Debug: {e}")
                continue
    
    except KeyboardInterrupt:
        print("\n\nAgent: Conversation interrupted. Goodbye!")
    
    except Exception as e:
        print(f"\nAgent: An unexpected error occurred: {e}")
        sys.exit(1)


def run_interactive_mode():
    """
    Run the agent in interactive mode with additional features.
    
    Returns:
        None
    """
    print("=== AI Sales Assistant - Interactive Mode ===")
    print("Commands:")
    print("  'help' - Show available commands")
    print("  'state' - Show current conversation state")
    print("  'clear' - Reset conversation state")
    print("  'exit' - End conversation\n")
    
    # Initialize empty state
    state = {}
    
    while True:
        user_input = input("You: ").strip()
        
        # Handle special commands
        if user_input.lower() == 'help':
            print("\nAgent: Available commands:")
            print("  help - Show this help message")
            print("  state - Show current conversation state")
            print("  clear - Reset conversation state")
            print("  exit - End conversation")
            print("\nYou can also ask me about services, pricing, AI bots, sales workflows, hackathon details, or how to get started!")
            continue
        
        elif user_input.lower() == 'state':
            print(f"\nAgent: Current conversation state:")
            for key, value in state.items():
                print(f"  {key}: {value}")
            print()
            continue
        
        elif user_input.lower() == 'clear':
            state = {}
            print("\nAgent: Conversation state has been reset. How can I help you?\n")
            continue
        
        elif user_input.lower() in ['exit', 'quit', 'bye', 'goodbye']:
            print("\nAgent: Thank you for chatting with me! Have a great day!")
            break
        
        elif not user_input:
            print("Agent: I didn't catch that. Could you please say something?")
            continue
        
        # Process normal message
        try:
            response, state = process_message(user_input, state)
            print(f"Agent: {response}")
        except Exception as e:
            print(f"Agent: I encountered an error. Please try again.")
            print(f"Debug: {e}")


if __name__ == "__main__":
    # Check command line arguments
    if len(sys.argv) > 1 and sys.argv[1] == '--interactive':
        run_interactive_mode()
    else:
        main()
