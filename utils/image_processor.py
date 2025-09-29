import cv2
import numpy as np
from PIL import Image, ImageEnhance
import time
from datetime import datetime

class ImageProcessor:
    """
    Image processing utility optimized for Indian traffic conditions
    Handles monsoon visibility, dust storms, varied lighting conditions
    """
    
    def __init__(self):
        # Indian weather-specific processing parameters
        self.weather_configs = {
            'clear': {
                'contrast_factor': 1.0,
                'brightness_factor': 1.0,
                'saturation_factor': 1.0,
                'noise_reduction': False,
                'edge_enhancement': False
            },
            'rain': {
                'contrast_factor': 1.3,
                'brightness_factor': 1.1,
                'saturation_factor': 0.8,
                'noise_reduction': True,
                'edge_enhancement': True,
                'rain_removal': True
            },
            'fog': {
                'contrast_factor': 1.5,
                'brightness_factor': 1.2,
                'saturation_factor': 1.2,
                'noise_reduction': True,
                'edge_enhancement': True,
                'fog_removal': True
            },
            'dust_storm': {
                'contrast_factor': 1.4,
                'brightness_factor': 1.3,
                'saturation_factor': 0.9,
                'noise_reduction': True,
                'edge_enhancement': True,
                'dust_filtering': True
            },
            'night': {
                'contrast_factor': 1.2,
                'brightness_factor': 1.4,
                'saturation_factor': 1.1,
                'noise_reduction': True,
                'edge_enhancement': False,
                'low_light_enhancement': True
            }
        }
        
        # Vehicle detection enhancement parameters
        self.detection_enhancements = {
            'auto_rickshaw_colors': [(255, 255, 0), (0, 255, 255)],  # Yellow, cyan
            'bus_colors': [(0, 0, 255), (255, 255, 255)],  # Red, white
            'motorcycle_enhancement': True
        }
        
        # Image quality metrics
        self.quality_thresholds = {
            'min_brightness': 30,
            'max_brightness': 220,
            'min_contrast': 0.3,
            'max_noise_level': 0.7
        }
    
    def process_frame(self, frame, weather_condition='clear', enhance_for_detection=True):
        """
        Main frame processing function for Indian traffic conditions
        """
        try:
            if frame is None or frame.size == 0:
                return None
            
            # Get weather-specific configuration
            config = self.weather_configs.get(weather_condition, self.weather_configs['clear'])
            
            # Apply weather-specific processing
            processed_frame = self._apply_weather_processing(frame, weather_condition, config)
            
            # Enhance for vehicle detection if requested
            if enhance_for_detection:
                processed_frame = self._enhance_for_detection(processed_frame, weather_condition)
            
            # Quality assessment and adjustment
            processed_frame = self._adjust_quality(processed_frame)
            
            return processed_frame
            
        except Exception as e:
            print(f"Frame processing error: {e}")
            return frame  # Return original frame if processing fails
    
    def _apply_weather_processing(self, frame, weather_condition, config):
        """Apply weather-specific image processing"""
        processed = frame.copy()
        
        try:
            if weather_condition == 'rain':
                processed = self._remove_rain_effects(processed)
            elif weather_condition == 'fog':
                processed = self._remove_fog_effects(processed)
            elif weather_condition == 'dust_storm':
                processed = self._remove_dust_effects(processed)
            elif weather_condition == 'night':
                processed = self._enhance_low_light(processed)
            
            # Apply common enhancements
            processed = self._adjust_contrast_brightness(processed, config)
            
            if config.get('noise_reduction', False):
                processed = self._reduce_noise(processed)
            
            if config.get('edge_enhancement', False):
                processed = self._enhance_edges(processed)
            
        except Exception as e:
            print(f"Weather processing error: {e}")
            processed = frame
        
        return processed
    
    def _remove_rain_effects(self, frame):
        """Remove rain streaks and improve visibility in monsoon conditions"""
        # Convert to different color spaces for rain removal
        lab = cv2.cvtColor(frame, cv2.COLOR_BGR2LAB)
        l, a, b = cv2.split(lab)
        
        # Apply CLAHE (Contrast Limited Adaptive Histogram Equalization) to L channel
        clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8))
        l = clahe.apply(l)
        
        # Merge channels and convert back
        enhanced = cv2.merge([l, a, b])
        result = cv2.cvtColor(enhanced, cv2.COLOR_LAB2BGR)
        
        # Morphological operations to remove rain streaks
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
        result = cv2.morphologyEx(result, cv2.MORPH_CLOSE, kernel)
        
        return result
    
    def _remove_fog_effects(self, frame):
        """Remove fog effects using dark channel prior and atmospheric light estimation"""
        # Convert to float for processing
        img = frame.astype(np.float64) / 255.0
        
        # Dark channel prior
        dark_channel = np.min(img, axis=2)
        
        # Estimate atmospheric light
        flat_dark = dark_channel.flatten()
        flat_dark.sort()
        num_pixels = int(0.001 * len(flat_dark))  # Top 0.1% brightest pixels
        threshold = flat_dark[-num_pixels] if num_pixels > 0 else flat_dark[-1]
        
        # Atmospheric light estimation
        atmospheric_light = 0.7  # Simplified estimation
        
        # Transmission estimation
        omega = 0.95  # Keep some haze for realism
        transmission = 1 - omega * (dark_channel / atmospheric_light)
        transmission = np.maximum(transmission, 0.1)  # Prevent division by zero
        
        # Recover radiance
        result = np.zeros_like(img)
        for c in range(3):
            result[:, :, c] = (img[:, :, c] - atmospheric_light) / transmission + atmospheric_light
        
        # Convert back to uint8
        result = np.clip(result * 255, 0, 255).astype(np.uint8)
        
        return result
    
    def _remove_dust_effects(self, frame):
        """Remove dust and improve visibility during dust storms"""
        # Convert to HSV for better dust filtering
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        
        # Increase saturation to counter dust desaturation
        hsv[:, :, 1] = cv2.multiply(hsv[:, :, 1], 1.3)
        
        # Apply bilateral filtering to reduce dust noise while preserving edges
        filtered = cv2.bilateralFilter(frame, 9, 75, 75)
        
        # Combine HSV enhancement with bilateral filtering
        enhanced_hsv = cv2.cvtColor(filtered, cv2.COLOR_BGR2HSV)
        enhanced_hsv[:, :, 1] = hsv[:, :, 1]  # Use enhanced saturation
        
        result = cv2.cvtColor(enhanced_hsv, cv2.COLOR_HSV2BGR)
        
        return result
    
    def _enhance_low_light(self, frame):
        """Enhance visibility for night conditions"""
        # Convert to LAB color space
        lab = cv2.cvtColor(frame, cv2.COLOR_BGR2LAB)
        l, a, b = cv2.split(lab)
        
        # Apply CLAHE to L channel for better contrast
        clahe = cv2.createCLAHE(clipLimit=4.0, tileGridSize=(8, 8))
        l = clahe.apply(l)
        
        # Merge and convert back
        enhanced = cv2.merge([l, a, b])
        result = cv2.cvtColor(enhanced, cv2.COLOR_LAB2BGR)
        
        # Additional gamma correction for night scenes
        gamma = 1.5
        inv_gamma = 1.0 / gamma
        table = np.array([((i / 255.0) ** inv_gamma) * 255 for i in np.arange(0, 256)]).astype("uint8")
        result = cv2.LUT(result, table)
        
        return result
    
    def _adjust_contrast_brightness(self, frame, config):
        """Adjust contrast and brightness based on configuration"""
        # Convert to PIL for easier manipulation
        pil_image = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
        
        # Adjust brightness
        brightness_enhancer = ImageEnhance.Brightness(pil_image)
        enhanced = brightness_enhancer.enhance(config['brightness_factor'])
        
        # Adjust contrast
        contrast_enhancer = ImageEnhance.Contrast(enhanced)
        enhanced = contrast_enhancer.enhance(config['contrast_factor'])
        
        # Adjust saturation
        saturation_enhancer = ImageEnhance.Color(enhanced)
        enhanced = saturation_enhancer.enhance(config['saturation_factor'])
        
        # Convert back to OpenCV format
        result = cv2.cvtColor(np.array(enhanced), cv2.COLOR_RGB2BGR)
        
        return result
    
    def _reduce_noise(self, frame):
        """Apply noise reduction optimized for traffic scenes"""
        # Use Non-local Means Denoising
        if len(frame.shape) == 3:
            denoised = cv2.fastNlMeansDenoisingColored(frame, None, 10, 10, 7, 21)
        else:
            denoised = cv2.fastNlMeansDenoising(frame, None, 10, 7, 21)
        
        return denoised
    
    def _enhance_edges(self, frame):
        """Enhance edges for better vehicle detection"""
        # Convert to grayscale for edge detection
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # Apply Gaussian blur
        blurred = cv2.GaussianBlur(gray, (3, 3), 0)
        
        # Edge detection using Canny
        edges = cv2.Canny(blurred, 50, 150)
        
        # Create edge mask
        edge_mask = cv2.merge([edges, edges, edges])
        
        # Combine with original frame
        alpha = 0.1  # Edge enhancement strength
        enhanced = cv2.addWeighted(frame, 1 - alpha, edge_mask, alpha, 0)
        
        return enhanced
    
    def _enhance_for_detection(self, frame, weather_condition):
        """Enhance frame specifically for vehicle detection"""
        enhanced = frame.copy()
        
        try:
            # Enhance auto-rickshaw visibility (important for Indian traffic)
            enhanced = self._enhance_auto_rickshaw_detection(enhanced)
            
            # Enhance motorcycle detection
            if self.detection_enhancements['motorcycle_enhancement']:
                enhanced = self._enhance_motorcycle_detection(enhanced)
            
            # Weather-specific detection enhancements
            if weather_condition in ['rain', 'fog']:
                enhanced = self._enhance_wet_conditions_detection(enhanced)
            
        except Exception as e:
            print(f"Detection enhancement error: {e}")
        
        return enhanced
    
    def _enhance_auto_rickshaw_detection(self, frame):
        """Enhance auto-rickshaw detection using color-based methods"""
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        
        # Yellow auto-rickshaw enhancement
        yellow_lower = np.array([20, 100, 100])
        yellow_upper = np.array([30, 255, 255])
        yellow_mask = cv2.inRange(hsv, yellow_lower, yellow_upper)
        
        # Green auto-rickshaw enhancement (some regions)
        green_lower = np.array([40, 100, 100])
        green_upper = np.array([80, 255, 255])
        green_mask = cv2.inRange(hsv, green_lower, green_upper)
        
        # Combine masks
        auto_mask = cv2.bitwise_or(yellow_mask, green_mask)
        
        # Enhance auto-rickshaw regions
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        auto_mask = cv2.morphologyEx(auto_mask, cv2.MORPH_CLOSE, kernel)
        
        # Apply enhancement to detected regions
        enhanced_regions = cv2.bitwise_and(frame, frame, mask=auto_mask)
        enhanced_regions = cv2.addWeighted(enhanced_regions, 1.3, enhanced_regions, 0, 0)
        
        # Combine with original
        result = frame.copy()
        result[auto_mask > 0] = enhanced_regions[auto_mask > 0]
        
        return result
    
    def _enhance_motorcycle_detection(self, frame):
        """Enhance motorcycle detection for Indian traffic conditions"""
        # Motorcycles often carry multiple passengers in India
        # Enhance thin, elongated objects
        
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # Use morphological operations to enhance thin objects
        kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (1, 7))  # Vertical kernel
        enhanced_vertical = cv2.morphologyEx(gray, cv2.MORPH_TOPHAT, kernel)
        
        kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (7, 1))  # Horizontal kernel
        enhanced_horizontal = cv2.morphologyEx(gray, cv2.MORPH_TOPHAT, kernel)
        
        # Combine enhancements
        enhanced = cv2.add(enhanced_vertical, enhanced_horizontal)
        
        # Convert back to color and blend with original
        enhanced_color = cv2.merge([enhanced, enhanced, enhanced])
        result = cv2.addWeighted(frame, 0.8, enhanced_color, 0.2, 0)
        
        return result
    
    def _enhance_wet_conditions_detection(self, frame):
        """Enhance detection capabilities in wet conditions"""
        # Increase contrast and reduce reflections
        lab = cv2.cvtColor(frame, cv2.COLOR_BGR2LAB)
        l, a, b = cv2.split(lab)
        
        # Reduce extreme highlights (reflections)
        l = np.where(l > 200, l * 0.8, l).astype(np.uint8)
        
        # Enhance mid-tones
        l = np.where((l > 50) & (l < 200), l * 1.2, l).astype(np.uint8)
        
        enhanced = cv2.merge([l, a, b])
        result = cv2.cvtColor(enhanced, cv2.COLOR_LAB2BGR)
        
        return result
    
    def _adjust_quality(self, frame):
        """Assess and adjust image quality"""
        # Calculate brightness
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        brightness = np.mean(gray)
        
        # Adjust if too dark or too bright
        if brightness < self.quality_thresholds['min_brightness']:
            # Too dark, brighten
            frame = cv2.convertScaleAbs(frame, alpha=1.0, beta=30)
        elif brightness > self.quality_thresholds['max_brightness']:
            # Too bright, darken
            frame = cv2.convertScaleAbs(frame, alpha=0.8, beta=-20)
        
        return frame
    
    def assess_visibility_conditions(self, frame):
        """Assess visibility conditions for adaptive processing"""
        try:
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            
            # Calculate metrics
            brightness = np.mean(gray)
            contrast = np.std(gray)
            
            # Estimate visibility based on metrics
            if brightness < 50 and contrast < 30:
                return 'poor_night'
            elif contrast < 20:
                return 'foggy'
            elif brightness > 200 and contrast < 40:
                return 'overexposed'
            elif brightness > 150:
                return 'good'
            else:
                return 'moderate'
                
        except Exception as e:
            print(f"Visibility assessment error: {e}")
            return 'unknown'
    
    def extract_lane_regions(self, frame):
        """Extract lane regions for traffic analysis"""
        height, width = frame.shape[:2]
        
        # Define lane regions for Indian roads (often 2-4 lanes)
        lane_regions = {
            'left_lane': frame[height//3:2*height//3, 0:width//4],
            'center_left': frame[height//3:2*height//3, width//4:width//2],
            'center_right': frame[height//3:2*height//3, width//2:3*width//4],
            'right_lane': frame[height//3:2*height//3, 3*width//4:width]
        }
        
        return lane_regions
    
    def detect_road_conditions(self, frame):
        """Detect road surface conditions (wet, dry, damaged)"""
        try:
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            
            # Calculate texture measures
            # Use Local Binary Pattern for texture analysis
            radius = 1
            n_points = 8 * radius
            
            # Simplified texture analysis
            # High variance suggests rough/damaged roads
            # Low variance with high reflectance suggests wet roads
            
            # Calculate local variance
            kernel = np.ones((9, 9), np.float32) / 81
            mean = cv2.filter2D(gray.astype(np.float32), -1, kernel)
            sqr_mean = cv2.filter2D((gray.astype(np.float32))**2, -1, kernel)
            variance = sqr_mean - mean**2
            
            avg_variance = np.mean(variance)
            avg_brightness = np.mean(gray)
            
            # Classification based on variance and brightness
            if avg_variance < 100 and avg_brightness > 120:
                return 'wet'
            elif avg_variance > 500:
                return 'damaged'
            else:
                return 'dry'
                
        except Exception as e:
            print(f"Road condition detection error: {e}")
            return 'unknown'
    
    def get_processing_stats(self):
        """Get image processing statistics"""
        return {
            'supported_weather_conditions': list(self.weather_configs.keys()),
            'quality_thresholds': self.quality_thresholds,
            'indian_vehicle_enhancements': [
                'auto_rickshaw_color_enhancement',
                'motorcycle_multi_passenger_detection',
                'mixed_traffic_optimization'
            ]
        }
