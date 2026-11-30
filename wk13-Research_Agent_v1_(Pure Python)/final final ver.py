import groq
from ddgs import DDGS
import os
topic = input("You: ")
results = DDGS().text(topic, max_results=5)
formatted_results={}
for i in range(len(results)):
    formatted_results[f'title {i}'] = results[i]['title']
    formatted_results[f'body {i}'] = results[i]['body']
conversation_history=[{'role': 'system', 'content': "You are an AI Research Agent. Your job is to receive a topic from the user and use the provided search results to write a clear summary."},{'role': 'user', 'content': f"Topic: {topic}\nSearch Results: {formatted_results}"}]
client = groq.Groq(api_key=os.getenv("GROQ_API_KEY"))
response = client.chat.completions.create(
    model='openai/gpt-oss-20b', 
    messages=conversation_history, stream = True)
current_message = ""
print("\nAI: ", end="")
for chunk in response:
    delta = chunk.choices[0].delta.content
    if delta:
        print(delta, end="", flush=True)
        current_message += delta
conversation_history.append({"role": "assistant", "content": current_message})
