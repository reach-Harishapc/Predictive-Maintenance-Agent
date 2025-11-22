from typing import Dict

def estimate_rul(asset_data: Dict) -> Dict:
    """
    Estimate Remaining Useful Life (RUL) for an asset.
    
    Uses a simplified degradation model based on operating hours and age.
    
    Args:
        asset_data: Dict with asset information
    
    Returns:
        Dict with RUL estimates
    """
    # Expected lifespan assumptions (simplified)
    expected_lifespan_hours = {
        'Motor': 40000,
        'Pump': 30000,
        'Conveyor': 50000,
        'Compressor': 35000,
        'Robot Arm': 45000
    }
    
    asset_type = asset_data.get('type', 'Motor')
    max_hours = expected_lifespan_hours.get(asset_type, 40000)
    
    operating_hours = asset_data['operating_hours']
    age_years = asset_data['age_years']
    
    # Calculate RUL based on operating hours
    remaining_hours = max(0, max_hours - operating_hours)
    
    # Adjust for age (older assets degrade faster)
    age_factor = max(0.5, 1 - (age_years / 20) * 0.5)
    adjusted_rul_hours = remaining_hours * age_factor
    
    # Adjust for maintenance history
    maintenance_factor = min(1.2, 1 + (asset_data['maintenance_count'] / 100))
    final_rul_hours = adjusted_rul_hours * maintenance_factor
    
    # Convert to days (assuming 24/7 operation)
    rul_days = final_rul_hours / 24
    
    # Determine health status
    health_percentage = (final_rul_hours / max_hours) * 100
    
    if health_percentage > 70:
        health_status = "Good"
    elif health_percentage > 40:
        health_status = "Fair"
    elif health_percentage > 20:
        health_status = "Poor"
    else:
        health_status = "Critical"
    
    return {
        'rul_hours': round(final_rul_hours, 0),
        'rul_days': round(rul_days, 0),
        'health_percentage': round(health_percentage, 1),
        'health_status': health_status,
        'estimated_eol_date': f"In {int(rul_days)} days"
    }
