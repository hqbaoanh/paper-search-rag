import re

import anthropic


def build_prompt(query, found):
    lines = [f"[{arxiv_id}] {title}\n{abstract}" for arxiv_id, title, abstract in found]
    retrieved = "\n\n".join(lines)
    return f"""
Use only the papers below to answer the question.
Cite the ID of each paper you use in brackets, like [2508.02965].
If the papers don't answer the question, say only: "Cannot find relevant information". 

Papers: 
{retrieved} 

Question: {query} 
    """


def ask(prompt):
    client = anthropic.Anthropic()
    message = client.messages.create(
        model="claude-haiku-5-5", max_tokens=2000, messages=[{"role": "user", "content": prompt}]
    )

    print(message.usage.input_tokens, message.usage.output_tokens)

    return "".join(block.text for block in message.content if block.type == "text")


def fake_citations(answer, found):
    ids = {arxiv_id for arxiv_id, _title, _abstract in found}
    cited = set()
    ans = re.findall(r"\[([^\]]+)\]", answer)
    for a in ans:
        for cite in a.split(","):
            cited.add(cite.strip())
    return cited - ids
