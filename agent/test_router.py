from router import route_question

questions = [
    "Can I return an unopened beverage?",
    "How many orders were made?",
    "Tell me about product returns",
    "What is the total sales value?",
    "Explain company benefits"
]

for q in questions:
    result = route_question(q)
    print(f"Question: {q}")
    print(f"Routed to: {result}")
    print("-" * 40)
