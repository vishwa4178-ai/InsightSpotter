import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from collections import defaultdict, deque
import json

class AdaptiveTimingAlgorithm:
    """
    Adaptive traffic signal timing algorithm for Indian traffic conditions
    Uses machine learning and historical data to optimize signal timing
    """
    
    def __init__(self):
        # Traffic pattern recognition
        self.traffic_patterns = {
            'morning_rush': {'start': 7, 'end': 10, 'pattern': 'heavy_inbound'},
            'lunch_hour': {'start': 12, 'end': 14, 'pattern': 'moderate_mixed'},
            'evening_rush': {'start': 17, 'end': 20, 'pattern': 'heavy_outbound'},
            'night': {'start': 22, 'end': 6, 'pattern': 'light'}
        }
        
        # Historical traffic data
        self.historical_data = defaultdict(list)
        self.recent_measurements = deque(maxlen=100)
        
        # Current traffic metrics
        self.current_density = {
            'north': 0, 'south': 0, 'east': 0, 'west': 0
        }
        
        self.current_flow_rates = {
            'north': 0, 'south': 0, 'east': 0, 'west': 0
        }
        
        self.queue_lengths = {
            'north': 0, 'south': 0, 'east': 0, 'west': 0
        }
        
        # Adaptive parameters
        self.learning_rate = 0.1
        self.prediction_weights = {
            'historical': 0.4,
            'current': 0.4,
            'pattern': 0.2
        }
        
        # Performance metrics
        self.performance_history = defaultdict(list)
        
        # Indian traffic specific parameters
        self.indian_factors = {
            'mixed_vehicle_factor': 1.2,  # Account for mixed vehicle types
            'lane_discipline_factor': 0.8,  # Account for poor lane discipline
            'weather_factor': 1.0,  # Weather impact multiplier
            'festival_factor': 1.0,  # Festival/special event multiplier
            'monsoon_factor': 1.3  # Monsoon season multiplier
        }
    
    def update_traffic_data(self, direction, density, flow_rate, queue_length, vehicle_types=None):
        """Update real-time traffic data for adaptive timing"""
        timestamp = datetime.now()
        
        # Update current metrics
        self.current_density[direction] = density
        self.current_flow_rates[direction] = flow_rate
        self.queue_lengths[direction] = queue_length
        
        # Record measurement
        measurement = {
            'timestamp': timestamp,
            'direction': direction,
            'density': density,
            'flow_rate': flow_rate,
            'queue_length': queue_length,
            'vehicle_types': vehicle_types or {}
        }
        
        self.recent_measurements.append(measurement)
        
        # Update historical data
        hour_key = timestamp.strftime('%Y-%m-%d-%H')
        self.historical_data[hour_key].append(measurement)
        
        # Apply Indian traffic factors
        self._apply_indian_traffic_factors(measurement)
    
    def _apply_indian_traffic_factors(self, measurement):
        """Apply Indian traffic specific factors to measurements"""
        # Mixed vehicle type adjustment
        if measurement['vehicle_types']:
            mixed_factor = self._calculate_mixed_vehicle_factor(measurement['vehicle_types'])
            measurement['density'] *= mixed_factor
        
        # Lane discipline factor
        measurement['effective_capacity'] = measurement['density'] * self.indian_factors['lane_discipline_factor']
        
        # Weather adjustment
        measurement['weather_adjusted_flow'] = measurement['flow_rate'] * self.indian_factors['weather_factor']
    
    def _calculate_mixed_vehicle_factor(self, vehicle_types):
        """Calculate adjustment factor for mixed vehicle types"""
        # Vehicle capacity factors (passenger car units)
        pcu_factors = {
            'car': 1.0,
            'motorcycle': 0.3,
            'auto_rickshaw': 0.8,
            'bus': 2.5,
            'truck': 2.0,
            'bicycle': 0.2
        }
        
        total_pcu = 0
        total_vehicles = sum(vehicle_types.values())
        
        if total_vehicles > 0:
            for vehicle_type, count in vehicle_types.items():
                pcu = pcu_factors.get(vehicle_type, 1.0)
                total_pcu += count * pcu
            
            # Calculate mixed vehicle factor
            avg_pcu = total_pcu / total_vehicles
            return min(2.0, max(0.5, avg_pcu))
        
        return 1.0
    
    def calculate_optimal_timing(self, current_signal_state):
        """Calculate optimal signal timing based on current conditions"""
        try:
            # Get current traffic pattern
            current_pattern = self._identify_current_pattern()
            
            # Predict traffic demand
            predicted_demand = self._predict_traffic_demand()
            
            # Calculate base timing
            base_timing = self._calculate_base_timing(predicted_demand)
            
            # Apply adaptive adjustments
            adaptive_timing = self._apply_adaptive_adjustments(base_timing, current_pattern)
            
            # Apply Indian traffic optimizations
            optimized_timing = self._apply_indian_optimizations(adaptive_timing)
            
            return optimized_timing
            
        except Exception as e:
            print(f"Adaptive timing calculation error: {e}")
            return self._get_default_timing()
    
    def _identify_current_pattern(self):
        """Identify current traffic pattern based on time and historical data"""
        current_hour = datetime.now().hour
        
        # Check predefined patterns
        for pattern_name, pattern_info in self.traffic_patterns.items():
            if pattern_info['start'] <= current_hour <= pattern_info['end']:
                return pattern_info['pattern']
        
        # Analyze recent data for pattern
        if len(self.recent_measurements) >= 10:
            recent_density = np.mean([m['density'] for m in list(self.recent_measurements)[-10:]])
            
            if recent_density > 70:
                return 'heavy'
            elif recent_density > 40:
                return 'moderate'
            else:
                return 'light'
        
        return 'moderate'
    
    def _predict_traffic_demand(self):
        """Predict traffic demand for next signal cycle"""
        predictions = {}
        
        for direction in ['north', 'south', 'east', 'west']:
            # Historical average for this time
            historical_avg = self._get_historical_average(direction)
            
            # Current trend
            current_trend = self._calculate_trend(direction)
            
            # Pattern-based prediction
            pattern_prediction = self._get_pattern_prediction(direction)
            
            # Weighted combination
            prediction = (
                historical_avg * self.prediction_weights['historical'] +
                current_trend * self.prediction_weights['current'] +
                pattern_prediction * self.prediction_weights['pattern']
            )
            
            predictions[direction] = max(0, min(100, prediction))
        
        return predictions
    
    def _get_historical_average(self, direction):
        """Get historical average for current time period"""
        current_time = datetime.now()
        current_hour = current_time.hour
        
        # Look for similar time periods in historical data
        similar_periods = []
        
        for hour_key, measurements in self.historical_data.items():
            try:
                hour_time = datetime.strptime(hour_key, '%Y-%m-%d-%H')
                if hour_time.hour == current_hour:
                    direction_measurements = [m for m in measurements if m['direction'] == direction]
                    if direction_measurements:
                        avg_density = np.mean([m['density'] for m in direction_measurements])
                        similar_periods.append(avg_density)
            except:
                continue
        
        if similar_periods:
            return np.mean(similar_periods)
        
        return self.current_density[direction]
    
    def _calculate_trend(self, direction):
        """Calculate current traffic trend"""
        direction_measurements = [
            m for m in self.recent_measurements 
            if m['direction'] == direction
        ]
        
        if len(direction_measurements) < 3:
            return self.current_density[direction]
        
        # Calculate trend over last measurements
        recent_densities = [m['density'] for m in direction_measurements[-5:]]
        
        if len(recent_densities) >= 2:
            # Simple linear trend
            x = np.arange(len(recent_densities))
            coeffs = np.polyfit(x, recent_densities, 1)
            trend_slope = coeffs[0]
            
            # Project trend forward
            next_value = recent_densities[-1] + trend_slope
            return max(0, min(100, next_value))
        
        return self.current_density[direction]
    
    def _get_pattern_prediction(self, direction):
        """Get prediction based on known traffic patterns"""
        current_pattern = self._identify_current_pattern()
        
        pattern_adjustments = {
            'heavy_inbound': {'north': 80, 'south': 20, 'east': 50, 'west': 50},
            'heavy_outbound': {'north': 20, 'south': 80, 'east': 50, 'west': 50},
            'moderate_mixed': {'north': 50, 'south': 50, 'east': 50, 'west': 50},
            'light': {'north': 20, 'south': 20, 'east': 20, 'west': 20}
        }
        
        if current_pattern in pattern_adjustments:
            return pattern_adjustments[current_pattern][direction]
        
        return 40  # Default moderate traffic
    
    def _calculate_base_timing(self, predicted_demand):
        """Calculate base signal timing from predicted demand"""
        timing = {}
        
        # Calculate green time for each direction based on demand
        total_demand = sum(predicted_demand.values())
        
        if total_demand > 0:
            # North-South timing
            ns_demand = predicted_demand['north'] + predicted_demand['south']
            ew_demand = predicted_demand['east'] + predicted_demand['west']
            
            # Base cycle time (should be between 60-180 seconds)
            base_cycle = 120
            
            # Allocate time proportionally
            ns_proportion = ns_demand / (ns_demand + ew_demand) if (ns_demand + ew_demand) > 0 else 0.5
            ew_proportion = 1 - ns_proportion
            
            # Green times (leaving time for yellow and all-red)
            available_green_time = base_cycle - 14  # 2 yellows (5s each) + 2 all-reds (2s each)
            
            timing['north_south_green'] = max(20, min(90, int(available_green_time * ns_proportion)))
            timing['east_west_green'] = max(20, min(90, int(available_green_time * ew_proportion)))
            timing['yellow'] = 5
            timing['all_red'] = 2
            
        else:
            # Default timing when no demand data
            timing = self._get_default_timing()
        
        return timing
    
    def _apply_adaptive_adjustments(self, base_timing, current_pattern):
        """Apply adaptive adjustments based on real-time conditions"""
        adjusted_timing = base_timing.copy()
        
        # Queue length adjustments
        for direction_pair in [('north_south', ['north', 'south']), ('east_west', ['east', 'west'])]:
            timing_key = f"{direction_pair[0]}_green"
            directions = direction_pair[1]
            
            # Calculate average queue length for direction pair
            avg_queue = np.mean([self.queue_lengths[d] for d in directions])
            
            if avg_queue > 8:
                # Long queues, increase green time
                adjusted_timing[timing_key] = min(120, adjusted_timing[timing_key] + 15)
            elif avg_queue < 2:
                # Short queues, decrease green time
                adjusted_timing[timing_key] = max(20, adjusted_timing[timing_key] - 10)
        
        # Flow rate adjustments
        ns_flow = (self.current_flow_rates['north'] + self.current_flow_rates['south']) / 2
        ew_flow = (self.current_flow_rates['east'] + self.current_flow_rates['west']) / 2
        
        if ns_flow > ew_flow * 1.5:
            # North-South has much higher flow
            adjusted_timing['north_south_green'] += 10
            adjusted_timing['east_west_green'] = max(20, adjusted_timing['east_west_green'] - 5)
        elif ew_flow > ns_flow * 1.5:
            # East-West has much higher flow
            adjusted_timing['east_west_green'] += 10
            adjusted_timing['north_south_green'] = max(20, adjusted_timing['north_south_green'] - 5)
        
        return adjusted_timing
    
    def _apply_indian_optimizations(self, timing):
        """Apply Indian traffic specific optimizations"""
        optimized_timing = timing.copy()
        
        # Account for slow vehicle clearance
        clearance_factor = self.indian_factors['mixed_vehicle_factor']
        optimized_timing['yellow'] = max(5, int(timing['yellow'] * clearance_factor))
        optimized_timing['all_red'] = max(2, int(timing['all_red'] * clearance_factor))
        
        # Monsoon adjustments
        if self.indian_factors['weather_factor'] > 1.2:  # Monsoon conditions
            # Increase clearance times
            optimized_timing['yellow'] += 1
            optimized_timing['all_red'] += 1
            
            # Slightly increase green times for safety
            optimized_timing['north_south_green'] += 5
            optimized_timing['east_west_green'] += 5
        
        # Festival/special event adjustments
        if self.indian_factors['festival_factor'] > 1.0:
            # Increase all green times during festivals
            optimized_timing['north_south_green'] = int(optimized_timing['north_south_green'] * self.indian_factors['festival_factor'])
            optimized_timing['east_west_green'] = int(optimized_timing['east_west_green'] * self.indian_factors['festival_factor'])
        
        return optimized_timing
    
    def _get_default_timing(self):
        """Get default signal timing"""
        return {
            'north_south_green': 45,
            'east_west_green': 45,
            'yellow': 5,
            'all_red': 2
        }
    
    def update_weather_conditions(self, weather_condition):
        """Update weather-based adjustment factors"""
        weather_factors = {
            'clear': 1.0,
            'rain': 1.3,
            'fog': 1.4,
            'dust_storm': 1.2,
            'night': 1.1
        }
        
        self.indian_factors['weather_factor'] = weather_factors.get(weather_condition, 1.0)
    
    def update_special_event_factor(self, event_factor):
        """Update special event multiplier (festivals, events, etc.)"""
        self.indian_factors['festival_factor'] = max(1.0, min(2.0, event_factor))
    
    def get_current_density(self):
        """Get current traffic density for all directions"""
        return self.current_density.copy()
    
    def get_performance_metrics(self):
        """Get algorithm performance metrics"""
        if not self.performance_history:
            return {}
        
        recent_performance = []
        for metrics_list in self.performance_history.values():
            recent_performance.extend(metrics_list[-10:])  # Last 10 records per hour
        
        if not recent_performance:
            return {}
        
        avg_wait_time = np.mean([p['avg_wait_time'] for p in recent_performance])
        avg_throughput = np.mean([p['throughput'] for p in recent_performance])
        avg_efficiency = np.mean([p['efficiency'] for p in recent_performance])
        
        return {
            'average_wait_time': round(avg_wait_time, 2),
            'average_throughput': round(avg_throughput, 2),
            'average_efficiency': round(avg_efficiency, 2),
            'total_measurements': len(recent_performance)
        }
    
    def record_performance(self, wait_time, throughput, efficiency):
        """Record performance metrics for algorithm evaluation"""
        timestamp = datetime.now()
        hour_key = timestamp.strftime('%Y-%m-%d-%H')
        
        performance_record = {
            'timestamp': timestamp,
            'avg_wait_time': wait_time,
            'throughput': throughput,
            'efficiency': efficiency
        }
        
        self.performance_history[hour_key].append(performance_record)
        
        # Keep only recent data
        if len(self.performance_history[hour_key]) > 100:
            self.performance_history[hour_key] = self.performance_history[hour_key][-100:]
    
    def optimize_for_rush_hour(self, is_rush_hour=True):
        """Optimize algorithm parameters for rush hour conditions"""
        if is_rush_hour:
            # Increase responsiveness during rush hour
            self.learning_rate = 0.15
            self.prediction_weights['current'] = 0.5
            self.prediction_weights['historical'] = 0.3
            self.prediction_weights['pattern'] = 0.2
        else:
            # Normal parameters
            self.learning_rate = 0.1
            self.prediction_weights['current'] = 0.4
            self.prediction_weights['historical'] = 0.4
            self.prediction_weights['pattern'] = 0.2
    
    def export_learning_data(self):
        """Export learning data for analysis and model training"""
        export_data = {
            'historical_data': dict(self.historical_data),
            'performance_history': dict(self.performance_history),
            'indian_factors': self.indian_factors,
            'traffic_patterns': self.traffic_patterns
        }
        
        return json.dumps(export_data, default=str, indent=2)
    
    def import_learning_data(self, data_json):
        """Import previously exported learning data"""
        try:
            data = json.loads(data_json)
            
            # Import historical data
            if 'historical_data' in data:
                self.historical_data.update(data['historical_data'])
            
            # Import performance history
            if 'performance_history' in data:
                self.performance_history.update(data['performance_history'])
            
            # Update factors and patterns
            if 'indian_factors' in data:
                self.indian_factors.update(data['indian_factors'])
            
            if 'traffic_patterns' in data:
                self.traffic_patterns.update(data['traffic_patterns'])
            
            return True
        except Exception as e:
            print(f"Failed to import learning data: {e}")
            return False
