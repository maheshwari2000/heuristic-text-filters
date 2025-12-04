"""Utility functions for text processing"""

import re
import string
from typing import List, Tuple, Dict
from collections import Counter


def clean_text(text: str) -> str:
    """Basic text cleaning"""
    # Normalize whitespace
    text = re.sub(r'\s+', ' ', text)
    # Remove control characters
    text = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f]', '', text)
    return text.strip()


def tokenize_words(text: str) -> List[str]:
    """Simple word tokenization"""
    # Remove punctuation and convert to lowercase
    text = text.lower()
    text = re.sub(r'[^\w\s]', ' ', text)
    words = text.split()
    return [w for w in words if w and len(w) > 0]


def tokenize_sentences(text: str) -> List[str]:
    """Simple sentence tokenization"""
    # Split on sentence-ending punctuation
    sentences = re.split(r'(?<=[.!?])\s+(?=[A-Z])', text)
    # Also handle cases without proper capitalization
    if len(sentences) == 1:
        sentences = re.split(r'[.!?]+\s+', text)    # breaks at double white space
    return [s.strip() for s in sentences if s.strip()]


def count_syllables(word: str) -> int:
    """Estimate syllable count for a word"""
    word = word.lower()
    count = 0
    vowels = 'aeiou'
    prev_was_vowel = False
    
    for char in word:
        is_vowel = char in vowels
        if is_vowel and not prev_was_vowel:
            count += 1
        prev_was_vowel = is_vowel
    
    # Handle silent 'e'
    if word.endswith('e') and count > 1:
        count -= 1
    
    return max(1, count)


def calculate_flesch_reading_ease(text: str) -> float:
    """Calculate Flesch Reading Ease score (0-100, higher = easier)"""
    sentences = tokenize_sentences(text)
    words = tokenize_words(text)
    
    if not sentences or not words:
        return 0.0
    
    total_syllables = sum(count_syllables(w) for w in words)
    avg_sentence_length = len(words) / len(sentences)
    avg_syllables_per_word = total_syllables / len(words)
    
    score = 206.835 - (1.015 * avg_sentence_length) - (84.6 * avg_syllables_per_word)
    return max(0, min(100, score))


def get_word_frequencies(words: List[str]) -> Dict[str, int]:
    """Get word frequency distribution"""
    return dict(Counter(words))


def calculate_type_token_ratio(words: List[str]) -> float:
    """Calculate Type-Token Ratio (lexical diversity)"""
    if not words:
        return 0.0
    unique_words = set(words)
    return len(unique_words) / len(words)


def ngrams(words: List[str], n: int) -> List[Tuple[str, ...]]:
    """Generate n-grams from word list"""
    return [tuple(words[i:i+n]) for i in range(len(words) - n + 1)]


def detect_language(text: str) -> str:
    """Basic language detection (simplified)"""
    # This is a placeholder - use langdetect library for production
    common_english = {'the', 'is', 'at', 'which', 'on', 'a', 'an', 'and', 'or'}
    words = set(tokenize_words(text.lower()))
    english_matches = len(words & common_english)
    
    if english_matches >= 2:
        return 'en'
    return 'unknown'