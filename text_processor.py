import re
from collections import Counter

class TextProcessor:
    """
    A class for generating concise summaries of text documents using a statistical, extractive approach.
    It identifies important sentences based on word frequency (carefully excluding common stop words
    to focus on meaningful content) and strategic sentence positioning. The tool then reconstructs
    a summary by piecing together these highly-ranked sentences in their original order,
    ensuring coherence.
    """

    # A default set of English stop words, adhering to the "Dependencies: []" constraint.
    # This list is comprehensive but can be extended or replaced via custom_stop_words.
    _DEFAULT_STOP_WORDS = set([
        "i", "me", "my", "myself", "we", "our", "ours", "ourselves", "you", "your", "yours",
        "yourself", "yourselves", "he", "him", "his", "himself", "she", "her", "hers", "herself",
        "it", "its", "itself", "they", "them", "their", "theirs", "themselves", "what", "which",
        "who", "whom", "this", "that", "these", "those", "am", "is", "are", "was", "were", "be",
        "been", "being", "have", "has", "had", "having", "do", "does", "did", "doing", "a", "an",
        "the", "and", "but", "if", "or", "because", "as", "until", "while", "of", "at", "by", "for",
        "with", "about", "against", "between", "into", "through", "during", "before", "after",
        "above", "below", "to", "from", "up", "down", "in", "out", "on", "off", "over", "under",
        "again", "further", "then", "once", "here", "there", "when", "where", "why", "how", "all",
        "any", "both", "each", "few", "more", "most", "other", "some", "such", "no", "nor", "not",
        "only", "own", "same", "so", "than", "too", "very", "s", "t", "can", "will", "just",
        "don", "should", "now", "d", "ll", "m", "o", "re", "ve", "y", "ain", "aren", "couldn",
        "didn", "doesn", "hadn", "hasn", "haven", "isn", "ma", "mightn", "mustn", "needn", "shan",
        "shouldn", "wasn", "weren", "won", "wouldn"
    ])

    def __init__(self, text: str, custom_stop_words: list = None):
        """
        Initializes the TextProcessor with the input text and an optional list of custom stop words.

        Args:
            text (str): The raw text document to be summarized.
            custom_stop_words (list, optional): A list of additional words to treat as stop words.
                                                These will be added to the default stop words.
                                                Defaults to None.

        Raises:
            ValueError: If the input text is not a non-empty string.
        """
        if not isinstance(text, str) or not text.strip():
            raise ValueError("Input text must be a non-empty string.")

        self._original_text = text
        self._stop_words = self._DEFAULT_STOP_WORDS.copy()
        if custom_stop_words:
            if not isinstance(custom_stop_words, list):
                raise TypeError("custom_stop_words must be a list.")
            self._stop_words.update(map(str.lower, custom_stop_words))

        self._sentences = self._split_sentences(self._original_text)
        # Store tokenized words for each sentence, filtering out empty sentences
        self._sentence_word_tokens = [self._tokenize_words(s) for s in self._sentences]
        self._word_frequencies = self._calculate_word_frequencies()

    def _split_sentences(self, text: str) -> list[str]:
        """
        Splits the input text into a list of sentences.
        Uses a regex-based approach for sentence tokenization. This approach is basic
        and adheres to the "Dependencies: []" constraint, but might not handle all edge cases
        (e.g., abbreviations like "Dr. Smith" or numbers like "1.2").

        Args:
            text (str): The text to split.

        Returns:
            list[str]: A list of sentences.
        """
        # Split by common sentence terminators (. ! ?) followed by whitespace.
        # Uses a positive lookbehind to keep the punctuation with the sentence.
        sentences = re.split(r'(?<=[.!?])\s+', text.strip())
        return [s.strip() for s in sentences if s.strip()]

    def _tokenize_words(self, sentence: str) -> list[str]:
        """
        Tokenizes a sentence into a list of words, converts them to lowercase,
        and filters out non-alphabetic tokens.

        Args:
            sentence (str): The sentence to tokenize.

        Returns:
            list[str]: A list of lowercase alphabetic words from the sentence.
        """
        # Extract alphabetic words only and convert to lowercase
        words = re.findall(r'\b[a-z]+\b', sentence.lower())
        return words

    def _calculate_word_frequencies(self) -> Counter:
        """
        Calculates the frequency of each meaningful word across the entire document.
        Meaningful words are defined as those that are not in the stop word list.

        Returns:
            Counter: A Counter object mapping meaningful words to their frequencies.
        """
        all_meaningful_words = []
        for sentence_tokens in self._sentence_word_tokens:
            all_meaningful_words.extend([
                word for word in sentence_tokens if word not in self._stop_words
            ])
        return Counter(all_meaningful_words)

    def _score_sentences(self) -> dict[str, float]:
        """
        Scores each sentence based on the summed frequency of its meaningful words
        and applies a positional bias to emphasize sentences appearing at the
        beginning or end of the document.

        Returns:
            dict[str, float]: A dictionary where keys are original sentences and values are their scores.
        """
        sentence_scores = {}
        total_sentences = len(self._sentences)

        for i, sentence_tokens in enumerate(self._sentence_word_tokens):
            sentence = self._sentences[i]
            score = 0
            # Sum the frequencies of meaningful words in the sentence
            for word in sentence_tokens:
                if word in self._word_frequencies:
                    score += self._word_frequencies[word]

            # Apply positional weighting to boost scores of important sentences
            # First sentence (index 0) is often a strong indicator of main topic
            if i == 0:
                score *= 1.8
            # Last sentence is often used for conclusions or final thoughts
            elif i == total_sentences - 1 and total_sentences > 1:
                score *= 1.5
            # Sentences within the first 15% of the document
            elif i < total_sentences * 0.15:
                score *= 1.3
            # Sentences within the last 15% of the document (excluding the very last one handled above)
            elif i >= total_sentences * 0.85 and total_sentences > 1:
                score *= 1.1

            sentence_scores[sentence] = score

        return sentence_scores

    def generate_summary(self, summary_length_type: str, summary_length_value: [int, float]) -> str:
        """
        Generates a summary of the text based on the specified length type and value.

        Args:
            summary_length_type (str): 'percentage' to specify length as a percentage of original
                                       sentences, or 'sentences' to specify a fixed number of sentences.
            summary_length_value (int or float): The value for the summary length.
                                                 If 'percentage', it should be a float between 0 and 100.
                                                 If 'sentences', it should be an integer representing
                                                 the desired number of sentences.

        Returns:
            str: The generated summary, with sentences ordered as they appeared in the original text.

        Raises:
            ValueError: If `summary_length_type` or `summary_length_value` are invalid.
        """
        if summary_length_type not in ['percentage', 'sentences']:
            raise ValueError("summary_length_type must be 'percentage' or 'sentences'.")

        if not isinstance(summary_length_value, (int, float)) or summary_length_value <= 0:
            raise ValueError("summary_length_value must be a positive number.")

        if not self._sentences:
            return "" # No sentences to summarize

        sentence_scores = self._score_sentences()
        if not sentence_scores: # Should only happen if all sentences were empty strings, but for robustness
            return ""

        # Store sentences with their original index and score to preserve order after sorting by score
        # Using a list of tuples: (score, sentence_text, original_index)
        scored_sentences_with_idx = []
        for i, sentence in enumerate(self._sentences):
            # Only include sentences that actually received a score (e.g., non-empty, valid)
            if sentence in sentence_scores:
                scored_sentences_with_idx.append((sentence_scores[sentence], sentence, i))

        # Sort sentences by their score in descending order
        scored_sentences_with_idx.sort(key=lambda x: x[0], reverse=True)

        num_sentences_to_include = 0
        total_original_sentences = len(self._sentences)

        if summary_length_type == 'percentage':
            if not (0 < summary_length_value <= 100):
                raise ValueError("For 'percentage', summary_length_value must be between 0 and 100.")
            # Calculate number of sentences based on percentage, ensure at least one if possible
            num_sentences_to_include = max(1, int(total_original_sentences * (summary_length_value / 100.0)))
        else: # summary_length_type == 'sentences'
            if not isinstance(summary_length_value, int):
                raise ValueError("For 'sentences', summary_length_value must be an integer.")
            # Ensure we don't request more sentences than available
            num_sentences_to_include = min(int(summary_length_value), total_original_sentences)
            # If the user asks for 0 sentences but there are sentences, return at least the top 1
            if num_sentences_to_include == 0 and total_original_sentences > 0:
                num_sentences_to_include = 1

        # Select the top 'num_sentences_to_include' sentences based on their scores
        selected_sentences_with_idx = scored_sentences_with_idx[:num_sentences_to_include]

        # Re-sort the selected sentences by their original index to maintain coherence
        selected_sentences_with_idx.sort(key=lambda x: x[2])

        # Extract only the sentence text
        summary_sentences = [s[1] for s in selected_sentences_with_idx]

        return " ".join(summary_sentences)