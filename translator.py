from deep_translator import GoogleTranslator
import logging

logger = logging.getLogger(__name__)
_cache = {}


def translate_to_farsi(text: str) -> str:
    if not text or not text.strip():
        return ""
    cache_key = text.strip()
    if cache_key in _cache:
        return _cache[cache_key]
    try:
        translated = GoogleTranslator(source="en", target="fa").translate(text)
        _cache[cache_key] = translated
        return translated
    except Exception as e:
        logger.error(f"Translation failed: {e}")
        return text
