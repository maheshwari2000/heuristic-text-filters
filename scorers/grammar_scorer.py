"""Grammar Scoring Module"""

import re
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass


@dataclass
class GrammarResult:
    score: float
    error_count: int
    error_rate: float
    errors: List[Dict]
    details: Dict


class GrammarScorer:
    """
    Evaluates grammatical correctness of text.
    
    Uses both rule-based checks and optionally language_tool_python
    for comprehensive grammar analysis.
    """
    
    def __init__(self, use_language_tool: bool = False):
        self.use_language_tool = use_language_tool
        self.language_tool = None
        
        if use_language_tool:
            try:
                import language_tool_python
                self.language_tool = language_tool_python.LanguageTool('en-US')
            except ImportError:
                print("Warning: language_tool_python not installed. Using basic checks.")
        
        # Common grammar error patterns
        self.error_patterns = [
            # Double words
            (r'\b(\w+)\s+\1\b', 'repeated_word', 0.5),
            # Missing space after punctuation
            (r'[.!?][A-Za-z]', 'missing_space_after_punctuation', 0.3),
            # Multiple spaces
            (r'  +', 'multiple_spaces', 0.1),
            # Missing capitalization at sentence start
            (r'(?<=[.!?]\s)[a-z]', 'missing_capitalization', 0.3),
            # Common misspellings
            (r'\b(teh|recieve|occured|seperate|definately)\b', 'common_misspelling', 0.5),
            # Wrong article usage (simplified)
            (r'\ba\s+[aeiou]', 'wrong_article_a_an', 0.3),
            # Double punctuation
            (r'[.!?]{2,}(?![.!?"])', 'double_punctuation', 0.2),
            # Spacing around punctuation
            (r'\s+[,;:]', 'space_before_punctuation', 0.2),
        ]
        
        # Subject-verb agreement patterns (simplified)
        self.sv_patterns = [
            (r'\b(he|she|it)\s+(are|were|have)\b', 'subject_verb_disagreement'),
            (r'\b(they|we)\s+(is|was|has)\b', 'subject_verb_disagreement'),
            (r'\b(I)\s+(is|are|has)\b', 'subject_verb_disagreement'),
        ]
    
    def score(self, text: str) -> GrammarResult:
        """
        Score the grammatical correctness of text.
        
        Returns:
            GrammarResult with score between 0 and 1
        """
        if not text or len(text.strip()) < 10:
            return GrammarResult(
                score=0.0,
                error_count=0,
                error_rate=0.0,
                errors=[],
                details={'message': 'Text too short for analysis'}
            )
        
        errors = []
        
        # Use language_tool if available
        if self.language_tool:
            lt_errors = self._check_with_language_tool(text)
            errors.extend(lt_errors)
        else:
            # Use rule-based checking
            rule_errors = self._check_with_rules(text)
            errors.extend(rule_errors)
        
        # Additional checks
        additional_errors = self._additional_checks(text)
        errors.extend(additional_errors)
        
        # Calculate score
        words = text.split()
        word_count = len(words)
        
        # Weight errors by severity
        weighted_error_count = sum(e.get('weight', 1.0) for e in errors)
        error_rate = (weighted_error_count / max(word_count, 1)) * 100
        
        # Convert to score (0-1), where fewer errors = higher score
        # Target: less than 2 errors per 100 words = score of 1.0
        score = max(0, 1 - (error_rate / 10))
        
        return GrammarResult(
            score=score,
            error_count=len(errors),
            error_rate=error_rate,
            errors=errors[:20],  # Limit stored errors
            details={
                'word_count': word_count,
                'weighted_error_count': weighted_error_count,
                'checks_performed': 'language_tool' if self.language_tool else 'rule_based'
            }
        )
    
    def _check_with_language_tool(self, text: str) -> List[Dict]:
        """Check grammar using language_tool_python"""
        errors = []
        matches = self.language_tool.check(text)
        
        for match in matches:
            errors.append({
                'type': match.ruleId,
                'message': match.message,
                'context': match.context,
                'offset': match.offset,
                'length': match.errorLength,
                'replacements': match.replacements[:3] if match.replacements else [],
                'weight': self._get_error_weight(match.ruleId)
            })
        
        return errors
    
    def _check_with_rules(self, text: str) -> List[Dict]:
        """Check grammar using rule-based patterns"""
        errors = []
        
        for pattern, error_type, weight in self.error_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                errors.append({
                    'type': error_type,
                    'message': f'Potential issue: {error_type.replace("_", " ")}',
                    'context': text[max(0, match.start()-20):match.end()+20],
                    'offset': match.start(),
                    'length': match.end() - match.start(),
                    'weight': weight
                })
        
        # Check subject-verb agreement
        for pattern, error_type in self.sv_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                errors.append({
                    'type': error_type,
                    'message': 'Possible subject-verb disagreement',
                    'context': text[max(0, match.start()-10):match.end()+10],
                    'offset': match.start(),
                    'weight': 0.7
                })
        
        return errors
    
    def _additional_checks(self, text: str) -> List[Dict]:
        """Additional grammar and style checks"""
        errors = []
        
        # Check sentence structure
        sentences = re.split(r'[.!?]+', text)
        for i, sentence in enumerate(sentences):
            sentence = sentence.strip()
            if not sentence:
                continue
            
            # Very short sentences (might be fragments)
            words_in_sentence = sentence.split()
            if len(words_in_sentence) < 3 and len(words_in_sentence) > 0:
                if not any(c in sentence for c in ['!', '?']):
                    errors.append({
                        'type': 'possible_fragment',
                        'message': 'Possible sentence fragment',
                        'context': sentence,
                        'weight': 0.3
                    })
            
            # Very long sentences (potential run-on)
            if len(words_in_sentence) > 50:
                errors.append({
                    'type': 'possible_runon',
                    'message': 'Possibly too long sentence (run-on)',
                    'context': sentence[:100] + '...',
                    'weight': 0.4
                })
        
        # Check for unbalanced quotes/parentheses
        if text.count('"') % 2 != 0:
            errors.append({
                'type': 'unbalanced_quotes',
                'message': 'Unbalanced quotation marks',
                'weight': 0.5
            })
        
        if text.count('(') != text.count(')'):
            errors.append({
                'type': 'unbalanced_parentheses',
                'message': 'Unbalanced parentheses',
                'weight': 0.5
            })
        
        return errors
    
    def _get_error_weight(self, rule_id: str) -> float:
        """Get weight for different error types"""
        severe_errors = {'MORFOLOGIK_RULE_EN_US', 'UPPERCASE_SENTENCE_START'}
        moderate_errors = {'COMMA_PARENTHESIS_WHITESPACE', 'WHITESPACE_RULE'}
        
        if rule_id in severe_errors:
            return 1.0
        elif rule_id in moderate_errors:
            return 0.3
        else:
            return 0.5