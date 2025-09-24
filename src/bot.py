# Python Bot for Summarizing Hebrew Telegram News Channels
# Requirements:
# - Install dependencies: pip install telethon transformers torch
# - Get Telegram API credentials: Go to https://my.telegram.org, create an app, get api_id and api_hash.
# - Run the script periodically (e.g., via cron) to get daily summaries.
# - Hardware: For DictaLM, need ~8-16GB RAM/GPU for efficient inference; use quantization if needed.

import asyncio
from datetime import datetime, timedelta, UTC
from telethon import TelegramClient

from config.config import CHANNELS, MESSAGE_HISTORY_HOURS, MODEL_NAME
from config.creds import api_id, api_hash, phone

from utils.prompt import get_summary_prompt
from utils.telegram_client import authenticate_client, collect_messages
from utils.model import load_model, generate_summary
from utils.output import save_summary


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
