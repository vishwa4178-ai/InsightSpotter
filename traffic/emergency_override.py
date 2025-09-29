import time
import threading
from datetime import datetime, timedelta
from collections import deque
import json

class EmergencyOverride:
    """
    Emergency vehicle detection and priority signal override system
    Handles ambulances, fire trucks, police vehicles, and VIP convoys
    """
    
    def __init__(self):
        # Emergency vehicle types and priorities
        self.emergency_types = {
            'ambulance': {'priority': 1, 'override_duration': 60, 'clearance_time': 10},
            'fire_truck': {'priority': 1, 'override_duration': 90, 'clearance_time': 15},
            'police': {'priority': 2, 'override_duration': 45, 'clearance_time': 8},
            'vip_convoy': {'priority': 3, 'override_duration': 120, 'clearance_time': 20},
            'disaster_response': {'priority': 1, 'override_duration': 180, 'clearance_time': 25}
        }
        
        # Current emergency state
        self.emergency_active = False
        self.current_emergency = None
        self.override_start_time = None
        self.override_end_time = None
        
        # Emergency detection and tracking
        self.detected_emergencies = deque(maxlen=50)
        self.emergency_queue = []  # Queue for multiple emergencies
        
        # Override history
        self.override_history = []
        
        # Audio detection for Indian emergency vehicles
        self.indian_siren_patterns = {
            'ambulance': ['wee-woo', 'nee-naw', 'continuous_horn'],
            'fire': ['loud_horn', 'continuous_siren'],
            'police': ['short_siren_bursts', 'whistle_patterns']
        }
        
        # Indian specific emergency protocols
        self.indian_protocols = {
            'manual_override_phone': True,  # Allow phone-based manual override
            'traffic_police_override': True,  # Traffic police can manually override
            'vip_advance_clearance': True,  # Clear signals in advance for VIP movement
            'festival_emergency_mode': False  # Special mode during festivals
        }
        
        # Control thread
        self.monitoring_active = True
        self.monitor_thread = threading.Thread(target=self._emergency_monitor_loop, daemon=True)
        self.monitor_thread.start()
    
    def detect_emergency_vehicle(self, frame, vehicle_detections, audio_data=None):
        """
        Detect emergency vehicles using computer vision and audio analysis
        Returns emergency detection result
        """
        emergency_detection = {
            'detected': False,
            'type': None,
            'confidence': 0.0,
            'direction': None,
            'distance': None,
            'priority': 0
        }
        
        try:
            # Visual detection
            visual_detection = self._detect_emergency_visual(frame, vehicle_detections)
            
            # Audio detection (Indian sirens and horns)
            audio_detection = self._detect_emergency_audio(audio_data) if audio_data else None
            
            # Combine visual and audio detection
            if visual_detection['detected'] or (audio_detection and audio_detection['detected']):
                emergency_detection = self._combine_detections(visual_detection, audio_detection)
                
                # Add to detection history
                self._record_emergency_detection(emergency_detection)
            
        except Exception as e:
            print(f"Emergency detection error: {e}")
        
        return emergency_detection
    
    def _detect_emergency_visual(self, frame, vehicle_detections):
        """Detect emergency vehicles using visual cues"""
        detection_result = {
            'detected': False,
            'type': None,
            'confidence': 0.0,
            'direction': None,
            'bbox': None
        }
        
        for vehicle in vehicle_detections:
            # Check vehicle size and type
            if vehicle['class_name'] in ['bus', 'truck', 'car']:
                bbox = vehicle['bbox']
                x, y, w, h = bbox
                
                # Extract vehicle region for analysis
                vehicle_region = frame[y:y+h, x:x+w]
                
                # Analyze color patterns for emergency vehicles
                emergency_features = self._analyze_emergency_features(vehicle_region)
                
                if emergency_features['is_emergency']:
                    detection_result = {
                        'detected': True,
                        'type': emergency_features['type'],
                        'confidence': emergency_features['confidence'],
                        'direction': self._determine_direction(vehicle['center']),
                        'bbox': bbox,
                        'distance': self._estimate_distance(bbox)
                    }
                    break
        
        return detection_result
    
    def _analyze_emergency_features(self, vehicle_region):
        """Analyze visual features to identify emergency vehicles"""
        import cv2
        
        features = {
            'is_emergency': False,
            'type': None,
            'confidence': 0.0
        }
        
        try:
            # Convert to HSV for color analysis
            hsv = cv2.cvtColor(vehicle_region, cv2.COLOR_BGR2HSV)
            
            # Define color ranges for emergency vehicles
            # White (ambulance)
            white_lower = np.array([0, 0, 200])
            white_upper = np.array([180, 30, 255])
            white_mask = cv2.inRange(hsv, white_lower, white_upper)
            
            # Red (ambulance, fire truck)
            red_lower1 = np.array([0, 120, 120])
            red_upper1 = np.array([10, 255, 255])
            red_lower2 = np.array([170, 120, 120])
            red_upper2 = np.array([180, 255, 255])
            red_mask = cv2.inRange(hsv, red_lower1, red_upper1) + cv2.inRange(hsv, red_lower2, red_upper2)
            
            # Yellow (some emergency vehicles)
            yellow_lower = np.array([20, 100, 100])
            yellow_upper = np.array([30, 255, 255])
            yellow_mask = cv2.inRange(hsv, yellow_lower, yellow_upper)
            
            # Calculate color percentages
            total_pixels = vehicle_region.shape[0] * vehicle_region.shape[1]
            white_percentage = np.sum(white_mask > 0) / total_pixels * 100
            red_percentage = np.sum(red_mask > 0) / total_pixels * 100
            yellow_percentage = np.sum(yellow_mask > 0) / total_pixels * 100
            
            # Emergency vehicle classification
            if white_percentage > 40 and red_percentage > 10:
                # Likely ambulance
                features = {
                    'is_emergency': True,
                    'type': 'ambulance',
                    'confidence': min(0.95, (white_percentage + red_percentage) / 60)
                }
            elif red_percentage > 30:
                # Likely fire truck
                features = {
                    'is_emergency': True,
                    'type': 'fire_truck',
                    'confidence': min(0.9, red_percentage / 40)
                }
            elif white_percentage > 60:
                # Possibly police vehicle
                features = {
                    'is_emergency': True,
                    'type': 'police',
                    'confidence': min(0.7, white_percentage / 70)
                }
            
            # Additional checks for light bars, text, etc. would go here
            
        except Exception as e:
            print(f"Feature analysis error: {e}")
        
        return features
    
    def _detect_emergency_audio(self, audio_data):
        """Detect emergency vehicles using audio patterns (Indian sirens)"""
        if not audio_data:
            return None
        
        # Simulate audio analysis (in real implementation, use audio processing)
        import random
        
        # Simulate siren detection
        siren_detected = random.random() < 0.1  # 10% chance
        
        if siren_detected:
            emergency_type = random.choice(['ambulance', 'fire_truck', 'police'])
            return {
                'detected': True,
                'type': emergency_type,
                'confidence': random.uniform(0.7, 0.9),
                'audio_pattern': random.choice(self.indian_siren_patterns[emergency_type.split('_')[0]])
            }
        
        return {'detected': False}
    
    def _combine_detections(self, visual_detection, audio_detection):
        """Combine visual and audio detection results"""
        combined = {
            'detected': False,
            'type': None,
            'confidence': 0.0,
            'direction': None,
            'distance': None,
            'priority': 0
        }
        
        if visual_detection['detected'] and audio_detection and audio_detection['detected']:
            # Both visual and audio detected
            if visual_detection['type'] == audio_detection['type']:
                # Same type detected by both methods
                combined = {
                    'detected': True,
                    'type': visual_detection['type'],
                    'confidence': min(0.95, (visual_detection['confidence'] + audio_detection['confidence']) / 2),
                    'direction': visual_detection['direction'],
                    'distance': visual_detection['distance'],
                    'priority': self.emergency_types[visual_detection['type']]['priority']
                }
            else:
                # Different types, prefer higher confidence
                if visual_detection['confidence'] > audio_detection['confidence']:
                    combined = visual_detection.copy()
                else:
                    combined = {
                        'detected': True,
                        'type': audio_detection['type'],
                        'confidence': audio_detection['confidence'],
                        'direction': visual_detection.get('direction'),
                        'distance': visual_detection.get('distance'),
                        'priority': self.emergency_types[audio_detection['type']]['priority']
                    }
        
        elif visual_detection['detected']:
            # Only visual detection
            combined = visual_detection.copy()
            combined['priority'] = self.emergency_types[visual_detection['type']]['priority']
        
        elif audio_detection and audio_detection['detected']:
            # Only audio detection
            combined = {
                'detected': True,
                'type': audio_detection['type'],
                'confidence': audio_detection['confidence'],
                'priority': self.emergency_types[audio_detection['type']]['priority']
            }
        
        return combined
    
    def activate_emergency_override(self, emergency_detection, manual=False):
        """Activate emergency override for detected emergency vehicle"""
        try:
            # Check if higher priority emergency is already active
            if self.emergency_active and self.current_emergency:
                current_priority = self.current_emergency.get('priority', 999)
                new_priority = emergency_detection.get('priority', 999)
                
                if new_priority > current_priority:
                    # Current emergency has higher priority, queue this one
                    self.emergency_queue.append(emergency_detection)
                    return False
            
            # Activate emergency override
            self.emergency_active = True
            self.current_emergency = emergency_detection.copy()
            self.override_start_time = datetime.now()
            
            # Calculate override duration
            emergency_type = emergency_detection.get('type', 'ambulance')
            duration = self.emergency_types.get(emergency_type, {}).get('override_duration', 60)
            
            # Add extra time for Indian traffic conditions
            if emergency_type in ['ambulance', 'fire_truck']:
                duration += 30  # Extra clearance time for heavy Indian traffic
            
            self.override_end_time = self.override_start_time + timedelta(seconds=duration)
            
            # Record override activation
            self._record_override_activation(emergency_detection, manual)
            
            return True
            
        except Exception as e:
            print(f"Emergency override activation error: {e}")
            return False
    
    def get_emergency_signal_timing(self):
        """Get signal timing for emergency override"""
        if not self.emergency_active or not self.current_emergency:
            return None
        
        emergency_type = self.current_emergency.get('type', 'ambulance')
        direction = self.current_emergency.get('direction', 'north')
        
        # Convert direction to signal phases
        if direction in ['north', 'south']:
            priority_phase = 'north_south'
            other_phase = 'east_west'
        else:
            priority_phase = 'east_west'
            other_phase = 'north_south'
        
        # Emergency signal timing
        timing = {
            f'{priority_phase}_green': True,
            f'{other_phase}_red': True,
            'yellow_time': 3,  # Reduced yellow for emergency
            'all_red_time': 1,  # Minimal all-red
            'clearance_time': self.emergency_types[emergency_type]['clearance_time'],
            'emergency_active': True,
            'emergency_type': emergency_type,
            'priority_direction': direction
        }
        
        return timing
    
    def check_override_status(self):
        """Check if emergency override should continue or end"""
        if not self.emergency_active:
            return False
        
        current_time = datetime.now()
        
        # Check if override time has expired
        if current_time >= self.override_end_time:
            self._end_emergency_override()
            return False
        
        return True
    
    def _end_emergency_override(self):
        """End current emergency override"""
        if self.emergency_active:
            # Record override completion
            self._record_override_completion()
            
            # Reset emergency state
            self.emergency_active = False
            previous_emergency = self.current_emergency
            self.current_emergency = None
            self.override_start_time = None
            self.override_end_time = None
            
            # Check if there are queued emergencies
            if self.emergency_queue:
                next_emergency = self.emergency_queue.pop(0)
                self.activate_emergency_override(next_emergency)
            
            return previous_emergency
        
        return None
    
    def manual_emergency_override(self, emergency_type, direction, duration=None):
        """Manually activate emergency override (for traffic police, etc.)"""
        if not self.indian_protocols['traffic_police_override']:
            return False
        
        manual_emergency = {
            'type': emergency_type,
            'direction': direction,
            'confidence': 1.0,
            'priority': self.emergency_types.get(emergency_type, {}).get('priority', 2),
            'manual': True,
            'duration': duration
        }
        
        return self.activate_emergency_override(manual_emergency, manual=True)
    
    def preemptive_vip_clearance(self, route_directions, arrival_time):
        """Preemptively clear signals for VIP convoy"""
        if not self.indian_protocols['vip_advance_clearance']:
            return False
        
        vip_emergency = {
            'type': 'vip_convoy',
            'directions': route_directions,
            'arrival_time': arrival_time,
            'confidence': 1.0,
            'priority': self.emergency_types['vip_convoy']['priority'],
            'preemptive': True
        }
        
        # Schedule preemptive activation
        time_to_arrival = (arrival_time - datetime.now()).total_seconds()
        if time_to_arrival > 0:
            threading.Timer(max(0, time_to_arrival - 60), 
                          lambda: self.activate_emergency_override(vip_emergency)).start()
            return True
        
        return False
    
    def _emergency_monitor_loop(self):
        """Background monitoring loop for emergency management"""
        while self.monitoring_active:
            try:
                # Check override status
                self.check_override_status()
                
                # Monitor for conflicting emergencies
                self._monitor_emergency_conflicts()
                
                # Update emergency vehicle tracking
                self._update_emergency_tracking()
                
                time.sleep(1)
                
            except Exception as e:
                print(f"Emergency monitoring error: {e}")
                time.sleep(1)
    
    def _monitor_emergency_conflicts(self):
        """Monitor for conflicting emergency vehicles from different directions"""
        if len(self.emergency_queue) > 1:
            # Sort queue by priority
            self.emergency_queue.sort(key=lambda x: x.get('priority', 999))
    
    def _update_emergency_tracking(self):
        """Update tracking of emergency vehicles"""
        # Remove old detections
        current_time = datetime.now()
        cutoff_time = current_time - timedelta(minutes=5)
        
        self.detected_emergencies = deque([
            detection for detection in self.detected_emergencies
            if detection.get('timestamp', current_time) > cutoff_time
        ], maxlen=50)
    
    def _determine_direction(self, vehicle_center):
        """Determine direction of travel from vehicle position"""
        # Simplified direction determination
        x, y = vehicle_center
        
        # Assume frame center is intersection center
        frame_center_x, frame_center_y = 320, 240  # Typical frame center
        
        if x < frame_center_x - 50:
            return 'west'
        elif x > frame_center_x + 50:
            return 'east'
        elif y < frame_center_y - 50:
            return 'north'
        else:
            return 'south'
    
    def _estimate_distance(self, bbox):
        """Estimate distance of emergency vehicle from intersection"""
        # Simple distance estimation based on bounding box size
        x, y, w, h = bbox
        
        # Larger bounding box = closer vehicle
        bbox_area = w * h
        
        if bbox_area > 15000:
            return 'very_close'
        elif bbox_area > 8000:
            return 'close'
        elif bbox_area > 3000:
            return 'medium'
        else:
            return 'far'
    
    def _record_emergency_detection(self, detection):
        """Record emergency vehicle detection"""
        detection['timestamp'] = datetime.now()
        self.detected_emergencies.append(detection)
    
    def _record_override_activation(self, emergency_detection, manual):
        """Record emergency override activation"""
        record = {
            'activation_time': self.override_start_time,
            'emergency_type': emergency_detection.get('type'),
            'direction': emergency_detection.get('direction'),
            'confidence': emergency_detection.get('confidence'),
            'manual': manual,
            'priority': emergency_detection.get('priority')
        }
        
        self.override_history.append(record)
    
    def _record_override_completion(self):
        """Record emergency override completion"""
        if self.override_history:
            last_record = self.override_history[-1]
            last_record['completion_time'] = datetime.now()
            last_record['duration'] = (last_record['completion_time'] - last_record['activation_time']).total_seconds()
    
    def get_emergency_status(self):
        """Get current emergency status"""
        return {
            'emergency_active': self.emergency_active,
            'current_emergency': self.current_emergency,
            'time_remaining': (self.override_end_time - datetime.now()).total_seconds() if self.override_end_time else 0,
            'queued_emergencies': len(self.emergency_queue),
            'recent_detections': len(self.detected_emergencies)
        }
    
    def get_override_statistics(self, hours=24):
        """Get emergency override statistics"""
        cutoff_time = datetime.now() - timedelta(hours=hours)
        
        recent_overrides = [
            record for record in self.override_history
            if record.get('activation_time', datetime.now()) > cutoff_time
        ]
        
        if not recent_overrides:
            return {}
        
        stats = {
            'total_overrides': len(recent_overrides),
            'by_type': {},
            'average_duration': 0,
            'manual_overrides': sum(1 for r in recent_overrides if r.get('manual', False))
        }
        
        # Count by type
        for record in recent_overrides:
            emergency_type = record.get('emergency_type', 'unknown')
            stats['by_type'][emergency_type] = stats['by_type'].get(emergency_type, 0) + 1
        
        # Calculate average duration
        completed_overrides = [r for r in recent_overrides if 'duration' in r]
        if completed_overrides:
            stats['average_duration'] = sum(r['duration'] for r in completed_overrides) / len(completed_overrides)
        
        return stats
    
    def activate(self):
        """Activate emergency override with all signals red"""
        emergency_detection = {
            'type': 'manual_emergency',
            'direction': 'all',
            'confidence': 1.0,
            'priority': 1,
            'manual': True
        }
        
        return self.activate_emergency_override(emergency_detection, manual=True)
    
    def shutdown(self):
        """Shutdown emergency override system"""
        self.monitoring_active = False
        if self.monitor_thread.is_alive():
            self.monitor_thread.join(timeout=5)
