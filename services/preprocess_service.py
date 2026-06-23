"""
preprocess_service.py
=====================
Handles text cleaning and normalization for NLP tasks.

Pipeline:
1. Lowercase
2. Remove punctuation and special characters
3. Tokenize
4. Remove stopwords (using NLTK)
5. Lemmatize (using spaCy or NLTK WordNetLemmatizer)
"""

import re
import string


def preprocess_text(text: str) -> str:
    """
    Clean and normalize input text for NLP analysis.

    Args:
        text: Raw input text (resume or job description)

    Returns:
        Cleaned, lemmatized text string
    """
    if not text or not text.strip():
        return ""

    # Step 1: Lowercase everything
    text = text.lower()

    # Step 2: Remove URLs
    text = re.sub(r"http\S+|www\S+", "", text)

    # Step 3: Remove email addresses
    text = re.sub(r"\S+@\S+", "", text)

    # Step 4: Remove phone numbers
    text = re.sub(r"\b[\d\-\+\(\)\s]{7,}\b", " ", text)

    # Step 5: Remove punctuation and special characters (keep spaces)
    text = re.sub(r"[^\w\s]", " ", text)

    # Step 6: Remove extra whitespace
    text = re.sub(r"\s+", " ", text).strip()

    # Step 7: Try NLTK-based cleaning (stopword removal + lemmatization)
    try:
        text = _nltk_clean(text)
    except Exception as e:
        print(f"[preprocess] NLTK fallback: {e}")
        # If NLTK fails, return lightly cleaned text
        pass

    return text


def _nltk_clean(text: str) -> str:
    """
    Remove stopwords and lemmatize using NLTK.
    Downloads required NLTK data if not present.
    """
    import nltk
    from nltk.corpus import stopwords
    from nltk.tokenize import word_tokenize
    from nltk.stem import WordNetLemmatizer

    # Download required NLTK data (only downloads if not already present)
    for resource in ["punkt", "stopwords", "wordnet", "omw-1.4", "punkt_tab"]:
        try:
            nltk.download(resource, quiet=True)
        except Exception:
            pass

    # Tokenize
    try:
        tokens = word_tokenize(text)
    except Exception:
        tokens = text.split()

    # Remove stopwords
    stop_words = set(stopwords.words("english"))
    tokens = [t for t in tokens if t not in stop_words and len(t) > 1]

    # Lemmatize
    lemmatizer = WordNetLemmatizer()
    tokens = [lemmatizer.lemmatize(t) for t in tokens]

    return " ".join(tokens)
