"""
FinBERT Model Management
Handles loading and caching of the ProsusAI/finbert model.
"""

from transformers import AutoTokenizer, AutoModelForSequenceClassification
import torch
from typing import Tuple, Optional


# Global model cache to avoid reloading
_MODEL_CACHE = {}


def load_finbert_model(
    model_name: str = "ProsusAI/finbert",
    device: Optional[str] = None,
    use_cache: bool = True
) -> Tuple[AutoTokenizer, AutoModelForSequenceClassification]:
    """
    Load the FinBERT model and tokenizer.
    
    Args:
        model_name: HuggingFace model identifier
        device: Device to load model on ('cuda', 'cpu', or None for auto-detect)
        use_cache: Whether to use cached model if available
        
    Returns:
        Tuple of (tokenizer, model)
    """
    # Check cache
    if use_cache and model_name in _MODEL_CACHE:
        print(f"Using cached model: {model_name}")
        return _MODEL_CACHE[model_name]
    
    # Determine device
    if device is None:
        device = "cuda" if torch.cuda.is_available() else "cpu"
    
    print(f"Loading FinBERT model: {model_name} on {device}")
    
    try:
        # Load tokenizer
        tokenizer = AutoTokenizer.from_pretrained(model_name)
        
        # Load model
        model = AutoModelForSequenceClassification.from_pretrained(model_name)
        model = model.to(device)
        model.eval()  # Set to evaluation mode
        
        # Cache the model
        if use_cache:
            _MODEL_CACHE[model_name] = (tokenizer, model)
        
        print(f"Model loaded successfully on {device}")
        return tokenizer, model
        
    except Exception as e:
        print(f"Error loading model {model_name}: {str(e)}")
        raise


def get_model_device(model: AutoModelForSequenceClassification) -> str:
    """
    Get the device the model is currently on.
    
    Args:
        model: The model to check
        
    Returns:
        Device string ('cuda' or 'cpu')
    """
    return next(model.parameters()).device.type


def get_model_labels(model: AutoModelForSequenceClassification) -> dict:
    """
    Get label mapping for the sentiment model.
    
    Args:
        model: The loaded model
        
    Returns:
        Dictionary mapping label IDs to names
    """
    # FinBERT typically uses: 0=positive, 1=negative, 2=neutral
    # But we should check the config
    if hasattr(model.config, 'id2label'):
        return model.config.id2label
    else:
        # Default FinBERT mapping
        return {0: 'positive', 1: 'negative', 2: 'neutral'}
