def slugify(text):
    cleaned = text.strip().lower()
    return cleaned.replace(" ", "-")
