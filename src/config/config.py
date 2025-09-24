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
MODEL_MAX_TOKENS = 2 ** 15  # 32,768 tokens

# Generation parameters
GENERATION_PARAMS = {
    "max_new_tokens": MODEL_MAX_TOKENS,
    "temperature": 0.7,
    "do_sample": True,
    "top_p": 0.9
}

# Time window for message collection (hours)
MESSAGE_HISTORY_HOURS = 48

# File configuration
PROMPT_FILE = '../res/PROMPT'
OUTPUT_FILENAME = '../out/daily_summary.txt'