# from app.services.embedding import create_embedding
# from app.services.search import search_similar
# from app.services.llm import generate_answer
# from app.db.db import get_history, save_message

# async def handle_chat(data):
#     question = data["question"]
#     chat_id = data["chatId"]

#     q_emb = create_embedding(question)
#     context = search_similar(q_emb)

#     history = get_history(chat_id)

#     answer = generate_answer(history, context, question)

#     save_message(chat_id, "user", question)
#     save_message(chat_id, "assistant", answer)

#     return {"answer": answer}