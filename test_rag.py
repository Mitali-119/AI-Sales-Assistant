from rag import get_answer

print("\nTest 1: Pricing")
print(get_answer("What is Pro plan price?"))

print("\nTest 2: Policy")
print(get_answer("Do you give refunds?"))

print("\nTest 3: Unknown question")
print(get_answer("Do you support TikTok automation?"))