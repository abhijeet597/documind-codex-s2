"""Turns retrieved passages into an answer."""
import os
import sys

from retriever import search

MODEL = "gemini-3.5-flash-lite"
NO_ANSWER = "I could not find this in the support documents."


def build_prompt(question, chunks):
    """Build a context-only prompt that hides internal source file names."""
    context = "\n\n".join(f"{c['title']}: {c['text']}" for c in chunks)
    return (
        "Answer the user's question using only the support context below. "
        "Do not mention internal source files, filenames, or document references. "
        "If the context does not contain the answer, say you could not find it."
        f"\n\nSupport context:\n{context}\n\nQuestion: {question}"
    )


def ask(question):
    """Answer with Gemini, or with the best passage when no API key is set."""
    chunks = search(question)
    if not chunks:
        return NO_ANSWER
    if not os.getenv("GEMINI_API_KEY"):
        return "[demo mode] " + chunks[0]["text"]

    from google import genai

    client = genai.Client()
    reply = client.models.generate_content(model=MODEL, contents=build_prompt(question, chunks))
    return reply.text


if __name__ == "__main__":
    print(ask(" ".join(sys.argv[1:])))
