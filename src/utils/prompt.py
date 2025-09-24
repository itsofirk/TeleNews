from ..config.config import PROMPT_FILE

with open(PROMPT_FILE) as f:
    PROMPT_TEMPLATE = f.read()


def get_summary_prompt(messages):
    # Join messages into a single string
    messages_text = "\n".join(messages)
    # Fill in the prompt template
    prompt = PROMPT_TEMPLATE.replace("{messages}", messages_text)
    return prompt