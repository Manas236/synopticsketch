import re
from collections import Counter
import math

# A reasonably comprehensive list of English stop words
_STOP_WORDS = {
    "i", "me", "my", "myself", "we", "our", "ours", "ourselves", "you", "your", "yours",
    "yourself", "yourselves", "he", "him", "his", "himself", "she", "her", "hers",
    "herself", "it", "its", "itself", "they", "them", "their", "theirs", "themselves",
    "what", "which", "who", "whom", "this", "that", "these", "those", "am", "is", "are",
    "was", "were", "be", "been", "being", "have", "has", "had", "having", "do", "does",
    "did", "doing", "a", "an", "the", "and", "but", "if", "or", "because", "as", "until",
    "while", "of", "at", "by", "for", "with", "about", "against", "between", "into",
    "through", "during", "before", "after", "above", "below", "to", "from", "up", "down",
    "in", "out", "on", "off", "over", "under", "again", "further", "then", "once", "here",
    "there", "when", "where", "why", "how", "all", "any", "both", "each", "few", "more",
    "most", "other", "some", "such", "no", "nor", "not", "only", "own", "same", "so",
    "than", "too", "very", "s", "t", "can", "will", "just", "don", "should", "now",
    # Common contractions and additional useful stop words
    "don't", "shouldn't", "can't", "won't", "wouldn't", "couldn't", "isn't", "aren't",
    "wasn't", "weren't", "hasn't", "haven't", "hadn't", "doesn't", "didn't", "would",
    "could", "shall", "may", "might", "must", "much", "many", "even", "etc", "ie", "eg",
    "said", "says", "also", "one", "two", "three", "four", "five", "get", "go", "new",
    "like", "make", "made", "would", "could", "should", "upon", "towards", "thus",
    "hence", "whereby", "whereas", "furthermore", "moreover", "however", "therefore",
    "consequently", "meanwhile", "next", "last", "first", "second", "third", "yet",
    "unless", "whether", "while", "though", "although", "since", "until", "upon",
    "without", "within", "among", "amongst", "besides", "except", "instead", "minus",
    "near", "past", "plus", "regarding", "respecting", "save", "throughout", "till",
    "versus", "via", "vis-a-vis", "according", "ahead", "along", "apart", "around",
    "aside", "back", "away", "down", "forward", "inward", "near", "off", "on", "out",
    "over", "round", "through", "under", "up", "whence", "where", "whereupon", "wherever",
    "whither", "withal"
}


def _tokenize_sentences(text: str) -> list[str]:
    """
    Splits the input text into a list of sentences.
    Attempts to handle common abbreviations (e.g., "Mr.", "U.S.") to prevent incorrect splits.
    """
    # Regex to split sentences. Looks for periods, question marks, or exclamation points
    # followed by whitespace.
    # (?<!\w\.\w.) - Negative lookbehind: don't split if preceded by a word char, dot, word char, dot (e.g., U.S.A.)
    # (?<![A-Z][a-z]\.) - Negative lookbehind: don't split if preceded by an initial cap, lower case, dot (e.g., Dr.)
    # (?<=[.?!]) - Positive lookbehind: split after a period, question mark, or exclamation point
    # \s* - followed by zero or more whitespace characters
    sentences = re.split(r'(?<!\w\.\w.)(?<![A-Z][a-z]\.)(?<=[.?!])\s*', text)
    # Filter out empty strings that might result from splitting (e.g., if text ends with a period and no space)
    # and strip leading/trailing whitespace from each sentence.
    return [s.strip() for s in sentences if s.strip()]


def _tokenize_words(sentence: str) -> list[str]:
    """
    Converts a sentence to lowercase, removes punctuation, and splits it into individual words.
    Only keeps alphabetic characters.
    """
    sentence = sentence.lower()
    # Remove all non-alphabetic characters (except spaces) and then split by whitespace
    words = re.sub(r'[^a-z\s]', '', sentence).split()
    # Filter out any empty strings that might have resulted from split (e.g., double spaces)
    return [word for word in words if word]


def _filter_stopwords(words: list[str], stop_words: set) -> list[str]:
    """
    Removes stop words from a list of words.
    """
    return [word for word in words if word not in stop_words]


def _calculate_word_frequencies(words: list[str]) -> dict[str, int]:
    """
    Calculates the frequency of each word in a list of words.
    """
    return Counter(words)


def _score_sentences(
    sentences: list[str],
    word_frequencies: dict[str, int],
    stop_words: set,
    positional_bonus_threshold: float = 0.20,
    positional_bonus_factor: float = 1.2
) -> dict[int, float]:
    """
    Scores each sentence based on the frequency of its meaningful words.
    Applies a positional bonus to sentences appearing early in the document.

    Args:
        sentences (list[str]): A list of sentences from the original text.
        word_frequencies (dict[str, int]): A dictionary of word frequencies across the entire document.
        stop_words (set): A set of words to be considered stop words.
        positional_bonus_threshold (float): The proportion of initial sentences (e.g., 0.20 for first 20%)
                                            that will receive a positional bonus.
        positional_bonus_factor (float): The multiplier applied to the score of sentences within
                                         the positional bonus threshold.

    Returns:
        dict[int, float]: A dictionary where keys are the original indices of sentences
                          and values are their calculated scores.
    """
    sentence_scores = {}
    total_sentences = len(sentences)

    for i, sentence in enumerate(sentences):
        words_in_sentence = _tokenize_words(sentence)
        meaningful_words = _filter_stopwords(words_in_sentence, stop_words)

        if not meaningful_words:
            sentence_scores[i] = 0.0
            continue

        # Sum the frequencies of meaningful words in the sentence
        score = sum(word_frequencies.get(word, 0) for word in meaningful_words)
        
        # Apply positional bonus for sentences at the beginning of the text
        if i < total_sentences * positional_bonus_threshold:
            score *= positional_bonus_factor
        
        sentence_scores[i] = score
    return sentence_scores


def summarize(
    text: str,
    length_type: str = 'percentage',
    length_value: float | int = 20,
    stop_words: set = _STOP_WORDS,
    positional_bonus_threshold: float = 0.20,
    positional_bonus_factor: float = 1.2
) -> str:
    """
    Generates a concise summary of the input text using a statistical, extractive approach.
    It identifies key sentences based on word frequency and strategic positioning, then
    reconstructs a summary from these sentences in their original order.

    Args:
        text (str): The input text document to be summarized.
        length_type (str): Specifies how the summary length is determined.
                           Accepted values: 'percentage' (of original sentences) or 'sentences' (fixed number).
                           Defaults to 'percentage'.
        length_value (float | int): The desired length of the summary.
                                    If `length_type` is 'percentage', this should be a float/int between 0 and 100.
                                    If `length_type` is 'sentences', this should be an integer representing
                                    the desired number of key sentences.
                                    Defaults to 20 (meaning 20% of original sentences).
        stop_words (set): An optional set of stop words to use for filtering. Defaults to an
                          internal comprehensive English stop word list.
        positional_bonus_threshold (float): The proportion of initial sentences (e.g., 0.20 for first 20%)
                                            that will receive a positional bonus. Default is 0.20.
        positional_bonus_factor (float): The multiplier applied to the score of sentences within
                                         the positional bonus threshold. Default is 1.2.

    Returns:
        str: A string containing the coherent, extractive summary.
             Returns an empty string if the input text is empty or no meaningful summary can be generated.

    Raises:
        ValueError: If `length_type` or `length_value` are invalid.
    """
    if not isinstance(text, str) or not text.strip():
        return ""

    if length_type not in ['percentage', 'sentences']:
        raise ValueError("length_type must be 'percentage' or 'sentences'.")

    if not isinstance(length_value, (int, float)) or length_value <= 0:
        raise ValueError("length_value must be a positive number.")

    if length_type == 'percentage' and not (0 < length_value <= 100):
        raise ValueError("For 'percentage' length_type, length_value must be between 0 and 100.")
    
    if length_type == 'sentences' and not isinstance(length_value, int):
        raise ValueError("For 'sentences' length_type, length_value must be an integer.")

    all_sentences = _tokenize_sentences(text)
    if not all_sentences:
        return "" # No sentences found, return empty summary

    # Collect all meaningful words from the document to calculate global frequencies
    all_meaningful_words = []
    for sentence in all_sentences:
        words_in_sentence = _tokenize_words(sentence)
        filtered_words = _filter_stopwords(words_in_sentence, stop_words)
        all_meaningful_words.extend(filtered_words)

    if not all_meaningful_words:
        # If no meaningful words are found after filtering, we can't score sentences effectively.
        # Return an empty string as a statistical summary cannot be formed.
        return ""

    word_frequencies = _calculate_word_frequencies(all_meaningful_words)

    # Score each sentence
    sentence_scores = _score_sentences(
        all_sentences,
        word_frequencies,
        stop_words,
        positional_bonus_threshold,
        positional_bonus_factor
    )

    # Determine the number of sentences for the summary
    num_original_sentences = len(all_sentences)
    num_sentences_to_select: int

    if length_type == 'percentage':
        # Calculate number of sentences, ensuring at least 1 and rounding up.
        num_sentences_to_select = max(1, math.ceil(num_original_sentences * (length_value / 100)))
    else:  # length_type == 'sentences'
        num_sentences_to_select = int(length_value)
    
    # Ensure we don't try to select more sentences than are available
    num_sentences_to_select = min(num_sentences_to_select, num_original_sentences)

    # If the calculated number of sentences to select is 0 (should be prevented by max(1,...) usually)
    if num_sentences_to_select == 0:
        return ""
    
    # Sort sentences by their scores in descending order, keeping track of original indices
    # We create a list of (score, original_index) tuples and sort by score.
    scored_sentence_list = sorted(
        [(score, original_index) for original_index, score in sentence_scores.items()],
        key=lambda x: x[0],
        reverse=True
    )

    # Select the top N sentences based on score
    top_n_sentences_with_indices = scored_sentence_list[:num_sentences_to_select]

    # Sort the selected sentences back into their original document order by index
    top_n_sentences_with_indices.sort(key=lambda x: x[1]) # Sort by original_index

    # Reconstruct the summary from the original sentences using the sorted indices
    summary_sentences = [all_sentences[idx] for score, idx in top_n_sentences_with_indices]
    
    return ' '.join(summary_sentences)