from openai import OpenAI
client = OpenAI()

def generate_answer(history, context, question):
    messages = []

    for h in history:
        messages.append({"role": h.role, "content": h.content})

    messages.append({
        "role": "user",
        "content": f"Context:\n{context}\n\nQuestion:\n{question}"
    })

    res = client.chat.completions.create(
        model="gpt-4.1-mini",
        messages=messages
    )

    return res.choices[0].message.content