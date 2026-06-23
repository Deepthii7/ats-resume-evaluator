"""
tfidf_service.py
================
Computes TF-IDF cosine similarity between resume and job description.

How it works:
1. Create a TF-IDF vectorizer
2. Fit and transform both texts into TF-IDF vectors
3. Compute cosine similarity between the vectors
4. Return as a percentage (0-100)

TF-IDF = Term Frequency × Inverse Document Frequency
- TF:  How often a word appears in a document
- IDF: How rare/important the word is across all documents
"""

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def compute_tfidf_score(resume_text: str, jd_text: str) -> float:
    """
    Compute TF-IDF cosine similarity between resume and job description.

    Args:
        resume_text: Preprocessed resume text
        jd_text:     Preprocessed job description text

    Returns:
        Similarity score as a percentage (0.0 - 100.0)
    """
    if not resume_text.strip() or not jd_text.strip():
        return 0.0

    try:
        # Create TF-IDF vectorizer
        # ngram_range=(1,2) captures both single words and two-word phrases
        vectorizer = TfidfVectorizer(
            ngram_range=(1, 2),       # Use unigrams and bigrams
            max_features=5000,        # Limit vocabulary size
            sublinear_tf=True         # Apply log normalization to TF
        )

        # Fit on both texts and transform
        tfidf_matrix = vectorizer.fit_transform([resume_text, jd_text])

        # Compute cosine similarity between resume (row 0) and JD (row 1)
        similarity = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])

        # Convert to percentage and round to 2 decimal places
        score = round(float(similarity[0][0]) * 100, 2)

        return score

    except Exception as e:
        print(f"[tfidf_service] Error computing TF-IDF score: {e}")
        return 0.0
