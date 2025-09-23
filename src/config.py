# List of predefined Hebrew news Telegram channels (usernames without '@')
CHANNELS = [
    'abualiexpress',
    'danielamram3',
    'amitsegal'
]

# Hebrew ad keywords for filtering (lowercased for matching)
AD_KEYWORDS = [
    'פרסומת', 'ממומן', 'מבצע', 'הנחה', 'קנה', 'לרכישה', 'פרomo', 'sponsored',
    'advertisement', 'שותפות', 'שיתוף פעולה', 'קוד הנחה', 'קופון'
]

# Model configuration
MODEL_NAME = "dicta-il/dictalm2.0-instruct"

# Generation parameters
GENERATION_PARAMS = {
    "max_new_tokens": 500,
    "temperature": 0.7,
    "do_sample": True,
    "top_p": 0.9
}

# Time window for message collection (hours)
MESSAGE_HISTORY_HOURS = 48