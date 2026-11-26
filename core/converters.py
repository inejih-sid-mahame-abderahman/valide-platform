# core/converters.py
class UnicodeSlugConverter:
    """
    URL converter that accepts any non-URL-reserved characters,
    including Arabic, French accents, etc.
    """
    regex = r'[-\w]+'

    def to_python(self, value):
        return value

    def to_url(self, value):
        return value