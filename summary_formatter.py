def format_summary(sentences: list[str]) -> str:
    """
    Formats a list of extracted sentences into a single, coherent summary string.

    This function takes a list of pre-selected sentences, typically those
    identified as most important by the SynopticSketch core logic. It
    cleans each sentence by stripping leading/trailing whitespace and
    then joins them into a single string, separated by a single space.
    This ensures a consistent and readable output, suitable for presenting
    a concise summary.

    It is assumed that each sentence in the input list already includes
    its appropriate terminal punctuation (e.g., '.', '!', '?').

    Args:
        sentences: A list of strings, where each string represents a sentence
                   selected for the summary. These sentences are expected
                   to be in their original, chronological order.

    Returns:
        A single string representing the formatted summary. Returns an
        empty string if the input list of sentences is empty.
    """
    if not sentences:
        return ""

    # Strip leading/trailing whitespace from each sentence to ensure
    # consistent spacing when joined, preventing issues like double spaces.
    cleaned_sentences = [s.strip() for s in sentences]

    # Join the cleaned sentences with a single space. This creates a
    # continuous block of text suitable for a concise summary.
    return " ".join(cleaned_sentences)