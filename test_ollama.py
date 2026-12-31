from langchain_ollama import ChatOllama

llm = ChatOllama(
    model="llama3.2",
    temperature=0
)

response = llm.invoke(
    "Explain what a resume parser does in three sentences."
)

print("\nOllama connection successful!")
print("\nAI Response:")
print(response.content)