"""
Text Preprocessing for Financial Sentiment Analysis
Minimal cleaning to preserve financial context and terminology.
"""

import re
from typing import Union, List


def clean_text(text: Union[str, List[str]]) -> Union[str, List[str]]:
    """
    Clean and preprocess text for FinBERT.
    Uses MINIMAL cleaning to preserve financial context.
    
    Args:
        text: Single text string or list of strings
        
    Returns:
        Cleaned text in the same format as input
    """
    if isinstance(text, list):
        return [clean_text(t) for t in text]
    
    if not isinstance(text, str):
        return ""
    
    # Remove HTML tags
    text = re.sub(r'<[^>]+>', '', text)
    
    # Remove URLs but keep domain names that might be relevant (e.g., "according to reuters.com")
    text = re.sub(r'https?://\S+', '', text)
    
    # Remove excessive whitespace while preserving single spaces
    text = re.sub(r'\s+', ' ', text).strip()
    
    # Remove special characters but KEEP financial symbols: $, %, numbers, periods, commas
    # Also preserve minus signs for negative numbers
    text = re.sub(r'[^\w\s$%.,\-]', '', text)
    
    # Normalize multiple periods (ellipsis) but keep decimal points
    text = re.sub(r'\.{2,}', '.', text)
    
    return text


def prepare_for_inference(text: str, max_length: int = 512) -> str:
    """
    Prepare text for model inference.
    
    Args:
        text: Input text
        max_length: Maximum character length (rough estimate before tokenization)
        
    Returns:
        Cleaned and length-limited text
    """
    # Clean the text
    cleaned = clean_text(text)
    
    # Rough truncation if text is too long (tokenizer will handle precise truncation)
    if len(cleaned) > max_length * 4:  # Rough chars-to-tokens ratio
        cleaned = cleaned[:max_length * 4]
    
    return cleaned


def combine_headline_summary(headline: str, summary: str, separator: str = " | ") -> str:
    """
    Combine headline and summary for joint analysis.
    
    Args:
        headline: Article headline
        summary: Article summary/body
        separator: Separator between headline and summary
        
    Returns:
        Combined text
    """
    headline_clean = clean_text(headline)
    summary_clean = clean_text(summary)
    
    return f"{headline_clean}{separator}{summary_clean}"
