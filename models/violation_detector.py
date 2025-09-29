import cv2
import numpy as np
import time
from datetime import datetime
from collections import defaultdict

class ViolationDetector:
    """
    Traffic violation detection system for Indian traffic rules
    Detects red light running, helmet violations, wrong lane usage, etc.
    """
    
    def __init__(self):
        self.violation_types = {
            'red_light_running': 'Red Light Violation',
            'no_helmet': 'No Helmet Violation',
            'wrong_lane': 'Wrong Lane Usage',
            'speed_violation': 'Speed Limit Violation',
            'no_seatbelt': 'No Seatbelt Violation',
            'phone_usage': 'Mobile Phone Usage While Driving',
            'triple_riding': 'Triple Riding on Motorcycle'
        }
        
        # Detection settings
        self.helmet_detection_enabled = True
        self.speed_monitoring_enabled = True
        self.red_light_detection_enabled = True
        
        # Violation tracking
        self.recent_violations = []
        self.violation_counts = defaultdict(int)
        
        # Indian traffic rules and penalties
        self.penalties = {
            'red_light_running': {'fine': 1000, 'points': 4},
            'no_helmet': {'fine': 1000, 'points': 2},
            'wrong_lane': {'fine': 500, 'points': 2},
            'speed_violation': {'fine': 2000, 'points': 4},
            'no_seatbelt': {'fine': 1000, 'points': 2},
            'phone_usage': {'fine': 5000, 'points': 5},
            'triple_riding': {'fine': 2000, 'points': 3}
        }
        
        self.initialize_detection_zones()
    
    def initialize_detection_zones(self):
        """Initialize detection zones for violations"""
        # Define zones for different types of violations
        self.zones = {
            'red_light_zones': [
                {'x': 100, 'y': 100, 'width': 200, 'height': 50},  # North approach
                {'x': 300, 'y': 250, 'width': 50, 'height': 200},  # East approach
                {'x': 100, 'y': 400, 'width': 200, 'height': 50},  # South approach
                {'x': 50, 'y': 250, 'width': 50, 'height': 200}   # West approach
            ],
            'speed_zones': [
                {'x': 0, 'y': 0, 'width': 640, 'height': 480, 'speed_limit': 40}
            ]
        }
    
    def detect_violations(self, frame, vehicle_detections, signal_state, weather_condition='clear'):
        """
        Main violation detection function
        Returns list of detected violations
        """
        violations = []
        
        try:
            if self.red_light_detection_enabled:
                red_light_violations = self._detect_red_light_violations(
                    frame, vehicle_detections, signal_state
                )
                violations.extend(red_light_violations)
            
            if self.helmet_detection_enabled:
                helmet_violations = self._detect_helmet_violations(
                    frame, vehicle_detections
                )
                violations.extend(helmet_violations)
            
            if self.speed_monitoring_enabled:
                speed_violations = self._detect_speed_violations(
                    frame, vehicle_detections
                )
                violations.extend(speed_violations)
            
            # Other violation types
            wrong_lane_violations = self._detect_wrong_lane_usage(frame, vehicle_detections)
            violations.extend(wrong_lane_violations)
            
            phone_usage_violations = self._detect_phone_usage(frame, vehicle_detections)
            violations.extend(phone_usage_violations)
            
            triple_riding_violations = self._detect_triple_riding(frame, vehicle_detections)
            violations.extend(triple_riding_violations)
            
            # Process and store violations
            self._process_violations(violations)
            
        except Exception as e:
            print(f"Violation detection error: {e}")
        
        return violations
    
    def _detect_red_light_violations(self, frame, vehicle_detections, signal_state):
        """Detect vehicles running red lights"""
        violations = []
        
        # Check if any direction has red signal
        red_directions = []
        if signal_state.get('north_south') == 'red':
            red_directions.extend(['north', 'south'])
        if signal_state.get('east_west') == 'red':
            red_directions.extend(['east', 'west'])
        
        if not red_directions:
            return violations
        
        # Check vehicles in red light zones
        for vehicle in vehicle_detections:
            vehicle_center = vehicle['center']
            
            # Determine which zone the vehicle is in
            for i, zone in enumerate(self.zones['red_light_zones']):
                if self._point_in_zone(vehicle_center, zone):
                    # Map zone to direction
                    zone_directions = ['north', 'east', 'south', 'west']
                    vehicle_direction = zone_directions[i]
                    
                    if vehicle_direction in red_directions:
                        violation = {
                            'type': 'red_light_running',
                            'description': self.violation_types['red_light_running'],
                            'vehicle': vehicle,
                            'location': vehicle_center,
                            'direction': vehicle_direction,
                            'timestamp': datetime.now(),
                            'fine_amount': self.penalties['red_light_running']['fine'],
                            'penalty_points': self.penalties['red_light_running']['points'],
                            'severity': 'high'
                        }
                        violations.append(violation)
        
        return violations
    
    def _detect_helmet_violations(self, frame, vehicle_detections):
        """Detect motorcycle riders without helmets"""
        violations = []
        
        for vehicle in vehicle_detections:
            if vehicle['class_name'] in ['motorcycle', 'bicycle']:
                # Extract vehicle region for helmet detection
                bbox = vehicle['bbox']
                x, y, w, h = bbox
                
                # Expand bounding box to include rider area
                rider_region = frame[max(0, y-20):y+h//2, x:x+w]
                
                # Simulate helmet detection (in real implementation, use trained model)
                helmet_detected = self._simulate_helmet_detection(rider_region)
                
                if not helmet_detected:
                    violation = {
                        'type': 'no_helmet',
                        'description': self.violation_types['no_helmet'],
                        'vehicle': vehicle,
                        'location': vehicle['center'],
                        'timestamp': datetime.now(),
                        'fine_amount': self.penalties['no_helmet']['fine'],
                        'penalty_points': self.penalties['no_helmet']['points'],
                        'severity': 'medium'
                    }
                    violations.append(violation)
        
        return violations
    
    def _detect_speed_violations(self, frame, vehicle_detections):
        """Detect vehicles exceeding speed limits"""
        violations = []
        
        # In a real implementation, this would:
        # 1. Track vehicle movement between frames
        # 2. Calculate speed using optical flow or tracking
        # 3. Compare with speed limits
        
        for vehicle in vehicle_detections:
            # Simulate speed calculation
            estimated_speed = self._simulate_speed_calculation(vehicle)
            speed_limit = 40  # Default speed limit in km/h
            
            if estimated_speed > speed_limit:
                violation = {
                    'type': 'speed_violation',
                    'description': f"Speed: {estimated_speed} km/h (Limit: {speed_limit} km/h)",
                    'vehicle': vehicle,
                    'location': vehicle['center'],
                    'timestamp': datetime.now(),
                    'speed': estimated_speed,
                    'speed_limit': speed_limit,
                    'fine_amount': self.penalties['speed_violation']['fine'],
                    'penalty_points': self.penalties['speed_violation']['points'],
                    'severity': 'high' if estimated_speed > speed_limit + 20 else 'medium'
                }
                violations.append(violation)
        
        return violations
    
    def _detect_wrong_lane_usage(self, frame, vehicle_detections):
        """Detect vehicles in wrong lanes"""
        violations = []
        
        # Define lane boundaries and rules
        frame_height, frame_width = frame.shape[:2]
        
        for vehicle in vehicle_detections:
            center_x, center_y = vehicle['center']
            vehicle_type = vehicle['class_name']
            
            # Simple lane detection based on position
            # Left side = correct for left-hand traffic (India)
            if center_x > frame_width * 0.6 and vehicle_type in ['car', 'bus', 'truck']:
                # Vehicle might be in wrong lane
                violation = {
                    'type': 'wrong_lane',
                    'description': self.violation_types['wrong_lane'],
                    'vehicle': vehicle,
                    'location': vehicle['center'],
                    'timestamp': datetime.now(),
                    'fine_amount': self.penalties['wrong_lane']['fine'],
                    'penalty_points': self.penalties['wrong_lane']['points'],
                    'severity': 'medium'
                }
                violations.append(violation)
        
        return violations
    
    def _detect_phone_usage(self, frame, vehicle_detections):
        """Detect drivers using mobile phones"""
        violations = []
        
        for vehicle in vehicle_detections:
            if vehicle['class_name'] in ['car', 'motorcycle', 'auto_rickshaw']:
                # Extract driver region
                bbox = vehicle['bbox']
                x, y, w, h = bbox
                
                # Focus on driver area (upper left of vehicle)
                driver_region = frame[y:y+h//2, x:x+w//2]
                
                # Simulate phone usage detection
                phone_usage_detected = self._simulate_phone_detection(driver_region)
                
                if phone_usage_detected:
                    violation = {
                        'type': 'phone_usage',
                        'description': self.violation_types['phone_usage'],
                        'vehicle': vehicle,
                        'location': vehicle['center'],
                        'timestamp': datetime.now(),
                        'fine_amount': self.penalties['phone_usage']['fine'],
                        'penalty_points': self.penalties['phone_usage']['points'],
                        'severity': 'high'
                    }
                    violations.append(violation)
        
        return violations
    
    def _detect_triple_riding(self, frame, vehicle_detections):
        """Detect triple riding on motorcycles (Indian traffic rule)"""
        violations = []
        
        for vehicle in vehicle_detections:
            if vehicle['class_name'] == 'motorcycle':
                bbox = vehicle['bbox']
                x, y, w, h = bbox
                
                # Analyze motorcycle region for number of riders
                motorcycle_region = frame[y:y+h, x:x+w]
                rider_count = self._simulate_rider_counting(motorcycle_region)
                
                if rider_count > 2:
                    violation = {
                        'type': 'triple_riding',
                        'description': f"Triple riding detected ({rider_count} riders)",
                        'vehicle': vehicle,
                        'location': vehicle['center'],
                        'timestamp': datetime.now(),
                        'rider_count': rider_count,
                        'fine_amount': self.penalties['triple_riding']['fine'],
                        'penalty_points': self.penalties['triple_riding']['points'],
                        'severity': 'medium'
                    }
                    violations.append(violation)
        
        return violations
    
    def _simulate_helmet_detection(self, rider_region):
        """Simulate helmet detection (placeholder for actual ML model)"""
        import random
        return random.random() > 0.3  # 70% chance of helmet
    
    def _simulate_speed_calculation(self, vehicle):
        """Simulate speed calculation"""
        import random
        base_speed = {'car': 45, 'motorcycle': 35, 'bus': 35, 'truck': 30, 'auto_rickshaw': 25}
        vehicle_type = vehicle['class_name']
        base = base_speed.get(vehicle_type, 40)
        return round(random.uniform(base - 15, base + 25), 1)
    
    def _simulate_phone_detection(self, driver_region):
        """Simulate phone usage detection"""
        import random
        return random.random() < 0.1  # 10% chance of phone usage
    
    def _simulate_rider_counting(self, motorcycle_region):
        """Simulate rider counting on motorcycle"""
        import random
        return random.choices([1, 2, 3], weights=[30, 60, 10])[0]
    
    def _point_in_zone(self, point, zone):
        """Check if point is within a zone"""
        x, y = point
        return (zone['x'] <= x <= zone['x'] + zone['width'] and 
                zone['y'] <= y <= zone['y'] + zone['height'])
    
    def _process_violations(self, violations):
        """Process and store detected violations"""
        for violation in violations:
            # Add to recent violations
            self.recent_violations.append(violation)
            
            # Update violation counts
            self.violation_counts[violation['type']] += 1
            
            # Keep only recent violations (last 100)
            if len(self.recent_violations) > 100:
                self.recent_violations.pop(0)
    
    def get_recent_violations(self, limit=10):
        """Get recent violations"""
        return self.recent_violations[-limit:]
    
    def get_violation_summary(self):
        """Get violation summary statistics"""
        return {
            'total_violations': len(self.recent_violations),
            'by_type': dict(self.violation_counts),
            'total_fines': sum(v.get('fine_amount', 0) for v in self.recent_violations),
            'high_severity_count': sum(1 for v in self.recent_violations if v.get('severity') == 'high')
        }
    
    def configure(self, helmet_detection=True, speed_monitoring=True, red_light_detection=True):
        """Configure violation detection settings"""
        self.helmet_detection_enabled = helmet_detection
        self.speed_monitoring_enabled = speed_monitoring
        self.red_light_detection_enabled = red_light_detection
    
    def generate_violation_report(self, violation):
        """Generate detailed violation report"""
        report = {
            'violation_id': f"VIO_{int(time.time())}",
            'type': violation['type'],
            'description': violation['description'],
            'timestamp': violation['timestamp'].strftime('%Y-%m-%d %H:%M:%S'),
            'location': violation['location'],
            'fine_amount': violation['fine_amount'],
            'penalty_points': violation['penalty_points'],
            'severity': violation['severity'],
            'vehicle_type': violation['vehicle']['class_name'],
            'evidence': {
                'detection_confidence': violation['vehicle']['confidence'],
                'weather_condition': 'clear',  # This would come from actual weather data
                'camera_id': 'CAM_001'
            }
        }
        
        return report
