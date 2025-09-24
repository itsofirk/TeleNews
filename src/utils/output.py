import os
from ..config import OUTPUT_FILENAME


def save_summary(summary, filename=OUTPUT_FILENAME):
    """Save the summary to a file."""
    os.makedirs(os.path.dirname(filename), exist_ok=True)
    with open(filename, 'w', encoding='utf-8') as f:
        f.write(summary)
