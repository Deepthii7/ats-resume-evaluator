"""
helpers.py
==========
Shared utility functions used across the application.
"""

import os
import time


def get_file_size_mb(file_path: str) -> float:
    """Return file size in megabytes."""
    size_bytes = os.path.getsize(file_path)
    return round(size_bytes / (1024 * 1024), 2)


def cleanup_old_files(folder: str, max_age_hours: int = 24):
    """
    Delete files older than max_age_hours from the uploads folder.
    Useful for keeping disk space clean.
    """
    now = time.time()
    cutoff = now - (max_age_hours * 3600)

    for filename in os.listdir(folder):
        file_path = os.path.join(folder, filename)
        if os.path.isfile(file_path):
            file_mtime = os.path.getmtime(file_path)
            if file_mtime < cutoff:
                os.remove(file_path)
                print(f"[cleanup] Removed old file: {filename}")


def truncate_text(text: str, max_chars: int = 1000) -> str:
    """Truncate text to max_chars, adding ellipsis if truncated."""
    if len(text) <= max_chars:
        return text
    return text[:max_chars] + "..."


def score_to_grade(score: float) -> str:
    """Convert numeric ATS score to letter grade."""
    if score >= 85:
        return "A+"
    elif score >= 75:
        return "A"
    elif score >= 65:
        return "B"
    elif score >= 55:
        return "C"
    elif score >= 40:
        return "D"
    else:
        return "F"


def score_to_label(score: float) -> str:
    """Convert numeric ATS score to human-readable label."""
    if score >= 80:
        return "Excellent Match"
    elif score >= 65:
        return "Good Match"
    elif score >= 50:
        return "Fair Match"
    elif score >= 35:
        return "Weak Match"
    else:
        return "Poor Match"
