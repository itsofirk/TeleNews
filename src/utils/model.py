from transformers import AutoTokenizer, AutoModelForCausalLM
import torch
from ..config import GENERATION_PARAMS, MODEL_MAX_TOKENS


def load_model(model_name):
    """Load and return the language model and tokenizer."""
    tokenizer = AutoTokenizer.from_pretrained(model_name)
    model = AutoModelForCausalLM.from_pretrained(
        model_name,
        dtype=torch.float16,
        device_map="auto"
    )
    return tokenizer, model


def generate_summary(model, tokenizer, prompt):
    """Generate a summary using the language model."""
    inputs = tokenizer(prompt, return_tensors="pt").to(model.device)
    # Check token length; if too long, truncate or handle in chunks
    if inputs.input_ids.shape[1] > MODEL_MAX_TOKENS:
        inputs = {k: v[:, -MODEL_MAX_TOKENS:] for k, v in inputs.items()}  # Truncate to max context

    outputs = model.generate(
        **inputs,
        **GENERATION_PARAMS
    )
    full_text = tokenizer.decode(outputs[0], skip_special_tokens=True)

    # Extract the summary part (after the prompt)
    summary = full_text.split("תקציר:")[-1].strip()
    return summary
