from openai import OpenAI

from ..config import GROQ_API_KEY, GROQ_MODEL


class LLMConfigError(Exception):
    pass


PROMPT = """You are a careful document Q&A assistant. Answer the question ONLY using the context below.
If the context does not contain enough information, say you couldn't find the answer in the uploaded documents.
Do not invent facts or citations. Cite sources in the format [filename, Page X].
Keep the answer clear and concise.

{history}CONTEXT:
{context}

QUESTION: {question}
"""


def build_prompt(question, sources, history):
    context = "\n\n".join(
        f"[Source {i + 1}: {s['file']} | Page {s['page']}]\n{s['text']}"
        for i, s in enumerate(sources)
    )
    convo = ""
    if history:
        lines = [f"{m['role'].upper()}: {m['content']}" for m in history]
        convo = "CONVERSATION SO FAR:\n" + "\n".join(lines) + "\n\n"
    return PROMPT.format(history=convo, context=context, question=question)


def generate_answer(question, sources, history=None):
    api_key = GROQ_API_KEY.strip()
    if not api_key:
        raise LLMConfigError("GROQ_API_KEY is not set. Add it to backend/.env and restart the server.")
    client = OpenAI(api_key=api_key, base_url="https://api.groq.com/openai/v1")
    response = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[{"role": "user", "content": build_prompt(question, sources, history)}],
    )
    return response.choices[0].message.content or "I couldn't generate an answer."