from src.assistant import CustomerSupportAssistant

assistant = CustomerSupportAssistant()

question = "How long does a refund take?"

print("\nCustomer Question:")
print(question)

result = assistant.generate_answer(question)

print("\nAI Response:")
print(result["answer"])

print("\nRetrieved Sources:")

for source in result["sources"]:
    print(source["source"], source["chunk_id"])