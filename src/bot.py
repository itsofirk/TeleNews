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

# List of predefined Hebrew news Telegram channels (usernames without '@')
channels = ['abualiexpress', 'danielamram3', 'amitsegal']  # e.g., ['israeli_news', 'hebrew_updates']

# Hebrew ad keywords for filtering (lowercased for matching)
ad_keywords = [
    'פרסומת', 'ממומן', 'מבצע', 'הנחה', 'קנה', 'לרכישה', 'פרomo', 'sponsored',
    'advertisement', 'שותפות', 'שיתוף פעולה', 'קוד הנחה', 'קופון'
]

# Load DictaLM model and tokenizer (do this once outside the loop for efficiency)
model_name = "dicta-il/dictalm2.0-instruct"
tokenizer = AutoTokenizer.from_pretrained(model_name)
model = AutoModelForCausalLM.from_pretrained(model_name, dtype=torch.float16,
                                             device_map="auto")  # Use 'cuda' if GPU available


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

    # Calculate time range: past 48 hours
    now = datetime.now(UTC)
    past_48h = now - timedelta(hours=48)

    # Collect messages from all channels
    all_messages = []
    for channel_username in channels:
        entity = await client.get_entity(channel_username)
        async for message in client.iter_messages(entity, offset_date=past_48h,
                                                  reverse=True):  # Fetch from oldest to newest in range
            if message.text:  # Only text messages
                text = message.text.lower()
                # Filter out ads: skip if contains ad keywords
                if any(keyword in text for keyword in ad_keywords):
                    continue
                # Format: timestamp and text
                timestamp = message.date.strftime('%Y-%m-%d %H:%M:%S')
                all_messages.append(f"[{timestamp}] {message.text}")

    # Prepare prompt for summarization
    # Define "current day" as from midnight today to now (local time, adjust timezone if needed)
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0) - timedelta(days=0)  # Today midnight UTC
    prompt = (
            "תמצת את אירועי החדשות העיקריים מהיום הנוכחי (מתחילת היום ועד עכשיו), "
            "בהתבסס על ההודעות הבאות מה-48 שעות האחרונות לספק הקשר טוב יותר. "
            "התמקד בחדשות רלוונטיות והתעלם מפרסומות או תוכן לא קשור:\n\n" +
            "\n".join(all_messages) + "\n\nתקציר:"
    )

    # Tokenize and generate summary
    inputs = tokenizer(prompt, return_tensors="pt").to(model.device)
    # Check token length; if too long, truncate or handle in chunks (simple truncate for now)
    if inputs.input_ids.shape[1] > 4096:
        inputs = {k: v[:, -4096:] for k, v in inputs.items()}  # Truncate to max context

    outputs = model.generate(
        **inputs,
        max_new_tokens=500,  # Adjust for longer/shorter summaries
        temperature=0.7,
        do_sample=True,
        top_p=0.9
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
asyncio.run(main())