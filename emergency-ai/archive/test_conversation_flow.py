import sys
sys.path.insert(0, 'emergency-ai')

from interactive_main import EmergencyOperator

print("=== TESTING CONVERSATION FLOW ===\n")

operator = EmergencyOperator()

# Simulate conversation
messages = [
    "fire agidichu kitchen la",
    "anna nagar"
]

for msg in messages:
    print(f"Caller: {msg}")
    response = operator.process_input(msg)
    print(f"Operator: {response}\n")
    
    if operator.conversation_ended:
        print("✅ Conversation ended properly after dispatch")
        break

print("\n=== TEST COMPLETE ===")
