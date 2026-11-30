import os
from groq import Groq
from duckduckgo_search import DDGS
client = Groq(api_key=os.getenv("GROQ_API_KEY"))
conversation_history=[
    {
        "role":"system", 
        "content": (
            "You are a research agent. The user will input a query. If you need to search the web, you must reply with exactly this format: SEARCH: your query here. Then a tool will give the answers to you. Then give the final summary.")}]
def web_search(query):
    results=[]
    with DDGS() as ddgs:
        search_results = ddgs.text(query, max_results=5)
        
        for i, result in enumerate(search_results, 1):
            title = result.get("title", "No title")
            body = result.get("body", "No description")
            results.append(f"{i}. {title}\n{body}\n")

    return "\n".join(results)

while True:
    user_input = input("You: ")
    if user_input.lower() in ['quit', 'exit']: 
        print("Goodbye!")
        break
    conversation_history.append({"role": "user", "content": user_input})
    try:
        chat_completion = client.chat.completions.create(model="openai/gpt-oss-20b", messages=conversation_history)
        ai_response = chat_completion.choices[0].message.content
        conversation_history.append({"role": "assistant", "content": ai_response})
        if "SEARCH:" in ai_response:
            search_query = ai_response.split("SEARCH:")[1].strip()
            print("AI wants to search for:", search_query)
            search_results = web_search(search_query)
            conversation_history.append({"role": "user", "content": "Search results: "+search_results})
            chat_completion = client.chat.completions.create(model="openai/gpt-oss-20b", messages=conversation_history)
            final_answer = chat_completion.choices[0].message.content
            conversation_history.append({"role": "assistant", "content": final_answer})
            print(f"This is the final answer:\n{final_answer}")
        else:
            print(f"This is the final answer:\n{ai_response}")
    except Exception as e: 
        print(f"\nAn error has occurred: {e}")
        conversation_history.pop()