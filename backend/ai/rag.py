
import re
from pathlib import Path


# Knowledge base file path
KNOWLEDGE_BASE_PATH = (
    Path(__file__).resolve().parent.parent
    / "knowledge_base"
    / "policies.txt"
)


# Common words to ignore during searching
STOP_WORDS = {
    "a", "an", "the", "is", "are", "am",
    "i", "my", "me", "you", "your",
    "can", "could", "would", "should",
    "what", "when", "where", "how",
    "do", "does", "did", "to", "of",
    "in", "on", "for", "and", "or",
    "it", "be", "with", "this", "that"
}


# Load policies from the knowledge base
def load_policies():

    content = KNOWLEDGE_BASE_PATH.read_text(
        encoding="utf-8"
    )

    sections = re.split(
        r"\[([^\]]+)\]",
        content
    )

    policies = []

    for i in range(1, len(sections), 2):

        title = sections[i].strip()
        text = sections[i + 1].strip()

        policies.append({
            "title": title,
            "content": text
        })

    return policies


# Extract important words
def tokenize(text):

    words = re.findall(
        r"\b[a-z0-9]+\b",
        text.lower()
    )

    return {
        word for word in words
        if word not in STOP_WORDS
    }


# Retrieve relevant policies
def retrieve_policies(query, top_k=2):

    query_words = tokenize(query)

    policies = load_policies()

    results = []

    for policy in policies:

        title_words = tokenize(
            policy["title"]
        )

        content_words = tokenize(
            policy["content"]
        )

        title_score = len(
            query_words & title_words
        ) * 3

        content_score = len(
            query_words & content_words
        )

        score = title_score + content_score

        if score > 0:

            results.append({
                "title": policy["title"],
                "content": policy["content"],
                "score": score
            })

    results.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    return results[:top_k]


# Prepare context for the AI agent
def get_policy_context(query):

    policies = retrieve_policies(query)

    if not policies:
        return "No relevant policy found."

    context = []

    for policy in policies:

        context.append(
            f"[{policy['title']}]\n"
            f"{policy['content']}"
        )

    return "\n\n".join(context)
