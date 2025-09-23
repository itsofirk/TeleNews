def get_summary_prompt(messages):
    """
    Generate the summary prompt template with the message content

    Args:
        messages: List of formatted telegram messages

    Returns:
        str: Complete prompt for the model
    """
    prompt = (
        "תמצת את אירועי החדשות העיקריים מהיום הנוכחי (מתחילת היום ועד עכשיו), "
        "בהתבסס על ההודעות הבאות מה-48 שעות האחרונות לספק הקשר טוב יותר. "
        "התמקד בחדשות רלוונטיות והתעלם מפרסומות או תוכן לא קשור:\n\n" +
        "\n".join(messages) + "\n\nתקציר:"
    )
    return prompt