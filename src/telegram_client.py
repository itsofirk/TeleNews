from telethon.errors import SessionPasswordNeededError
from config import AD_KEYWORDS


async def authenticate_client(client, phone):
    """Authenticate with Telegram."""
    await client.start(phone=phone)

    if not await client.is_user_authorized():
        await client.send_code_request(phone)
        try:
            await client.sign_in(phone, input('Enter the code: '))
        except SessionPasswordNeededError:
            await client.sign_in(password=input('Password: '))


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
