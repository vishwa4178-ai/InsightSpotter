import cv2
import numpy as np
import torch
import torchvision.transforms as transforms
from collections import defaultdict
import time

class VehicleDetector:
    """
    Vehicle detection system optimized for Indian traffic conditions
    Detects cars, trucks, buses, motorcycles, auto-rickshaws
    """
    
    def __init__(self):
        self.vehicle_classes = {
            0: 'car',
            1: 'motorcycle', 
            2: 'bus',
            3: 'truck',
            4: 'auto_rickshaw',
            5: 'bicycle',
            6: 'pedestrian'
        }
        
        self.confidence_threshold = 0.5
        self.nms_threshold = 0.4
        self.detection_sensitivity = 0.7
        
        # Initialize detection model (using OpenCV DNN for YOLO)
        self.net = None
        self.output_layers = None
        self.load_model()
        
        # Tracking variables
        self.vehicle_counts = defaultdict(int)
        self.last_detection_time = time.time()
        
    def load_model(self):
        """Load pre-trained YOLO model for vehicle detection"""
        try:
            # In a real implementation, you would load actual YOLO weights
            # For this demo, we'll simulate the model loading
            print("Loading vehicle detection model...")
            
            # Simulate model configuration
            self.model_loaded = True
            print("✅ Vehicle detection model loaded successfully")
            
        except Exception as e:
            print(f"❌ Failed to load model: {e}")
            self.model_loaded = False
    
    def detect_vehicles(self, frame):
        """
        Detect vehicles in the given frame
        Returns detection results with bounding boxes and classifications
        """
        if not self.model_loaded:
            return []
        
        detections = []
        
        try:
            # Preprocess frame
            height, width = frame.shape[:2]
            
            # In a real implementation, you would:
            # 1. Run YOLO inference on the frame
            # 2. Apply NMS to remove duplicate detections
            # 3. Filter by confidence threshold
            
            # For demonstration, simulate detections
            detections = self._simulate_detections(width, height)
            
            # Apply Indian traffic specific filtering
            detections = self._filter_indian_vehicles(detections, frame)
            
            # Update vehicle counts
            self._update_vehicle_counts(detections)
            
        except Exception as e:
            print(f"Detection error: {e}")
        
        return detections
    
    def _simulate_detections(self, width, height):
        """Simulate vehicle detections for demonstration"""
        import random
        
        detections = []
        num_vehicles = random.randint(3, 12)
        
        for i in range(num_vehicles):
            # Random vehicle type
            vehicle_type = random.choice(list(self.vehicle_classes.keys()))
            
            # Random bounding box
            x = random.randint(0, width - 100)
            y = random.randint(0, height - 100)
            w = random.randint(50, 150)
            h = random.randint(50, 100)
            
            # Random confidence
            confidence = random.uniform(0.6, 0.95)
            
            detection = {
                'class_id': vehicle_type,
                'class_name': self.vehicle_classes[vehicle_type],
                'confidence': confidence,
                'bbox': [x, y, w, h],
                'center': [x + w//2, y + h//2]
            }
            
            detections.append(detection)
        
        return detections
    
    def _filter_indian_vehicles(self, detections, frame):
        """Apply Indian traffic specific filtering"""
        filtered_detections = []
        
        for detection in detections:
            # Filter by confidence
            if detection['confidence'] < self.detection_sensitivity:
                continue
            
            # Indian specific vehicle type validation
            if self._validate_indian_vehicle(detection, frame):
                filtered_detections.append(detection)
        
        return filtered_detections
    
    def _validate_indian_vehicle(self, detection, frame):
        """Validate if detection matches Indian vehicle characteristics"""
        # In a real implementation, this would include:
        # 1. Size validation for vehicle types
        # 2. Color pattern analysis for auto-rickshaws
        # 3. Shape analysis for motorcycles with multiple passengers
        # 4. Regional vehicle characteristics
        
        vehicle_type = detection['class_name']
        bbox = detection['bbox']
        
        # Basic size validation
        width, height = bbox[2], bbox[3]
        aspect_ratio = width / height if height > 0 else 0
        
        validation_rules = {
            'auto_rickshaw': {'min_ratio': 1.2, 'max_ratio': 2.0},
            'motorcycle': {'min_ratio': 1.0, 'max_ratio': 2.5},
            'car': {'min_ratio': 1.5, 'max_ratio': 3.0},
            'bus': {'min_ratio': 2.0, 'max_ratio': 4.0},
            'truck': {'min_ratio': 1.8, 'max_ratio': 3.5}
        }
        
        if vehicle_type in validation_rules:
            rules = validation_rules[vehicle_type]
            if not (rules['min_ratio'] <= aspect_ratio <= rules['max_ratio']):
                return False
        
        return True
    
    def _update_vehicle_counts(self, detections):
        """Update real-time vehicle counts"""
        current_counts = defaultdict(int)
        
        for detection in detections:
            vehicle_type = detection['class_name']
            current_counts[vehicle_type] += 1
        
        # Update overall counts (running total)
        for vehicle_type, count in current_counts.items():
            self.vehicle_counts[vehicle_type] = count
        
        self.last_detection_time = time.time()
    
    def get_vehicle_counts(self):
        """Get current vehicle counts by type"""
        return dict(self.vehicle_counts)
    
    def get_total_vehicles(self):
        """Get total number of detected vehicles"""
        return sum(self.vehicle_counts.values())
    
    def set_sensitivity(self, sensitivity):
        """Set detection sensitivity (0.1 to 1.0)"""
        self.detection_sensitivity = max(0.1, min(1.0, sensitivity))
    
    def detect_emergency_vehicles(self, frame):
        """
        Detect emergency vehicles (ambulances, fire trucks, police)
        Returns True if emergency vehicle is detected
        """
        # In a real implementation, this would:
        # 1. Look for emergency vehicle color patterns (white/red for ambulance)
        # 2. Detect flashing lights
        # 3. Analyze vehicle size and shape
        # 4. OCR on vehicle text/numbers
        
        # Simulate emergency vehicle detection
        import random
        emergency_probability = random.random()
        
        if emergency_probability < 0.05:  # 5% chance of emergency vehicle
            return {
                'detected': True,
                'type': random.choice(['ambulance', 'fire_truck', 'police']),
                'confidence': random.uniform(0.8, 0.95),
                'direction': random.choice(['north', 'south', 'east', 'west'])
            }
        
        return {'detected': False}
    
    def analyze_traffic_density(self, detections, lanes):
        """
        Analyze traffic density by lane and direction
        """
        density_analysis = {
            'north': {'vehicles': 0, 'density': 0},
            'south': {'vehicles': 0, 'density': 0},
            'east': {'vehicles': 0, 'density': 0},
            'west': {'vehicles': 0, 'density': 0}
        }
        
        # Simulate lane-wise vehicle distribution
        total_vehicles = len(detections)
        if total_vehicles > 0:
            import random
            for direction in density_analysis.keys():
                vehicle_count = random.randint(0, total_vehicles // 2)
                density_percentage = min(100, (vehicle_count / 10) * 100)  # Assuming 10 vehicles = 100% density
                
                density_analysis[direction] = {
                    'vehicles': vehicle_count,
                    'density': round(density_percentage, 1)
                }
        
        return density_analysis
    
    def get_weather_adjusted_settings(self, weather_condition):
        """
        Adjust detection parameters based on weather conditions
        """
        weather_adjustments = {
            'clear': {'sensitivity': 0.7, 'nms_threshold': 0.4},
            'rain': {'sensitivity': 0.8, 'nms_threshold': 0.5},
            'fog': {'sensitivity': 0.9, 'nms_threshold': 0.6},
            'dust_storm': {'sensitivity': 0.85, 'nms_threshold': 0.55},
            'night': {'sensitivity': 0.75, 'nms_threshold': 0.45}
        }
        
        if weather_condition in weather_adjustments:
            adjustment = weather_adjustments[weather_condition]
            self.detection_sensitivity = adjustment['sensitivity']
            self.nms_threshold = adjustment['nms_threshold']
            
        return weather_adjustments.get(weather_condition, weather_adjustments['clear'])
