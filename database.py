import sqlite3
from datetime import datetime
from typing import Dict, List, Optional
import random

class MaintenanceDatabase:
    def __init__(self, db_path: str = "maintenance.db"):
        self.db_path = db_path
        self.init_database()
        self._create_sample_assets()
    
    def init_database(self):
        """Initialize the database with required tables."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Create assets table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS assets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                type TEXT NOT NULL,
                age_years INTEGER,
                operating_hours INTEGER,
                avg_temperature REAL,
                avg_vibration REAL,
                maintenance_count INTEGER,
                days_since_maintenance INTEGER,
                criticality INTEGER,
                last_maintenance_date TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create predictions table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS predictions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                asset_id INTEGER,
                failure_probability REAL,
                risk_level TEXT,
                rul_days INTEGER,
                health_percentage REAL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (asset_id) REFERENCES assets(id)
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def _create_sample_assets(self):
        """Create sample assets if none exist."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT COUNT(*) FROM assets')
        if cursor.fetchone()[0] == 0:
            sample_assets = [
                ('Motor-A1', 'Motor', 5, 25000, 78, 0.55, 12, 45, 9),
                ('Pump-B2', 'Pump', 8, 22000, 82, 0.68, 8, 120, 8),
                ('Conveyor-C3', 'Conveyor', 3, 15000, 72, 0.42, 15, 30, 7),
                ('Compressor-D4', 'Compressor', 10, 28000, 88, 0.75, 5, 180, 10),
                ('Robot-E5', 'Robot Arm', 6, 32000, 75, 0.48, 10, 60, 9)
            ]
            
            for asset in sample_assets:
                cursor.execute('''
                    INSERT INTO assets (name, type, age_years, operating_hours, 
                                      avg_temperature, avg_vibration, maintenance_count,
                                      days_since_maintenance, criticality)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', asset)
            
            conn.commit()
        
        conn.close()
    
    def get_all_assets(self) -> List[Dict]:
        """Get all assets."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM assets')
        rows = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in rows]
    
    def get_asset(self, asset_id: int) -> Optional[Dict]:
        """Get asset by ID."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM assets WHERE id = ?', (asset_id,))
        row = cursor.fetchone()
        conn.close()
        
        return dict(row) if row else None
    
    def log_prediction(self, data: Dict) -> int:
        """Log a failure prediction."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO predictions (asset_id, failure_probability, risk_level, 
                                   rul_days, health_percentage)
            VALUES (?, ?, ?, ?, ?)
        ''', (
            data['asset_id'],
            data['failure_probability'],
            data['risk_level'],
            data['rul_days'],
            data['health_percentage']
        ))
        
        pred_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return pred_id
    
    def get_recent_predictions(self, asset_id: int = None, limit: int = 20) -> List[Dict]:
        """Get recent predictions."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        if asset_id:
            cursor.execute('''
                SELECT * FROM predictions 
                WHERE asset_id = ? 
                ORDER BY created_at DESC 
                LIMIT ?
            ''', (asset_id, limit))
        else:
            cursor.execute('''
                SELECT * FROM predictions 
                ORDER BY created_at DESC 
                LIMIT ?
            ''', (limit,))
        
        rows = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in rows]

# Global database instance
maintenance_db = MaintenanceDatabase()
