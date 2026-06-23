"""
setup.py
========
Run this ONCE before starting the app for the first time.
It downloads required NLTK data and verifies dependencies.

Usage:
    python setup.py
"""

import sys

print("=" * 55)
print("  ATS Resume Evaluator — First-Time Setup")
print("=" * 55)

# ── 1. Check Python version ──────────────────────────────────
print("\n[1/4] Checking Python version...")
if sys.version_info < (3, 8):
    print("❌ Python 3.8+ required. Please upgrade.")
    sys.exit(1)
print(f"  ✅ Python {sys.version_info.major}.{sys.version_info.minor}")

# ── 2. Download NLTK Data ────────────────────────────────────
print("\n[2/4] Downloading NLTK data...")
try:
    import nltk
    for resource in ["punkt", "stopwords", "wordnet", "omw-1.4", "punkt_tab"]:
        nltk.download(resource, quiet=True)
    print("  ✅ NLTK data downloaded")
except Exception as e:
    print(f"  ⚠️  NLTK setup warning: {e}")

# ── 3. Download SBERT Model ──────────────────────────────────
print("\n[3/4] Downloading SBERT model (all-MiniLM-L6-v2)...")
print("  ⏳ This may take a minute on first run (~90MB)...")
try:
    from sentence_transformers import SentenceTransformer
    model = SentenceTransformer("all-MiniLM-L6-v2")
    print("  ✅ SBERT model ready")
except Exception as e:
    print(f"  ❌ SBERT setup failed: {e}")
    print("     Run: pip install sentence-transformers")

# ── 4. Verify spaCy (optional) ──────────────────────────────
print("\n[4/4] Checking optional dependencies...")
try:
    import spacy
    print("  ✅ spaCy available")
except ImportError:
    print("  ⚠️  spaCy not installed (optional). Skill extraction uses fallback.")

# ── Done ─────────────────────────────────────────────────────
print("\n" + "=" * 55)
print("  ✅ Setup complete!")
print("  Run:  python app.py")
print("  Open: http://localhost:5000")
print("=" * 55 + "\n")
