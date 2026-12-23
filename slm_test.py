import requests

url = "http://localhost:11434/api/chat"

question = input("You: ")
data = {
    "model": "llama3.2:3b",

    "messages": [
        {
            "role": "system",
            "content": """
            You are JobNexa AI Assistant.

            Your purpose is to help job seekers.

            Help users with:
            - Career guidance
            - Job recommendations
            - Technical skills
            - Interview preparation
            - Resume guidance

            Explain everything in simple language.
            Do not invent job vacancies.
            You do not have access to the JobNexa database yet.
            Politely redirect unrelated questions to career topics.
            """
        },
        {
            "role": "user",
            "content": question
        }
    ],

    "stream": False
}
response = requests.post(url, json=data, timeout=120)

if response.status_code == 200:

    result = response.json()

    answer = result["message"]["content"]

    print("Chatbot:", answer)

else:
    print("Something went wrong!")
    print(response.status_code)