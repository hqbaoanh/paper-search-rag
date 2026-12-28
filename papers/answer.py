def build_prompt(query, found):
    lines = [f"[{arxiv_id}] {title}\n{abstract}" for arxiv_id, title, abstract in found]
    retrieved = "\n\n".join(lines)
    return f"""
Use only the papers below to answer the question.
Cite the ID of each paper you use in brackets, like [2508.02965].
If the papers don't answer the question, state: "Cannot find relevant information". 

Papers: 
{retrieved} 

Question: {query} 
    """
