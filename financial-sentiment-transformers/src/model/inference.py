"""
Sentiment Inference Module
Handles prediction logic for financial sentiment analysis using FinBERT.
"""

import torch
import numpy as np
from typing import Union, List, Dict
from .finbert_model import load_finbert_model, get_model_device


def predict_sentiment(
    text: Union[str, List[str]],
    tokenizer=None,
    model=None,
    return_all_scores: bool = False
) -> Union[Dict, List[Dict]]:
    """
    Predict sentiment for given text(s) using FinBERT.
    
    Args:
        text: Single text string or list of strings
        tokenizer: Pre-loaded tokenizer (will load if None)
        model: Pre-loaded model (will load if None)
        return_all_scores: If True, return scores for all labels
        
    Returns:
        Dictionary or list of dictionaries containing:
        - label: predicted sentiment (positive/negative/neutral)
        - score: confidence score for predicted label
        - scores: all label scores (if return_all_scores=True)
    """
    # Load model if not provided
    if tokenizer is None or model is None:
        tokenizer, model = load_finbert_model()
    
    # Handle single vs batch input
    is_single = isinstance(text, str)
    texts = [text] if is_single else text
    
    # Prepare inputs
    inputs = tokenizer(
        texts,
        return_tensors="pt",
        padding=True,
        truncation=True,
        max_length=512
    )
    
    # Move to same device as model
    device = get_model_device(model)
    inputs = {k: v.to(device) for k, v in inputs.items()}
    
    # Predict
    with torch.no_grad():
        outputs = model(**inputs)
    
    # Calculate probabilities
    probabilities = torch.nn.functional.softmax(outputs.logits, dim=-1)
    probabilities = probabilities.cpu().numpy()
    
    # Get label names (FinBERT: 0=positive, 1=negative, 2=neutral)
    label_names = ['positive', 'negative', 'neutral']
    
    # Process results
    results = []
    for probs in probabilities:
        predicted_idx = np.argmax(probs)
        result = {
            'label': label_names[predicted_idx],
            'score': float(probs[predicted_idx]),
            'positive_score': float(probs[0]),
            'negative_score': float(probs[1]),
            'neutral_score': float(probs[2])
        }
        
        if return_all_scores:
            result['all_scores'] = {
                label_names[i]: float(probs[i]) for i in range(len(label_names))
            }
        
        results.append(result)
    
    return results[0] if is_single else results


def predict_sentiment_batch(
    texts: List[str],
    tokenizer=None,
    model=None,
    batch_size: int = 8
) -> List[Dict]:
    """
    Process texts in batches for efficiency.
    
    Args:
        texts: List of text strings
        tokenizer: Pre-loaded tokenizer
        model: Pre-loaded model
        batch_size: Number of texts to process at once
        
    Returns:
        List of prediction dictionaries
    """
    # Load model if not provided
    if tokenizer is None or model is None:
        tokenizer, model = load_finbert_model()
    
    all_results = []
    
    # Process in batches
    for i in range(0, len(texts), batch_size):
        batch = texts[i:i + batch_size]
        results = predict_sentiment(batch, tokenizer, model)
        all_results.extend(results)
    
    return all_results


def analyze_news_articles(
    articles: List[Dict],
    tokenizer=None,
    model=None,
    text_field: str = 'summary'
) -> List[Dict]:
    """
    Analyze sentiment for a list of news articles.
    
    Args:
        articles: List of article dictionaries
        tokenizer: Pre-loaded tokenizer
        model: Pre-loaded model
        text_field: Field name containing text to analyze
        
    Returns:
        Articles with added sentiment information
    """
    # Load model if not provided
    if tokenizer is None or model is None:
        tokenizer, model = load_finbert_model()
    
    # Extract texts
    texts = [article.get(text_field, '') for article in articles]
    
    # Predict sentiments in batches for efficiency
    sentiments = predict_sentiment_batch(texts, tokenizer, model, batch_size=8)
    
    # Add sentiment to articles
    for article, sentiment in zip(articles, sentiments):
        article['sentiment'] = sentiment
    
    return articles


def get_overall_sentiment(
    sentiments: List[Dict],
    method: str = 'weighted_average'
) -> Dict:
    """
    Calculate overall sentiment from multiple predictions.
    
    Args:
        sentiments: List of sentiment prediction dictionaries
        method: Aggregation method ('weighted_average', 'majority_vote', 'average')
        
    Returns:
        Aggregated sentiment dictionary
    """
    if not sentiments:
        return {
            'label': 'neutral',
            'score': 0.0,
            'positive_score': 0.0,
            'negative_score': 0.0,
            'neutral_score': 0.0
        }
    
    if method == 'weighted_average':
        # Weight by confidence scores
        total_positive = sum(s['positive_score'] * s['score'] for s in sentiments)
        total_negative = sum(s['negative_score'] * s['score'] for s in sentiments)
        total_neutral = sum(s['neutral_score'] * s['score'] for s in sentiments)
        total_weight = sum(s['score'] for s in sentiments)
        
        if total_weight > 0:
            avg_positive = total_positive / total_weight
            avg_negative = total_negative / total_weight
            avg_neutral = total_neutral / total_weight
        else:
            avg_positive = avg_negative = avg_neutral = 1/3
            
    elif method == 'average':
        # Simple average
        avg_positive = np.mean([s['positive_score'] for s in sentiments])
        avg_negative = np.mean([s['negative_score'] for s in sentiments])
        avg_neutral = np.mean([s['neutral_score'] for s in sentiments])
        
    elif method == 'majority_vote':
        # Count votes
        from collections import Counter
        labels = [s['label'] for s in sentiments]
        most_common = Counter(labels).most_common(1)[0]
        
        return {
            'label': most_common[0],
            'score': most_common[1] / len(labels),
            'count': most_common[1],
            'total': len(labels)
        }
    
    else:
        raise ValueError(f"Unknown aggregation method: {method}")
    
    # Determine overall label
    scores = {
        'positive': avg_positive,
        'negative': avg_negative,
        'neutral': avg_neutral
    }
    overall_label = max(scores, key=scores.get)
    
    return {
        'label': overall_label,
        'score': scores[overall_label],
        'positive_score': avg_positive,
        'negative_score': avg_negative,
        'neutral_score': avg_neutral
    }
