
from src.assistant import CustomerSupportAssistant

assistant = CustomerSupportAssistant()

message = "My product arrived damaged and I am very angry. I want to speak to a human."

result = assistant.generate_answer(message)

print("\nCHATBOT RESPONSE:")
print(result["answer"])

print("\nCUSTOMER ANALYSIS:")
print("Intent:", result["intent"])
print("Sentiment:", result["sentiment"])
print("Escalation:", result["escalation"])
print("Ticket ID:", result["ticket_id"])

print("\nRETRIEVED SOURCES:")
for source in result["sources"]:
    print("-", source["source"])