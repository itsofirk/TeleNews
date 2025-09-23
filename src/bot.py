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
from config import CHANNELS, AD_KEYWORDS, MODEL_NAME, GENERATION_PARAMS, MESSAGE_HISTORY_HOURS
from prompt import get_summary_prompt


async def main():
    # Create Telegram client
    client = TelegramClient('session', api_id, api_hash)

    await client.start(phone=phone)

    # If 2FA is enabled, handle it
    if not await client.is_user_authorized():
        await client.send_code_request(phone)
        try:
            await client.sign_in(phone, input('Enter the code: '))
        except SessionPasswordNeededError:
            await client.sign_in(password=input('Password: '))

    # Load DictaLM model and tokenizer
    tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
    model = AutoModelForCausalLM.from_pretrained(MODEL_NAME, dtype=torch.float16,
                                                 device_map="auto")

    # Calculate time range: past N hours
    now = datetime.now(UTC)
    past_time = now - timedelta(hours=MESSAGE_HISTORY_HOURS)

    # Collect messages from all channels
    all_messages = []
    for channel_username in CHANNELS:
        entity = await client.get_entity(channel_username)
        async for message in client.iter_messages(entity, offset_date=past_time,
                                                  reverse=True):  # Fetch from oldest to newest in range
            if message.text:  # Only text messages
                text = message.text.lower()
                # Filter out ads: skip if contains ad keywords
                if any(keyword in text for keyword in AD_KEYWORDS):
                    continue
                # Format: timestamp and text
                timestamp = message.date.strftime('%Y-%m-%d %H:%M:%S')
                all_messages.append(f"[{timestamp}] {message.text}")

    # Get prompt for summarization
    prompt = get_summary_prompt(all_messages)

    # Tokenize and generate summary
    inputs = tokenizer(prompt, return_tensors="pt").to(model.device)
    # Check token length; if too long, truncate or handle in chunks (simple truncate for now)
    if inputs.input_ids.shape[1] > 4096:
        inputs = {k: v[:, -4096:] for k, v in inputs.items()}  # Truncate to max context

    outputs = model.generate(
        **inputs,
        **GENERATION_PARAMS
    )
    summary = tokenizer.decode(outputs[0], skip_special_tokens=True)

    # Extract the summary part (after the prompt)
    summary = summary.split("תקציר:")[-1].strip()

    # Output the summary (print or save to file)
    print("Daily Hebrew News Summary:")
    print(summary)

    # Optionally, save to file
    with open('daily_summary.txt', 'w', encoding='utf-8') as f:
        f.write(summary)


# Run the async main
if __name__ == "__main__":
    asyncio.run(main())
