from flask import Flask, render_template, jsonify
from database import maintenance_db
from failure_predictor import failure_predictor
from rul_estimator import estimate_rul
from maintenance_scheduler import prioritize_maintenance, recommend_maintenance_type

app = Flask(__name__)

@app.route('/')
def index():
    """Main maintenance dashboard."""
    return render_template('dashboard.html')

@app.route('/api/assets')
def get_assets():
    """API endpoint for all assets with predictions."""
    try:
        assets = maintenance_db.get_all_assets()
        
        # Add predictions to each asset
        enriched_assets = []
        for asset in assets:
            prob, risk_level = failure_predictor.predict_failure(asset)
            rul_data = estimate_rul(asset)
            maintenance_type = recommend_maintenance_type(prob, rul_data['rul_days'])
            
            enriched_assets.append({
                **asset,
                'failure_probability': round(prob, 3),
                'risk_level': risk_level,
                **rul_data,
                'maintenance_recommendation': maintenance_type
            })
        
        # Prioritize
        prioritized = prioritize_maintenance(enriched_assets)
        
        return jsonify({'assets': prioritized})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/asset/<int:asset_id>')
def get_asset_detail(asset_id):
    """API endpoint for detailed asset analysis."""
    try:
        asset = maintenance_db.get_asset(asset_id)
        if not asset:
            return jsonify({'error': 'Asset not found'}), 404
        
        prob, risk_level = failure_predictor.predict_failure(asset)
        rul_data = estimate_rul(asset)
        maintenance_type = recommend_maintenance_type(prob, rul_data['rul_days'])
        
        return jsonify({
            **asset,
            'failure_probability': round(prob, 3),
            'risk_level': risk_level,
            **rul_data,
            'maintenance_recommendation': maintenance_type
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5010)
