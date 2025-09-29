import sqlite3
import json
import pandas as pd
from datetime import datetime, timedelta
import threading
from contextlib import contextmanager

class DatabaseManager:
    """
    Database manager for traffic management system
    Handles vehicle detection data, violations, signal timing, and analytics
    """
    
    def __init__(self, db_path='traffic_management.db'):
        self.db_path = db_path
        self.lock = threading.Lock()
        self.initialize_database()
    
    def initialize_database(self):
        """Initialize database with all required tables"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Vehicle detections table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS vehicle_detections (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    vehicle_type TEXT NOT NULL,
                    direction TEXT NOT NULL,
                    confidence REAL NOT NULL,
                    bbox_x INTEGER,
                    bbox_y INTEGER,
                    bbox_width INTEGER,
                    bbox_height INTEGER,
                    weather_condition TEXT,
                    camera_id TEXT DEFAULT 'CAM_001'
                )
            ''')
            
            # Traffic violations table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS traffic_violations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    violation_type TEXT NOT NULL,
                    description TEXT,
                    vehicle_type TEXT,
                    location_x INTEGER,
                    location_y INTEGER,
                    fine_amount INTEGER,
                    penalty_points INTEGER,
                    severity TEXT,
                    evidence_data TEXT,
                    status TEXT DEFAULT 'detected'
                )
            ''')
            
            # Signal timing history table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS signal_timing (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    north_south_state TEXT NOT NULL,
                    east_west_state TEXT NOT NULL,
                    cycle_time INTEGER,
                    north_south_density REAL,
                    east_west_density REAL,
                    emergency_active BOOLEAN DEFAULT 0,
                    manual_override BOOLEAN DEFAULT 0
                )
            ''')
            
            # Emergency overrides table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS emergency_overrides (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    activation_time DATETIME DEFAULT CURRENT_TIMESTAMP,
                    completion_time DATETIME,
                    emergency_type TEXT NOT NULL,
                    direction TEXT,
                    confidence REAL,
                    duration INTEGER,
                    manual_activation BOOLEAN DEFAULT 0,
                    priority INTEGER
                )
            ''')
            
            # Traffic flow analytics table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS traffic_flow (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    direction TEXT NOT NULL,
                    vehicle_count INTEGER,
                    avg_speed REAL,
                    density_percentage REAL,
                    queue_length INTEGER,
                    flow_rate REAL
                )
            ''')
            
            # System performance table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS system_performance (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    metric_name TEXT NOT NULL,
                    metric_value REAL,
                    unit TEXT,
                    category TEXT
                )
            ''')
            
            # Weather conditions table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS weather_conditions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    condition TEXT NOT NULL,
                    visibility_km REAL,
                    impact_factor REAL,
                    description TEXT
                )
            ''')
            
            conn.commit()
            print("✅ Database initialized successfully")
    
    @contextmanager
    def get_connection(self):
        """Get database connection with proper locking"""
        with self.lock:
            conn = sqlite3.connect(self.db_path, timeout=30)
            conn.row_factory = sqlite3.Row  # Enable dict-like access
            try:
                yield conn
            finally:
                conn.close()
    
    def insert_vehicle_detection(self, vehicle_data):
        """Insert vehicle detection record"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO vehicle_detections 
                    (vehicle_type, direction, confidence, bbox_x, bbox_y, bbox_width, bbox_height, weather_condition)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    vehicle_data['class_name'],
                    vehicle_data.get('direction', 'unknown'),
                    vehicle_data['confidence'],
                    vehicle_data['bbox'][0],
                    vehicle_data['bbox'][1],
                    vehicle_data['bbox'][2],
                    vehicle_data['bbox'][3],
                    vehicle_data.get('weather_condition', 'clear')
                ))
                conn.commit()
                return cursor.lastrowid
        except Exception as e:
            print(f"Error inserting vehicle detection: {e}")
            return None
    
    def insert_violation(self, violation_data):
        """Insert traffic violation record"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO traffic_violations 
                    (violation_type, description, vehicle_type, location_x, location_y, 
                     fine_amount, penalty_points, severity, evidence_data)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    violation_data['type'],
                    violation_data['description'],
                    violation_data['vehicle']['class_name'],
                    violation_data['location'][0],
                    violation_data['location'][1],
                    violation_data['fine_amount'],
                    violation_data['penalty_points'],
                    violation_data['severity'],
                    json.dumps(violation_data.get('evidence', {}))
                ))
                conn.commit()
                return cursor.lastrowid
        except Exception as e:
            print(f"Error inserting violation: {e}")
            return None
    
    def insert_signal_timing(self, timing_data):
        """Insert signal timing record"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO signal_timing 
                    (north_south_state, east_west_state, cycle_time, north_south_density, 
                     east_west_density, emergency_active, manual_override)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', (
                    timing_data['north_south'],
                    timing_data['east_west'],
                    timing_data['countdown'],
                    timing_data.get('north_south_density', 0),
                    timing_data.get('east_west_density', 0),
                    timing_data.get('emergency_active', False),
                    timing_data.get('manual_override', False)
                ))
                conn.commit()
                return cursor.lastrowid
        except Exception as e:
            print(f"Error inserting signal timing: {e}")
            return None
    
    def insert_emergency_override(self, emergency_data):
        """Insert emergency override record"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO emergency_overrides 
                    (emergency_type, direction, confidence, manual_activation, priority)
                    VALUES (?, ?, ?, ?, ?)
                ''', (
                    emergency_data['type'],
                    emergency_data.get('direction'),
                    emergency_data.get('confidence', 0),
                    emergency_data.get('manual', False),
                    emergency_data.get('priority', 2)
                ))
                conn.commit()
                return cursor.lastrowid
        except Exception as e:
            print(f"Error inserting emergency override: {e}")
            return None
    
    def insert_traffic_flow(self, flow_data):
        """Insert traffic flow data"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO traffic_flow 
                    (direction, vehicle_count, avg_speed, density_percentage, queue_length, flow_rate)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (
                    flow_data['direction'],
                    flow_data['vehicle_count'],
                    flow_data.get('avg_speed', 0),
                    flow_data['density_percentage'],
                    flow_data.get('queue_length', 0),
                    flow_data.get('flow_rate', 0)
                ))
                conn.commit()
                return cursor.lastrowid
        except Exception as e:
            print(f"Error inserting traffic flow: {e}")
            return None
    
    def get_vehicle_counts_by_hour(self, hours=24):
        """Get vehicle counts by hour for the last N hours"""
        try:
            with self.get_connection() as conn:
                df = pd.read_sql_query('''
                    SELECT 
                        strftime('%Y-%m-%d %H:00:00', timestamp) as hour,
                        vehicle_type,
                        COUNT(*) as count
                    FROM vehicle_detections 
                    WHERE timestamp >= datetime('now', '-{} hours')
                    GROUP BY hour, vehicle_type
                    ORDER BY hour
                '''.format(hours), conn)
                return df
        except Exception as e:
            print(f"Error getting vehicle counts: {e}")
            return pd.DataFrame()
    
    def get_violations_summary(self, hours=24):
        """Get violations summary for the last N hours"""
        try:
            with self.get_connection() as conn:
                df = pd.read_sql_query('''
                    SELECT 
                        violation_type,
                        COUNT(*) as count,
                        SUM(fine_amount) as total_fines,
                        AVG(penalty_points) as avg_points,
                        severity
                    FROM traffic_violations 
                    WHERE timestamp >= datetime('now', '-{} hours')
                    GROUP BY violation_type, severity
                    ORDER BY count DESC
                '''.format(hours), conn)
                return df
        except Exception as e:
            print(f"Error getting violations summary: {e}")
            return pd.DataFrame()
    
    def get_signal_performance(self, hours=24):
        """Get signal performance metrics"""
        try:
            with self.get_connection() as conn:
                df = pd.read_sql_query('''
                    SELECT 
                        strftime('%Y-%m-%d %H:00:00', timestamp) as hour,
                        AVG(cycle_time) as avg_cycle_time,
                        AVG(north_south_density) as avg_ns_density,
                        AVG(east_west_density) as avg_ew_density,
                        SUM(CASE WHEN emergency_active = 1 THEN 1 ELSE 0 END) as emergency_count,
                        SUM(CASE WHEN manual_override = 1 THEN 1 ELSE 0 END) as manual_override_count
                    FROM signal_timing 
                    WHERE timestamp >= datetime('now', '-{} hours')
                    GROUP BY hour
                    ORDER BY hour
                '''.format(hours), conn)
                return df
        except Exception as e:
            print(f"Error getting signal performance: {e}")
            return pd.DataFrame()
    
    def get_traffic_flow_trends(self, direction=None, hours=24):
        """Get traffic flow trends"""
        try:
            direction_filter = f"AND direction = '{direction}'" if direction else ""
            
            with self.get_connection() as conn:
                df = pd.read_sql_query('''
                    SELECT 
                        strftime('%Y-%m-%d %H:%M:00', timestamp) as time_bucket,
                        direction,
                        AVG(vehicle_count) as avg_vehicle_count,
                        AVG(density_percentage) as avg_density,
                        AVG(queue_length) as avg_queue_length,
                        AVG(flow_rate) as avg_flow_rate
                    FROM traffic_flow 
                    WHERE timestamp >= datetime('now', '-{} hours') {}
                    GROUP BY time_bucket, direction
                    ORDER BY time_bucket
                '''.format(hours, direction_filter), conn)
                return df
        except Exception as e:
            print(f"Error getting traffic flow trends: {e}")
            return pd.DataFrame()
    
    def get_emergency_statistics(self, hours=24):
        """Get emergency override statistics"""
        try:
            with self.get_connection() as conn:
                df = pd.read_sql_query('''
                    SELECT 
                        emergency_type,
                        COUNT(*) as total_overrides,
                        AVG(duration) as avg_duration,
                        SUM(CASE WHEN manual_activation = 1 THEN 1 ELSE 0 END) as manual_count,
                        MIN(duration) as min_duration,
                        MAX(duration) as max_duration
                    FROM emergency_overrides 
                    WHERE activation_time >= datetime('now', '-{} hours')
                      AND completion_time IS NOT NULL
                    GROUP BY emergency_type
                    ORDER BY total_overrides DESC
                '''.format(hours), conn)
                return df
        except Exception as e:
            print(f"Error getting emergency statistics: {e}")
            return pd.DataFrame()
    
    def get_peak_hours_analysis(self, days=7):
        """Analyze peak traffic hours over the last N days"""
        try:
            with self.get_connection() as conn:
                df = pd.read_sql_query('''
                    SELECT 
                        strftime('%H', timestamp) as hour,
                        AVG(vehicle_count) as avg_vehicles,
                        AVG(density_percentage) as avg_density,
                        COUNT(*) as data_points
                    FROM traffic_flow 
                    WHERE timestamp >= datetime('now', '-{} days')
                    GROUP BY hour
                    ORDER BY avg_density DESC
                '''.format(days), conn)
                return df
        except Exception as e:
            print(f"Error analyzing peak hours: {e}")
            return pd.DataFrame()
    
    def get_weather_impact_analysis(self, days=30):
        """Analyze weather impact on traffic"""
        try:
            with self.get_connection() as conn:
                df = pd.read_sql_query('''
                    SELECT 
                        w.condition,
                        AVG(tf.density_percentage) as avg_density,
                        AVG(tf.avg_speed) as avg_speed,
                        COUNT(v.id) as total_violations,
                        AVG(st.cycle_time) as avg_cycle_time
                    FROM weather_conditions w
                    LEFT JOIN traffic_flow tf ON date(w.timestamp) = date(tf.timestamp)
                    LEFT JOIN traffic_violations v ON date(w.timestamp) = date(v.timestamp)
                    LEFT JOIN signal_timing st ON date(w.timestamp) = date(st.timestamp)
                    WHERE w.timestamp >= datetime('now', '-{} days')
                    GROUP BY w.condition
                    ORDER BY avg_density DESC
                '''.format(days), conn)
                return df
        except Exception as e:
            print(f"Error analyzing weather impact: {e}")
            return pd.DataFrame()
    
    def cleanup_old_data(self, days_to_keep=30):
        """Clean up old data to maintain database performance"""
        try:
            cutoff_date = datetime.now() - timedelta(days=days_to_keep)
            
            with self.get_connection() as conn:
                cursor = conn.cursor()
                
                # Clean up old vehicle detections
                cursor.execute('''
                    DELETE FROM vehicle_detections 
                    WHERE timestamp < ?
                ''', (cutoff_date,))
                
                # Clean up old signal timing (keep longer for analysis)
                cursor.execute('''
                    DELETE FROM signal_timing 
                    WHERE timestamp < ?
                ''', (cutoff_date,))
                
                # Clean up old traffic flow data
                cursor.execute('''
                    DELETE FROM traffic_flow 
                    WHERE timestamp < ?
                ''', (cutoff_date,))
                
                # Keep violations and emergency data longer
                violation_cutoff = datetime.now() - timedelta(days=days_to_keep * 3)
                cursor.execute('''
                    DELETE FROM traffic_violations 
                    WHERE timestamp < ?
                ''', (violation_cutoff,))
                
                cursor.execute('''
                    DELETE FROM emergency_overrides 
                    WHERE activation_time < ?
                ''', (violation_cutoff,))
                
                conn.commit()
                print(f"✅ Cleaned up data older than {days_to_keep} days")
                
        except Exception as e:
            print(f"Error cleaning up old data: {e}")
    
    def export_data_to_csv(self, table_name, output_file, hours=24):
        """Export table data to CSV file"""
        try:
            with self.get_connection() as conn:
                df = pd.read_sql_query(f'''
                    SELECT * FROM {table_name} 
                    WHERE timestamp >= datetime('now', '-{hours} hours')
                    ORDER BY timestamp
                ''', conn)
                
                df.to_csv(output_file, index=False)
                print(f"✅ Exported {len(df)} records to {output_file}")
                return True
                
        except Exception as e:
            print(f"Error exporting data: {e}")
            return False
    
    def get_database_stats(self):
        """Get database statistics"""
        try:
            stats = {}
            
            with self.get_connection() as conn:
                cursor = conn.cursor()
                
                # Get row counts for each table
                tables = ['vehicle_detections', 'traffic_violations', 'signal_timing', 
                         'emergency_overrides', 'traffic_flow', 'system_performance']
                
                for table in tables:
                    cursor.execute(f'SELECT COUNT(*) FROM {table}')
                    stats[f'{table}_count'] = cursor.fetchone()[0]
                
                # Get database size
                cursor.execute("SELECT page_count * page_size as size FROM pragma_page_count(), pragma_page_size()")
                stats['database_size_bytes'] = cursor.fetchone()[0]
                
                # Get recent activity (last 24 hours)
                cursor.execute('''
                    SELECT COUNT(*) FROM vehicle_detections 
                    WHERE timestamp >= datetime('now', '-24 hours')
                ''')
                stats['recent_detections'] = cursor.fetchone()[0]
                
                cursor.execute('''
                    SELECT COUNT(*) FROM traffic_violations 
                    WHERE timestamp >= datetime('now', '-24 hours')
                ''')
                stats['recent_violations'] = cursor.fetchone()[0]
                
            return stats
            
        except Exception as e:
            print(f"Error getting database stats: {e}")
            return {}
    
    def backup_database(self, backup_path):
        """Create database backup"""
        try:
            import shutil
            shutil.copy2(self.db_path, backup_path)
            print(f"✅ Database backed up to {backup_path}")
            return True
        except Exception as e:
            print(f"Error backing up database: {e}")
            return False
