# Python Bot for Summarizing Hebrew Telegram News Channels
# Requirements:
# - Install dependencies: pip install telethon transformers torch
# - Get Telegram API credentials: Go to https://my.telegram.org, create an app, get api_id and api_hash.
# - Run the script periodically (e.g., via cron) to get daily summaries.
# - Hardware: For DictaLM, need ~8-16GB RAM/GPU for efficient inference; use quantization if needed.

import asyncio
from datetime import datetime, timedelta, UTC
from telethon import TelegramClient
from telethon.errors import SessionPasswordNeededError
from transformers import AutoTokenizer, AutoModelForCausalLM
import torch
from creds import api_id, api_hash, phone
from config import CHANNELS, AD_KEYWORDS, MODEL_NAME, GENERATION_PARAMS, MESSAGE_HISTORY_HOURS, MODEL_MAX_TOKENS
from prompt import get_summary_prompt


async def authenticate_client(client, phone):
    """Authenticate with Telegram."""
    await client.start(phone=phone)

    if not await client.is_user_authorized():
        await client.send_code_request(phone)
        try:
            await client.sign_in(phone, input('Enter the code: '))
        except SessionPasswordNeededError:
            await client.sign_in(password=input('Password: '))


def load_model(model_name):
    """Load and return the language model and tokenizer."""
    tokenizer = AutoTokenizer.from_pretrained(model_name)
    model = AutoModelForCausalLM.from_pretrained(
        model_name,
        dtype=torch.float16,
        device_map="auto"
    )
    return tokenizer, model


async def collect_messages(client, channels, past_time):
    """Collect and filter messages from all channels."""
    all_messages = []
    for channel_username in channels:
        entity = await client.get_entity(channel_username)
        async for message in client.iter_messages(entity, offset_date=past_time, reverse=True):
            if message.text:  # Only text messages
                text = message.text.lower()
                # Filter out ads: skip if contains ad keywords
                if any(keyword in text for keyword in AD_KEYWORDS):
                    continue
                # Format: timestamp and text
                timestamp = message.date.strftime('%Y-%m-%d %H:%M:%S')
                all_messages.append(f"[{timestamp}] {message.text}")
    return all_messages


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


def save_summary(summary, filename='../out/daily_summary.txt'):
    """Save the summary to a file."""
    with open(filename, 'w', encoding='utf-8') as f:
        f.write(summary)


async def main():
    # Create Telegram client
    client = TelegramClient('session', api_id, api_hash)

    # Authenticate
    await authenticate_client(client, phone)

    # Load model
    tokenizer, model = load_model(MODEL_NAME)

    # Calculate time range: past N hours
    now = datetime.now(UTC)
    past_time = now - timedelta(hours=MESSAGE_HISTORY_HOURS)

    # Collect messages
    all_messages = await collect_messages(client, CHANNELS, past_time)

    # Get prompt and generate summary
    prompt = get_summary_prompt(all_messages)
    summary = generate_summary(model, tokenizer, prompt)

    # Output the summary
    print("Daily Hebrew News Summary:")
    print(summary)

    # Save to file
    save_summary(summary)


# Run the async main
if __name__ == "__main__":
    asyncio.run(main())
