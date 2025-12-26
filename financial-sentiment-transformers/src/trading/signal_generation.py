"""
Trading Signal Generation
Generate Buy/Sell/Hold signals based on sentiment analysis.
"""

import numpy as np
from typing import Dict, List, Optional
from datetime import datetime


# Trading thresholds as per specification
POSITIVE_THRESHOLD = 0.6  # BUY if positive sentiment > 0.6
NEGATIVE_THRESHOLD = 0.6  # SELL if negative sentiment > 0.6


def generate_signal(sentiment: Dict, 
                   positive_threshold: float = POSITIVE_THRESHOLD,
                   negative_threshold: float = NEGATIVE_THRESHOLD) -> str:
    """
    Generate Buy/Sell/Hold signal based on sentiment score.
    
    Trading Logic:
    - BUY: Positive sentiment score > 0.6
    - SELL: Negative sentiment score > 0.6  
    - HOLD: Neither condition is met
    
    Args:
        sentiment: Sentiment dictionary with positive_score and negative_score
        positive_threshold: Threshold for BUY signal
        negative_threshold: Threshold for SELL signal
        
    Returns:
        Signal string: 'BUY', 'SELL', or 'HOLD'
    """
    positive_score = sentiment.get('positive_score', 0)
    negative_score = sentiment.get('negative_score', 0)
    
    if positive_score > positive_threshold:
        return 'BUY'
    elif negative_score > negative_threshold:
        return 'SELL'
    else:
        return 'HOLD'


def generate_signal_with_confidence(sentiment: Dict) -> Dict:
    """
    Generate signal with additional confidence metrics.
    
    Args:
        sentiment: Sentiment dictionary
        
    Returns:
        Dictionary with signal, confidence, and reasoning
    """
    signal = generate_signal(sentiment)
    
    positive_score = sentiment.get('positive_score', 0)
    negative_score = sentiment.get('negative_score', 0)
    neutral_score = sentiment.get('neutral_score', 0)
    
    # Calculate confidence as the margin above threshold
    if signal == 'BUY':
        confidence = positive_score - POSITIVE_THRESHOLD
        reasoning = f"Positive sentiment ({positive_score:.1%}) exceeds threshold ({POSITIVE_THRESHOLD:.1%})"
    elif signal == 'SELL':
        confidence = negative_score - NEGATIVE_THRESHOLD
        reasoning = f"Negative sentiment ({negative_score:.1%}) exceeds threshold ({NEGATIVE_THRESHOLD:.1%})"
    else:
        # For HOLD, confidence is inverse of how close we are to either threshold
        buy_distance = POSITIVE_THRESHOLD - positive_score
        sell_distance = NEGATIVE_THRESHOLD - negative_score
        confidence = min(buy_distance, sell_distance)
        reasoning = f"Sentiment inconclusive (pos={positive_score:.1%}, neg={negative_score:.1%}, neu={neutral_score:.1%})"
    
    return {
        'signal': signal,
        'confidence': confidence,
        'reasoning': reasoning,
        'sentiment': sentiment
    }


def backtest_signals(
    signals: List[Dict],
    price_changes: List[float]
) -> Dict:
    """
    Backtest trading signals against actual price changes.
    
    Args:
        signals: List of signal dictionaries with 'signal' and 'timestamp'
        price_changes: List of price change percentages corresponding to signals
        
    Returns:
        Dictionary with backtesting metrics
    """
    if len(signals) != len(price_changes):
        raise ValueError("Signals and price_changes must have same length")
    
    # Calculate returns based on signals
    # BUY: gain from positive price change, lose from negative
    # SELL: gain from negative price change, lose from positive
    # HOLD: no position, no return
    
    returns = []
    correct_signals = 0
    
    for signal_dict, price_change in zip(signals, price_changes):
        signal = signal_dict.get('signal', 'HOLD')
        
        if signal == 'BUY':
            # Profit if price goes up
            returns.append(price_change)
            if price_change > 0:
                correct_signals += 1
        elif signal == 'SELL':
            # Profit if price goes down (short position)
            returns.append(-price_change)
            if price_change < 0:
                correct_signals += 1
        else:  # HOLD
            returns.append(0)
    
    # Calculate metrics
    returns_array = np.array(returns)
    accuracy = correct_signals / len(signals) if len(signals) > 0 else 0
    avg_return = np.mean(returns_array)
    std_return = np.std(returns_array)
    
    # Sharpe Ratio (annualized, assuming daily returns)
    # Sharpe = (Mean Return - Risk Free Rate) / Std Dev * sqrt(252)
    # Assuming risk-free rate of 0 for simplicity
    sharpe_ratio = (avg_return / std_return * np.sqrt(252)) if std_return > 0 else 0
    
    return {
        'total_signals': len(signals),
        'buy_signals': sum(1 for s in signals if s.get('signal') == 'BUY'),
        'sell_signals': sum(1 for s in signals if s.get('signal') == 'SELL'),
        'hold_signals': sum(1 for s in signals if s.get('signal') == 'HOLD'),
        'accuracy': accuracy,
        'average_return': avg_return,
        'return_std': std_return,
        'sharpe_ratio': sharpe_ratio,
        'total_return': np.sum(returns_array)
    }


def calculate_sharpe_ratio(
    returns: List[float],
    risk_free_rate: float = 0.0,
    periods_per_year: int = 252
) -> float:
    """
    Calculate Sharpe Ratio for a series of returns.
    
    Args:
        returns: List of period returns
        risk_free_rate: Risk-free rate (annualized)
        periods_per_year: Number of periods per year (252 for daily, 12 for monthly)
        
    Returns:
        Sharpe Ratio
    """
    if not returns or len(returns) == 0:
        return 0.0
    
    returns_array = np.array(returns)
    excess_returns = returns_array - (risk_free_rate / periods_per_year)
    
    mean_excess = np.mean(excess_returns)
    std_excess = np.std(excess_returns)
    
    if std_excess == 0:
        return 0.0
    
    sharpe = (mean_excess / std_excess) * np.sqrt(periods_per_year)
    return sharpe


def create_signal_history() -> List[Dict]:
    """
    Initialize empty signal history.
    
    Returns:
        Empty list for storing signals
    """
    return []


def add_signal_to_history(
    history: List[Dict],
    signal: str,
    sentiment: Dict,
    symbol: str,
    timestamp: Optional[datetime] = None
) -> List[Dict]:
    """
    Add a signal to the history.
    
    Args:
        history: Signal history list
        signal: 'BUY', 'SELL', or 'HOLD'
        sentiment: Sentiment dictionary
        symbol: Stock symbol
        timestamp: When signal was generated
        
    Returns:
        Updated history
    """
    if timestamp is None:
        timestamp = datetime.now()
    
    history.append({
        'timestamp': timestamp,
        'symbol': symbol,
        'signal': signal,
        'sentiment': sentiment,
        'positive_score': sentiment.get('positive_score', 0),
        'negative_score': sentiment.get('negative_score', 0),
        'neutral_score': sentiment.get('neutral_score', 0)
    })
    
    return history
