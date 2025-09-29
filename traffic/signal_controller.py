import time
import threading
from datetime import datetime, timedelta
from collections import defaultdict

class SignalController:
    """
    Smart traffic signal controller for Indian traffic conditions
    Manages signal timing, emergency overrides, and adaptive control
    """
    
    def __init__(self):
        # Signal states
        self.current_state = {
            'north_south': 'red',
            'east_west': 'green',
            'countdown': 30,
            'emergency_active': False,
            'manual_override': False,
            'last_change': datetime.now()
        }
        
        # Timing configurations
        self.timing_config = {
            'min_green': 30,   # Minimum green time in seconds
            'max_green': 90,   # Maximum green time in seconds
            'yellow': 5,       # Yellow light duration
            'all_red': 2,      # All red clearance time
            'emergency_duration': 60  # Emergency override duration
        }
        
        # Traffic flow data
        self.traffic_flow = {
            'north_south': {'density': 0, 'queue_length': 0, 'avg_wait_time': 0},
            'east_west': {'density': 0, 'queue_length': 0, 'avg_wait_time': 0}
        }
        
        # Historical timing data
        self.timing_history = defaultdict(list)
        
        # Control flags
        self.running = True
        self.manual_override_active = False
        self.emergency_override_active = False
        
        # Start signal control thread
        self.control_thread = threading.Thread(target=self._signal_control_loop, daemon=True)
        self.control_thread.start()
    
    def _signal_control_loop(self):
        """Main signal control loop running in separate thread"""
        while self.running:
            try:
                if not self.manual_override_active and not self.emergency_override_active:
                    self._update_automatic_signals()
                
                # Update countdown
                if self.current_state['countdown'] > 0:
                    self.current_state['countdown'] -= 1
                else:
                    if not self.manual_override_active and not self.emergency_override_active:
                        self._switch_signals()
                
                time.sleep(1)  # Update every second
                
            except Exception as e:
                print(f"Signal control error: {e}")
                time.sleep(1)
    
    def _update_automatic_signals(self):
        """Update signals based on traffic conditions"""
        # Get current traffic density
        ns_density = self.traffic_flow['north_south']['density']
        ew_density = self.traffic_flow['east_west']['density']
        
        # Calculate optimal green time based on traffic density
        if self.current_state['north_south'] == 'green':
            # Check if we should extend or reduce green time
            if ns_density > 70 and self.current_state['countdown'] < 20:
                # Heavy traffic, extend green time
                extension = min(30, self.timing_config['max_green'] - (60 - self.current_state['countdown']))
                self.current_state['countdown'] = min(self.timing_config['max_green'], 
                                                    self.current_state['countdown'] + extension)
            elif ns_density < 20 and self.current_state['countdown'] > 40:
                # Light traffic, reduce green time
                self.current_state['countdown'] = max(self.timing_config['min_green'], 30)
        
        elif self.current_state['east_west'] == 'green':
            # Similar logic for east-west direction
            if ew_density > 70 and self.current_state['countdown'] < 20:
                extension = min(30, self.timing_config['max_green'] - (60 - self.current_state['countdown']))
                self.current_state['countdown'] = min(self.timing_config['max_green'], 
                                                    self.current_state['countdown'] + extension)
            elif ew_density < 20 and self.current_state['countdown'] > 40:
                self.current_state['countdown'] = max(self.timing_config['min_green'], 30)
    
    def _switch_signals(self):
        """Switch traffic signals according to cycle"""
        current_time = datetime.now()
        
        if self.current_state['north_south'] == 'green':
            # Switch to yellow, then red
            self.current_state['north_south'] = 'yellow'
            self.current_state['countdown'] = self.timing_config['yellow']
            
        elif self.current_state['north_south'] == 'yellow':
            # Switch to red, start all-red clearance
            self.current_state['north_south'] = 'red'
            self.current_state['east_west'] = 'red'
            self.current_state['countdown'] = self.timing_config['all_red']
            
        elif self.current_state['east_west'] == 'red' and self.current_state['north_south'] == 'red':
            # Start east-west green
            self.current_state['east_west'] = 'green'
            self.current_state['countdown'] = self._calculate_green_time('east_west')
            
        elif self.current_state['east_west'] == 'green':
            # Switch to yellow
            self.current_state['east_west'] = 'yellow'
            self.current_state['countdown'] = self.timing_config['yellow']
            
        elif self.current_state['east_west'] == 'yellow':
            # Switch to red, start all-red clearance
            self.current_state['east_west'] = 'red'
            self.current_state['north_south'] = 'red'
            self.current_state['countdown'] = self.timing_config['all_red']
            
        else:
            # Start north-south green
            self.current_state['north_south'] = 'green'
            self.current_state['countdown'] = self._calculate_green_time('north_south')
        
        # Update timing history
        self._record_timing_data(current_time)
    
    def _calculate_green_time(self, direction):
        """Calculate optimal green time for direction based on traffic conditions"""
        density = self.traffic_flow[direction]['density']
        queue_length = self.traffic_flow[direction]['queue_length']
        
        # Base green time
        base_time = self.timing_config['min_green']
        
        # Adjust based on density
        if density > 80:
            green_time = self.timing_config['max_green']
        elif density > 60:
            green_time = base_time + 30
        elif density > 40:
            green_time = base_time + 15
        else:
            green_time = base_time
        
        # Adjust based on queue length
        if queue_length > 10:
            green_time += 15
        elif queue_length > 5:
            green_time += 10
        
        # Ensure within limits
        green_time = max(self.timing_config['min_green'], 
                        min(self.timing_config['max_green'], green_time))
        
        return green_time
    
    def update_traffic_flow(self, direction, density, queue_length, avg_wait_time=0):
        """Update traffic flow data for adaptive timing"""
        if direction in self.traffic_flow:
            self.traffic_flow[direction] = {
                'density': density,
                'queue_length': queue_length,
                'avg_wait_time': avg_wait_time,
                'last_updated': datetime.now()
            }
    
    def manual_override(self, direction, signal_state):
        """Manually override signal state"""
        self.manual_override_active = True
        
        if direction == 'north_south':
            self.current_state['north_south'] = signal_state
            self.current_state['east_west'] = 'red'
        elif direction == 'east_west':
            self.current_state['east_west'] = signal_state
            self.current_state['north_south'] = 'red'
        
        self.current_state['manual_override'] = True
        self.current_state['countdown'] = 60  # Default override duration
    
    def emergency_override(self, direction='all_red', duration=None):
        """Activate emergency override (all signals red or priority direction)"""
        self.emergency_override_active = True
        override_duration = duration or self.timing_config['emergency_duration']
        
        if direction == 'all_red':
            self.current_state['north_south'] = 'red'
            self.current_state['east_west'] = 'red'
        else:
            # Give priority to emergency vehicle direction
            if direction in ['north', 'south']:
                self.current_state['north_south'] = 'green'
                self.current_state['east_west'] = 'red'
            elif direction in ['east', 'west']:
                self.current_state['east_west'] = 'green'
                self.current_state['north_south'] = 'red'
        
        self.current_state['emergency_active'] = True
        self.current_state['countdown'] = override_duration
        
        # Auto-resume after duration
        threading.Timer(override_duration, self.resume_automatic).start()
    
    def resume_automatic(self):
        """Resume automatic signal control"""
        self.manual_override_active = False
        self.emergency_override_active = False
        self.current_state['manual_override'] = False
        self.current_state['emergency_active'] = False
        
        # Reset to a safe state
        self.current_state['north_south'] = 'red'
        self.current_state['east_west'] = 'red'
        self.current_state['countdown'] = self.timing_config['all_red']
    
    def get_current_state(self):
        """Get current signal state"""
        return self.current_state.copy()
    
    def get_traffic_flow_data(self):
        """Get current traffic flow data"""
        return self.traffic_flow.copy()
    
    def update_timing(self, min_green=None, max_green=None, yellow=None):
        """Update timing configuration"""
        if min_green is not None:
            self.timing_config['min_green'] = max(10, min_green)
        if max_green is not None:
            self.timing_config['max_green'] = min(300, max_green)
        if yellow is not None:
            self.timing_config['yellow'] = max(3, min(10, yellow))
    
    def _record_timing_data(self, timestamp):
        """Record timing data for analysis"""
        timing_record = {
            'timestamp': timestamp,
            'north_south_state': self.current_state['north_south'],
            'east_west_state': self.current_state['east_west'],
            'north_south_density': self.traffic_flow['north_south']['density'],
            'east_west_density': self.traffic_flow['east_west']['density'],
            'cycle_time': self.current_state['countdown']
        }
        
        # Store in history (keep last 1000 records)
        hour_key = timestamp.strftime('%Y-%m-%d-%H')
        self.timing_history[hour_key].append(timing_record)
        
        # Cleanup old data
        if len(self.timing_history[hour_key]) > 1000:
            self.timing_history[hour_key] = self.timing_history[hour_key][-1000:]
    
    def get_timing_statistics(self, hours=24):
        """Get timing statistics for the last N hours"""
        cutoff_time = datetime.now() - timedelta(hours=hours)
        
        stats = {
            'total_cycles': 0,
            'avg_cycle_time': 0,
            'avg_green_time_ns': 0,
            'avg_green_time_ew': 0,
            'emergency_activations': 0,
            'manual_overrides': 0
        }
        
        all_records = []
        for hour_key, records in self.timing_history.items():
            for record in records:
                if record['timestamp'] >= cutoff_time:
                    all_records.append(record)
        
        if all_records:
            stats['total_cycles'] = len(all_records)
            stats['avg_cycle_time'] = sum(r['cycle_time'] for r in all_records) / len(all_records)
            
            green_times_ns = [r['cycle_time'] for r in all_records if r['north_south_state'] == 'green']
            green_times_ew = [r['cycle_time'] for r in all_records if r['east_west_state'] == 'green']
            
            if green_times_ns:
                stats['avg_green_time_ns'] = sum(green_times_ns) / len(green_times_ns)
            if green_times_ew:
                stats['avg_green_time_ew'] = sum(green_times_ew) / len(green_times_ew)
        
        return stats
    
    def optimize_timing_for_rush_hour(self, is_rush_hour=False):
        """Optimize signal timing for rush hour conditions"""
        if is_rush_hour:
            # Increase minimum green times during rush hour
            self.timing_config['min_green'] = 40
            self.timing_config['max_green'] = 120
        else:
            # Normal timing
            self.timing_config['min_green'] = 30
            self.timing_config['max_green'] = 90
    
    def shutdown(self):
        """Shutdown signal controller"""
        self.running = False
        if self.control_thread.is_alive():
            self.control_thread.join(timeout=5)
