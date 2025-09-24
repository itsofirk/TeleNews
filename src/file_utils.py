def save_summary(summary, filename='../out/daily_summary.txt'):
    """Save the summary to a file."""
    with open(filename, 'w', encoding='utf-8') as f:
        f.write(summary)
