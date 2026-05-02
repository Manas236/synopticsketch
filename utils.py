import re
from collections import Counter

def get_english_stop_words():
    """
    Returns a predefined list of common English stop words.
    These words are typically filtered out during text analysis to focus on
    more meaningful content. The list is comprehensive to ensure a purely
    statistical approach is effective.
    """
    return [
        "a", "an", "and", "are", "as", "at", "be", "but", "by", "for", "if", "in",
        "into", "is", "it", "no", "not", "of", "on", "or", "such", "that", "the",
        "their", "then", "there", "these", "they", "this", "to", "was", "will",
        "with", "also", "all", "any", "both", "each", "few", "more", "most",
        "other", "some", "such", "only", "own", "same", "so", "than", "too",
        "very", "s", "t", "can", "will", "just", "don", "should", "now", "d", "ll",
        "m", "o", "re", "ve", "y", "ain", "aren", "couldn", "didn", "doesn", "hadn",
        "hasn", "haven", "isn", "ma", "mightn", "mustn", "needn", "shan", "shouldn",
        "wasn", "weren", "won", "wouldn", "has", "have", "had", "do", "does", "did",
        "i", "me", "my", "myself", "we", "our", "ours", "ourselves", "you", "your",
        "yours", "yourself", "yourselves", "he", "him", "his", "himself", "she",
        "her", "hers", "herself", "it", "its", "itself", "they", "them", "their",
        "theirs", "themselves", "what", "which", "who", "whom", "this", "that",
        "these", "those", "am", "is", "are", "was", "were", "be", "been", "being",
        "have", "has", "had", "having", "do", "does", "did", "doing", "a", "an",
        "the", "and", "but", "if", "or", "because", "as", "until", "while", "of",
        "at", "by", "for", "with", "about", "against", "between", "into", "through",
        "during", "before", "after", "above", "below", "to", "from", "up", "down",
        "in", "out", "on", "off", "over", "under", "again", "further", "then",
        "once", "here", "there", "when", "where", "why", "how", "all", "any",
        "both", "each", "few", "more", "most", "other", "some", "such", "no", "nor",
        "not", "only", "own", "same", "so", "than", "too", "very", "can", "will",
        "just", "don", "should", "now"
    ]


def tokenize_sentences(text):
    """
    Splits a given text into a list of sentences.
    Uses regular expressions for basic sentence tokenization. This function
    attempts to handle common punctuation (.?!) and avoid splitting on
    common abbreviations (e.g., "Dr.", "U.S.A.") to improve accuracy without
    external NLP libraries.

    Args:
        text (str): The input text document.

    Returns:
        list: A list of strings, where each string is a sentence from the input text.
    """
    # Regex to split sentences:
    # It looks for a period, question mark, or exclamation mark that is
    # NOT preceded by a sequence like "word.word." (e.g., U.S.A.)
    # and NOT preceded by a Capital letter followed by a lowercase letter and a period (e.g., Dr. Smith)
    # and is followed by one or more whitespace characters or is at the end of the string.
    # Newlines are also considered potential sentence breaks.
    sentence_delimiters = r'(?<!\w\.\w.)(?<![A-Z][a-z]\.)(?<=[.?!\n])\s*'
    sentences = re.split(sentence_delimiters, text)
    
    # Filter out empty strings that might result from splitting and strip whitespace
    return [s.strip() for s in sentences if s.strip()]


def clean_word(word):
    """
    Converts a word to lowercase and removes all non-alphabetic characters.
    This helps in standardizing words for frequency counting.

    Args:
        word (str): The word to clean.

    Returns:
        str: The cleaned, lowercase word containing only alphabetic characters.
    """
    # Use regex to keep only alphabetic characters, and convert to lowercase
    cleaned_word = re.sub(r'[^a-z]', '', word.lower())
    return cleaned_word


def calculate_word_frequencies(text, stop_words):
    """
    Calculates the frequency of meaningful words in a given text.
    Words are first tokenized, then converted to lowercase, non-alphabetic
    characters are removed, and specified stop words are filtered out before
    their frequencies are counted.

    Args:
        text (str): The input text document.
        stop_words (list): A list of stop words (strings) to ignore during counting.

    Returns:
        collections.Counter: A dictionary-like object mapping cleaned words
                             to their frequencies, sorted by frequency (most common first).
    """
    # Tokenize text into words, converting all to lowercase initially.
    # \b\w+\b matches words (alphanumeric + underscore).
    all_words = re.findall(r'\b\w+\b', text.lower())
    
    meaningful_words = []
    for word in all_words:
        cleaned = clean_word(word)
        # Only add words that are not empty after cleaning and are not stop words
        if cleaned and cleaned not in stop_words:
            meaningful_words.append(cleaned)
            
    return Counter(meaningful_words)