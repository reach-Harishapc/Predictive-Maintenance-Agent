from typing import Dict, List
from datetime import datetime, timedelta

def prioritize_maintenance(assets: List[Dict]) -> List[Dict]:
    """
    Prioritize assets for maintenance based on failure risk and criticality.
    
    Args:
        assets: List of asset dicts with predictions
    
    Returns:
        Sorted list of maintenance priorities
    """
    priorities = []
    
    for asset in assets:
        # Calculate priority score (higher = more urgent)
        failure_prob = asset.get('failure_probability', 0)
        health_pct = asset.get('health_percentage', 100)
        criticality = asset.get('criticality', 5)  # 1-10 scale
        
        # Priority formula
        priority_score = (
            failure_prob * 40 +
            (100 - health_pct) * 30 +
            criticality * 3
        )
        
        priorities.append({
            **asset,
            'priority_score': round(priority_score, 2),
            'rank': 0  # Will be set after sorting
        })
    
    # Sort by priority score
    priorities.sort(key=lambda x: x['priority_score'], reverse=True)
    
    # Assign ranks
    for idx, item in enumerate(priorities):
        item['rank'] = idx + 1
    
    return priorities

def recommend_maintenance_type(failure_prob: float, rul_days: float) -> str:
    """Recommend maintenance type based on predictions."""
    if failure_prob >= 0.75 or rul_days < 30:
        return "Immediate Corrective Maintenance Required"
    elif failure_prob >= 0.50 or rul_days < 90:
        return "Predictive Maintenance Recommended (Schedule within 2 weeks)"
    elif failure_prob >= 0.25 or rul_days < 180:
        return "Preventive Maintenance Suggested (Schedule within 1 month)"
    else:
        return "Continue Monitoring (Maintenance not urgent)"

def calculate_cost_benefit(failure_prob: float, maintenance_cost: float = 1000, failure_cost: float = 10000) -> Dict:
    """
    Calculate cost-benefit of performing maintenance now vs. risking failure.
    
    Args:
        failure_prob: Probability of failure
        maintenance_cost: Cost of planned maintenance
        failure_cost: Cost of unplanned failure (downtime + repair)
    
    Returns:
        Cost-benefit analysis
    """
    expected_failure_cost = failure_prob * failure_cost
    savings = expected_failure_cost - maintenance_cost
    roi = (savings / maintenance_cost) * 100 if maintenance_cost > 0 else 0
    
    recommendation = "Perform Maintenance" if savings > 0 else "Monitor - Maintenance not cost-effective yet"
    
    return {
        'maintenance_cost': maintenance_cost,
        'expected_failure_cost': round(expected_failure_cost, 2),
        'potential_savings': round(savings, 2),
        'roi_percentage': round(roi, 1),
        'recommendation': recommendation
    }

def schedule_maintenance_window(asset_name: str, priority_rank: int, rul_days: float) -> Dict:
    """Suggest optimal maintenance window."""
    now = datetime.now()
    
    if priority_rank <= 3:
        # High priority - schedule ASAP
        window_start = now + timedelta(days=1)
        window_end = now + timedelta(days=7)
        urgency = "Urgent"
    elif priority_rank <= 10:
        # Medium priority - schedule within 2-4 weeks
        window_start = now + timedelta(days=7)
        window_end = now + timedelta(days=28)
        urgency = "Medium"
    else:
        # Low priority - schedule within 1-2 months
        window_start = now + timedelta(days=14)
        window_end = now + timedelta(days=60)
        urgency = "Low"
    
    return {
        'asset_name': asset_name,
        'urgency': urgency,
        'window_start': window_start.strftime('%Y-%m-%d'),
        'window_end': window_end.strftime('%Y-%m-%d'),
        'recommended_date': window_start.strftime('%Y-%m-%d')
    }
