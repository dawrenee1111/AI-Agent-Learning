import os
from ollama import Client
from ddgs import DDGS
# client = Groq(api_key=os.getenv("OLLAMA_API_KEY"))
conversation_history=[]
client = Client(
    host="https://ollama.com",
    headers={"Authorization": f"Bearer {os.environ.get('OLLAMA_API_KEY')}"},
)
response = client.chat(
    model='gemma4:31b', 
    messages=[{
        'role': 'system',
        'content': """"You are a AI Research Agent. 
            Your job is to receive a topic from the user, request a web search when needed, run that search, use the results to write a summary.
            You have a tool called web_search.
            When you need to search, you must reply exactly like this:
            SEARCH: query here
            After receiving search results, you must give a final clear summary."""
    }], stream = True
)
for chunk in response:
    print(chunk.message.content, end="", flush=True)
    currentMessage += chunk
conversation_history.append(currentMessage)
print("AI Research Agent Ready! Enter your topic below. Type 'quit' to exit.\n")

def web_search(query):
    with DDGS() as ddgs:
         results = ddgs.text(query, max_results=5)
         for i, r in enumerate(results, 1):
             print(f"\n{i}. {r['title']}")
             print(f"   Link: {r['href']}")
             print(f"   Summary: {r['body']}")
while True:
    user_input = input("You: ")
    if user_input.lower() in ['quit', 'exit']: 
        print("Goodbye!")
        break
    conversation_history.append({"role": "user", "content": user_input})
    try:
        chat_completion = client.chat.completions.create(model="gemma4:31b", messages=conversation_history)
        ai_response = chat_completion.choices[0].message.content
        print(f"\nAI: {ai_response}\n")
        conversation_history.append({"role": "assistant", "content": ai_response})
        web_search(user_input)
    except Exception as e: 
        print(f"\nAn error has occurred: {e}")
        conversation_history.pop()