"""
sbert_service.py
================
Computes semantic similarity using Sentence-BERT (SBERT).

Model Used: all-MiniLM-L6-v2
- Lightweight and fast
- Good balance of speed vs accuracy
- Produces 384-dimensional sentence embeddings

How it works:
1. Load the pre-trained SBERT model
2. Encode resume and JD into dense vectors (embeddings)
3. Compute cosine similarity between embeddings
4. Return as percentage (0-100)

SBERT captures MEANING, not just keyword overlap.
Example: "Python developer" and "programmer in Python" score high
even if exact words differ.
"""

from sentence_transformers import SentenceTransformer, util

# ─────────────────────────────────────────────
# Load model once at module level (not per request)
# This avoids re-loading the model on every API call
# ─────────────────────────────────────────────
_model = None


def _get_model():
    """Load SBERT model lazily (only when first needed)."""
    global _model
    if _model is None:
        print("[sbert_service] Loading SBERT model: all-MiniLM-L6-v2 ...")
        _model = SentenceTransformer("all-MiniLM-L6-v2")
        print("[sbert_service] Model loaded successfully.")
    return _model


def compute_sbert_score(resume_text: str, jd_text: str) -> float:
    """
    Compute semantic similarity using SBERT.

    Args:
        resume_text: Raw or lightly cleaned resume text
        jd_text:     Raw or lightly cleaned job description text

    Returns:
        Semantic similarity score as percentage (0.0 - 100.0)
    """
    if not resume_text.strip() or not jd_text.strip():
        return 0.0

    try:
        model = _get_model()

        # Truncate texts to avoid extremely long inputs
        # SBERT has a max token limit (typically 256-512 tokens)
        resume_text = resume_text[:3000]
        jd_text = jd_text[:3000]

        # Generate sentence embeddings
        embeddings = model.encode(
            [resume_text, jd_text],
            convert_to_tensor=True,
            show_progress_bar=False
        )

        # Compute cosine similarity (returns a tensor)
        similarity = util.cos_sim(embeddings[0], embeddings[1])

        # Convert to float and then percentage
        score = round(float(similarity) * 100, 2)

        # Clamp between 0 and 100
        score = max(0.0, min(100.0, score))

        return score

    except Exception as e:
        print(f"[sbert_service] Error computing SBERT score: {e}")
        # Fallback to 0 on failure
        return 0.0
