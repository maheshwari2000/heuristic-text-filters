"""Configuration for Text Quality Filter"""

from dataclasses import dataclass, field
from typing import Dict, List


@dataclass
class QualityConfig:
    """Configuration settings for quality filtering"""
    
    # Overall threshold
    min_overall_score: float = 0.6
    
    # Component weights (should sum to 1.0)
    weights: Dict[str, float] = field(default_factory=lambda: {
        'grammar': 0.25,
        'coherence': 0.25,
        'information_density': 0.25,
        'quality_patterns': 0.25
    })
    
    # Minimum text length (characters)
    min_text_length: int = 50
    max_text_length: int = 100000
    
    # Grammar settings
    max_grammar_errors_per_100_words: float = 5.0
    
    # Coherence settings
    min_sentences_for_coherence: int = 2
    
    # Information density settings
    min_unique_word_ratio: float = 0.3
    max_stopword_ratio: float = 0.6
    
    # Use advanced NLP (requires additional dependencies)
    use_advanced_nlp: bool = False
    
    # Batch processing
    batch_size: int = 100


# High-quality content indicators
QUALITY_INDICATORS = [
    r'\b(research|study|analysis|evidence|data)\b',
    r'\b(according to|based on|suggests|indicates|demonstrates)\b',
    r'\b(specifically|particularly|notably|significantly)\b',
    r'\b(therefore|consequently|furthermore|moreover|however)\b',
    r'\b(methodology|approach|framework|theory|concept)\b',
    r'\b(percent|percentage|\d+%)\b',
    r'\b(figure|table|chart|graph)\s+\d+',
    r'\b(conclusion|summary|findings|results)\b',
]

# Low-quality content patterns
LOW_QUALITY_PATTERNS = [
    r'(.)\1{4,}',  # Repeated characters (aaaaa)
    r'\b(\w+)(\s+\1){2,}\b',  # Word repeated 3+ times
    r'[!?]{3,}',  # Excessive punctuation
    r'[A-Z\s]{20,}',  # Long stretches of caps
    r'(?:buy\s+now|click\s+here|act\s+now|limited\s+offer)',  # Spam
    r'(?:https?://\S+\s*){3,}',  # Multiple URLs
    r'[^\x00-\x7F]{10,}',  # Long non-ASCII sequences
    r'(?:\$\$\$|\*\*\*|###)',  # Spam markers
]

# Transition words for coherence checking
TRANSITION_WORDS = {
    'addition': ['also', 'furthermore', 'moreover', 'additionally', 'besides', 
                 'in addition', 'as well as'],
    'contrast': ['however', 'nevertheless', 'although', 'whereas', 'but', 
                 'on the other hand', 'conversely', 'despite'],
    'cause_effect': ['because', 'since', 'therefore', 'consequently', 'thus',
                     'as a result', 'hence', 'due to'],
    'sequence': ['first', 'second', 'third', 'then', 'finally', 'next',
                 'subsequently', 'previously'],
    'example': ['for example', 'for instance', 'such as', 'specifically',
                'to illustrate', 'namely'],
    'conclusion': ['in conclusion', 'to summarize', 'overall', 'in summary',
                   'to conclude', 'ultimately']
}

# Common English stop words
STOP_WORDS = {
    'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
    'of', 'with', 'by', 'from', 'as', 'is', 'was', 'are', 'were', 'been',
    'be', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would',
    'could', 'should', 'may', 'might', 'must', 'shall', 'can', 'need',
    'it', 'its', 'this', 'that', 'these', 'those', 'i', 'me', 'my',
    'we', 'our', 'you', 'your', 'he', 'him', 'his', 'she', 'her',
    'they', 'them', 'their', 'what', 'which', 'who', 'whom', 'where',
    'when', 'why', 'how', 'all', 'each', 'every', 'both', 'few', 'more',
    'most', 'other', 'some', 'such', 'no', 'not', 'only', 'same', 'so',
    'than', 'too', 'very', 'just', 'about', 'into', 'through', 'during',
    'before', 'after', 'above', 'below', 'between', 'under', 'again',
    'further', 'then', 'once', 'here', 'there', 'any', 'if', 'because',
    'while', 'although', 'though', 'unless', 'until', 'whether'
}