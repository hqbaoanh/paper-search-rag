import re

import anthropic

REFUSAL = "Cannot find relevant information"
PROMPT_VERSION = "v2"


def build_prompt(query, found):
    lines = [f"[{arxiv_id}] {title}\n{abstract}" for arxiv_id, title, abstract in found]
    retrieved = "\n\n".join(lines)
    return f"""
Use only the papers below to answer the question.
Cite the ID of each paper you use in brackets, like [2508.02965].
Write 3 to 5 plain sentences. Don't use Markdown, bullets or bold.
If the papers don't answer the question, say only: "{REFUSAL}". 

Papers: 
{retrieved} 

Question: {query} 
    """


def ask(prompt):
    client = anthropic.Anthropic(timeout=20, max_retries=1)
    message = client.messages.create(
        model="claude-haiku-5-5", max_tokens=2000, messages=[{"role": "user", "content": prompt}]
    )

    print(message.usage.input_tokens, message.usage.output_tokens)

    return "".join(block.text for block in message.content if block.type == "text")


def fake_citations(answer, found):
    ids = {arxiv_id for arxiv_id, _title, _abstract in found}
    cited = cited_ids(answer)
    return cited - ids


def cited_ids(answer):
    cited = set()
    ans = re.findall(r"\[([^\]]+)\]", answer)
    for a in ans:
        for cite in a.split(","):
            cited.add(cite.strip())

    return cited


def answer_question(query, found):
    prompt = build_prompt(query, found)
    try:
        answer = ask(prompt)
    except (anthropic.AnthropicError, TypeError) as e:
        print("llm failed", e)
        return {"answer": None, "reason": "llm unavailable"}

    if REFUSAL in answer:
        return {"answer": None, "reason": "no evidence"}

    if fake_citations(answer, found):
        print("bad citation", query, answer)
        return {"answer": None, "reason": "bad citation"}

    if not cited_ids(answer):
        print("no citation", query, answer)
        return {"answer": None, "reason": "no citation"}

    return {"answer": answer, "reason": None}
