from datetime import datetime, time
from typing import Dict, List, Any

class TrafficRules:
    """
    Indian traffic rules and penalty system configuration
    Based on Motor Vehicle Act 2019 and state-specific regulations
    """
    
    def __init__(self):
        # Speed limits (km/h) for different road types and vehicle categories
        self.speed_limits = {
            'city_roads': {
                'car': 50,
                'motorcycle': 40,
                'auto_rickshaw': 40,
                'bus': 40,
                'truck': 40,
                'bicycle': 25
            },
            'highways': {
                'car': 100,
                'motorcycle': 80,
                'auto_rickshaw': 60,
                'bus': 90,
                'truck': 80,
                'bicycle': 40
            },
            'residential_areas': {
                'car': 30,
                'motorcycle': 25,
                'auto_rickshaw': 25,
                'bus': 25,
                'truck': 25,
                'bicycle': 20
            },
            'school_zones': {
                'car': 25,
                'motorcycle': 20,
                'auto_rickshaw': 20,
                'bus': 20,
                'truck': 20,
                'bicycle': 15
            }
        }
        
        # Fine amounts as per Motor Vehicle Act 2019 (in INR)
        self.fines = {
            'red_light_running': {
                'first_offense': 1000,
                'repeat_offense': 2000,
                'penalty_points': 4
            },
            'no_helmet': {
                'first_offense': 1000,
                'repeat_offense': 2000,
                'penalty_points': 2
            },
            'no_seatbelt': {
                'first_offense': 1000,
                'repeat_offense': 2000,
                'penalty_points': 2
            },
            'speed_violation': {
                'light_vehicle': {
                    'up_to_20_kmh_excess': 1000,
                    'above_20_kmh_excess': 2000
                },
                'medium_vehicle': {
                    'up_to_20_kmh_excess': 2000,
                    'above_20_kmh_excess': 4000
                },
                'penalty_points': 4
            },
            'wrong_lane': {
                'first_offense': 500,
                'repeat_offense': 1000,
                'penalty_points': 2
            },
            'phone_usage': {
                'first_offense': 5000,
                'repeat_offense': 10000,
                'penalty_points': 5
            },
            'triple_riding': {
                'first_offense': 2000,
                'repeat_offense': 4000,
                'penalty_points': 3
            },
            'no_registration': {
                'first_offense': 5000,
                'repeat_offense': 10000,
                'penalty_points': 6
            },
            'drunk_driving': {
                'first_offense': 10000,
                'repeat_offense': 15000,
                'penalty_points': 10,
                'license_suspension_days': 180
            },
            'rash_driving': {
                'first_offense': 5000,
                'repeat_offense': 10000,
                'penalty_points': 8,
                'license_suspension_days': 30
            }
        }
        
        # Penalty points system
        self.penalty_points_threshold = 12  # License suspension threshold
        self.points_validity_months = 24
        
        # Traffic signal timing rules
        self.signal_rules = {
            'minimum_green_time': 30,  # seconds
            'maximum_green_time': 120,  # seconds
            'yellow_time': 5,  # seconds
            'all_red_clearance': 2,  # seconds
            'pedestrian_crossing_time': 15,  # seconds
            'emergency_override_duration': 60  # seconds
        }
        
        # Lane discipline rules
        self.lane_rules = {
            'right_turn_from_leftmost': False,  # Not allowed
            'left_turn_from_rightmost': False,  # Not allowed
            'overtaking_from_left': False,  # Not allowed
            'mandatory_lanes': {
                'trucks': 'left',  # Trucks should use left lanes
                'buses': 'left',   # Buses should use left lanes
                'motorcycles': 'any'  # Motorcycles can use any lane
            }
        }
        
        # Vehicle-specific rules
        self.vehicle_rules = {
            'motorcycle': {
                'max_passengers': 2,  # Including driver
                'helmet_mandatory': True,
                'side_stand_while_riding': False,
                'modified_silencer': False
            },
            'auto_rickshaw': {
                'max_passengers': 3,  # Plus driver
                'commercial_permit_required': True,
                'fare_meter_mandatory': True,
                'route_permit_areas': ['city_center', 'commercial_areas']
            },
            'car': {
                'seatbelt_mandatory': True,
                'child_restraint_under_14': True,
                'tinted_glass_limits': 70,  # VLT percentage
                'max_occupancy_multiplier': 1.5  # 150% of seating capacity
            },
            'bus': {
                'commercial_permit_required': True,
                'conductor_required_above_passengers': 20,
                'emergency_exits_mandatory': True,
                'max_standing_passengers_ratio': 1.5
            },
            'truck': {
                'commercial_permit_required': True,
                'overloading_fine_multiplier': 2.0,
                'restricted_hours': {
                    'city_center': {'start': time(7, 0), 'end': time(23, 0)},
                    'residential': {'start': time(6, 0), 'end': time(22, 0)}
                }
            }
        }
        
        # Emergency vehicle priorities
        self.emergency_priorities = {
            'ambulance': {
                'priority_level': 1,
                'signal_preemption': True,
                'clearance_time_seconds': 60,
                'fine_exemptions': ['speed_violation', 'red_light_running']
            },
            'fire_truck': {
                'priority_level': 1,
                'signal_preemption': True,
                'clearance_time_seconds': 90,
                'fine_exemptions': ['speed_violation', 'red_light_running', 'wrong_lane']
            },
            'police': {
                'priority_level': 2,
                'signal_preemption': True,
                'clearance_time_seconds': 45,
                'fine_exemptions': ['speed_violation', 'red_light_running']
            },
            'vip_convoy': {
                'priority_level': 3,
                'signal_preemption': True,
                'clearance_time_seconds': 120,
                'advance_clearance_minutes': 5
            }
        }
        
        # State-specific variations
        self.state_variations = {
            'maharashtra': {
                'additional_fines': {
                    'no_helmet': 200,  # Additional state fine
                    'triple_riding': 500
                },
                'special_rules': {
                    'pune_odd_even': False,
                    'mumbai_taxi_permits': True
                }
            },
            'delhi': {
                'additional_fines': {
                    'pollution_under_control': 10000
                },
                'special_rules': {
                    'odd_even_scheme': True,
                    'low_emission_zone': True
                }
            },
            'karnataka': {
                'additional_fines': {
                    'modified_vehicles': 5000
                },
                'special_rules': {
                    'bangalore_restricted_timings': True
                }
            }
        }
        
        # Time-based restrictions
        self.time_restrictions = {
            'peak_hours': {
                'morning': {'start': time(8, 0), 'end': time(11, 0)},
                'evening': {'start': time(17, 0), 'end': time(21, 0)}
            },
            'restricted_vehicles': {
                'trucks': {
                    'city_center': {'start': time(6, 0), 'end': time(23, 0)},
                    'highways': None  # No restrictions
                },
                'auto_rickshaw': {
                    'airport_routes': {'start': time(22, 0), 'end': time(6, 0)}
                }
            },
            'school_hours': {
                'enhanced_fines': True,
                'speed_limit_reduction': 10,  # km/h reduction
                'start': time(7, 30),
                'end': time(9, 30)
            }
        }
        
        # Weather-based adjustments
        self.weather_adjustments = {
            'monsoon': {
                'speed_limit_reduction': 20,  # km/h
                'increased_following_distance': True,
                'headlight_mandatory': True,
                'additional_signal_time': 10  # seconds
            },
            'fog': {
                'speed_limit_reduction': 30,  # km/h
                'headlight_mandatory': True,
                'hazard_lights_recommended': True,
                'additional_signal_time': 15  # seconds
            },
            'dust_storm': {
                'speed_limit_reduction': 25,  # km/h
                'visibility_restrictions': True,
                'additional_signal_time': 10  # seconds
            }
        }
        
        # Pollution control rules
        self.pollution_rules = {
            'puc_certificate_validity_months': 6,
            'emission_standards': {
                'bs6_mandatory_from': datetime(2020, 4, 1),
                'old_vehicle_restrictions': {
                    'petrol_years': 15,
                    'diesel_years': 10
                }
            },
            'low_emission_zones': {
                'entry_fee': 500,  # Daily
                'exempt_vehicles': ['electric', 'cng', 'bs6']
            }
        }
    
    def get_fine_amount(self, violation_type: str, vehicle_type: str = None, is_repeat_offense: bool = False) -> int:
        """Get fine amount for a specific violation"""
        if violation_type not in self.fines:
            return 0
        
        violation_rules = self.fines[violation_type]
        
        if violation_type == 'speed_violation' and vehicle_type:
            # Speed violation fines depend on vehicle type
            if vehicle_type in ['car', 'motorcycle', 'auto_rickshaw']:
                vehicle_category = 'light_vehicle'
            else:
                vehicle_category = 'medium_vehicle'
            
            # For now, return base fine (would need speed excess data for accurate calculation)
            return violation_rules[vehicle_category]['up_to_20_kmh_excess']
        
        # Standard violations
        if is_repeat_offense and 'repeat_offense' in violation_rules:
            return violation_rules['repeat_offense']
        else:
            return violation_rules.get('first_offense', violation_rules.get('amount', 0))
    
    def get_penalty_points(self, violation_type: str) -> int:
        """Get penalty points for a violation"""
        if violation_type in self.fines:
            return self.fines[violation_type].get('penalty_points', 0)
        return 0
    
    def get_speed_limit(self, vehicle_type: str, road_type: str = 'city_roads') -> int:
        """Get speed limit for vehicle type and road type"""
        if road_type in self.speed_limits and vehicle_type in self.speed_limits[road_type]:
            return self.speed_limits[road_type][vehicle_type]
        return self.speed_limits['city_roads'].get(vehicle_type, 50)  # Default
    
    def is_violation(self, violation_type: str, **kwargs) -> bool:
        """Check if an action constitutes a violation"""
        if violation_type == 'speed_violation':
            speed = kwargs.get('speed', 0)
            vehicle_type = kwargs.get('vehicle_type', 'car')
            road_type = kwargs.get('road_type', 'city_roads')
            speed_limit = self.get_speed_limit(vehicle_type, road_type)
            return speed > speed_limit
        
        elif violation_type == 'triple_riding':
            passenger_count = kwargs.get('passenger_count', 1)
            vehicle_type = kwargs.get('vehicle_type', 'motorcycle')
            if vehicle_type == 'motorcycle':
                max_passengers = self.vehicle_rules['motorcycle']['max_passengers']
                return passenger_count > max_passengers
        
        elif violation_type == 'no_helmet':
            vehicle_type = kwargs.get('vehicle_type', 'motorcycle')
            helmet_detected = kwargs.get('helmet_detected', True)
            if vehicle_type == 'motorcycle':
                return not helmet_detected and self.vehicle_rules['motorcycle']['helmet_mandatory']
        
        elif violation_type == 'no_seatbelt':
            vehicle_type = kwargs.get('vehicle_type', 'car')
            seatbelt_detected = kwargs.get('seatbelt_detected', True)
            if vehicle_type == 'car':
                return not seatbelt_detected and self.vehicle_rules['car']['seatbelt_mandatory']
        
        return False
    
    def get_emergency_override_duration(self, emergency_type: str) -> int:
        """Get override duration for emergency vehicle type"""
        if emergency_type in self.emergency_priorities:
            return self.emergency_priorities[emergency_type]['clearance_time_seconds']
        return self.signal_rules['emergency_override_duration']
    
    def is_fine_exempt(self, violation_type: str, vehicle_type: str, emergency_type: str = None) -> bool:
        """Check if a vehicle is exempt from fines"""
        if emergency_type and emergency_type in self.emergency_priorities:
            exemptions = self.emergency_priorities[emergency_type].get('fine_exemptions', [])
            return violation_type in exemptions
        return False
    
    def get_weather_adjusted_speed_limit(self, vehicle_type: str, road_type: str, weather_condition: str) -> int:
        """Get weather-adjusted speed limit"""
        base_limit = self.get_speed_limit(vehicle_type, road_type)
        
        if weather_condition in self.weather_adjustments:
            reduction = self.weather_adjustments[weather_condition].get('speed_limit_reduction', 0)
            return max(20, base_limit - reduction)  # Minimum 20 km/h
        
        return base_limit
    
    def get_signal_timing_rules(self, time_of_day: time = None, weather_condition: str = 'clear') -> Dict[str, int]:
        """Get signal timing rules with adjustments"""
        base_rules = self.signal_rules.copy()
        
        # Weather adjustments
        if weather_condition in self.weather_adjustments:
            additional_time = self.weather_adjustments[weather_condition].get('additional_signal_time', 0)
            base_rules['minimum_green_time'] += additional_time
            base_rules['yellow_time'] += min(2, additional_time // 2)
        
        # Time-based adjustments (peak hours)
        if time_of_day:
            peak_morning = self.time_restrictions['peak_hours']['morning']
            peak_evening = self.time_restrictions['peak_hours']['evening']
            
            if (peak_morning['start'] <= time_of_day <= peak_morning['end'] or
                peak_evening['start'] <= time_of_day <= peak_evening['end']):
                # Increase timing during peak hours
                base_rules['minimum_green_time'] += 15
                base_rules['maximum_green_time'] += 30
        
        return base_rules
    
    def validate_vehicle_compliance(self, vehicle_type: str, **attributes) -> List[str]:
        """Validate vehicle compliance and return list of violations"""
        violations = []
        
        if vehicle_type not in self.vehicle_rules:
            return violations
        
        rules = self.vehicle_rules[vehicle_type]
        
        # Check specific vehicle rules
        if vehicle_type == 'motorcycle':
            if attributes.get('passenger_count', 1) > rules['max_passengers']:
                violations.append('triple_riding')
            
            if not attributes.get('helmet_detected', True) and rules['helmet_mandatory']:
                violations.append('no_helmet')
        
        elif vehicle_type == 'car':
            if not attributes.get('seatbelt_detected', True) and rules['seatbelt_mandatory']:
                violations.append('no_seatbelt')
            
            occupancy = attributes.get('occupancy', 1)
            seating_capacity = attributes.get('seating_capacity', 5)
            if occupancy > seating_capacity * rules['max_occupancy_multiplier']:
                violations.append('overloading')
        
        return violations
    
    def get_time_based_restrictions(self, vehicle_type: str, area_type: str, current_time: time) -> Dict[str, Any]:
        """Get time-based restrictions for vehicle type and area"""
        restrictions = {
            'is_restricted': False,
            'restriction_type': None,
            'alternative_routes': [],
            'fine_multiplier': 1.0
        }
        
        if vehicle_type in self.time_restrictions['restricted_vehicles']:
            vehicle_restrictions = self.time_restrictions['restricted_vehicles'][vehicle_type]
            
            if area_type in vehicle_restrictions and vehicle_restrictions[area_type]:
                restriction_period = vehicle_restrictions[area_type]
                
                if restriction_period['start'] <= current_time <= restriction_period['end']:
                    restrictions['is_restricted'] = True
                    restrictions['restriction_type'] = f"{area_type}_time_restriction"
        
        # School hours restrictions
        school_hours = self.time_restrictions['school_hours']
        if (school_hours['start'] <= current_time <= school_hours['end'] and
            school_hours['enhanced_fines']):
            restrictions['fine_multiplier'] = 2.0
        
        return restrictions
    
    def get_state_specific_rules(self, state_code: str) -> Dict[str, Any]:
        """Get state-specific traffic rules and fines"""
        return self.state_variations.get(state_code.lower(), {})
    
    def calculate_total_fine(self, violations: List[Dict[str, Any]], state_code: str = None) -> Dict[str, Any]:
        """Calculate total fine amount for multiple violations"""
        total_fine = 0
        total_points = 0
        fine_breakdown = {}
        
        state_rules = self.get_state_specific_rules(state_code) if state_code else {}
        
        for violation in violations:
            violation_type = violation['type']
            vehicle_type = violation.get('vehicle_type', 'car')
            is_repeat = violation.get('is_repeat_offense', False)
            
            # Base fine
            base_fine = self.get_fine_amount(violation_type, vehicle_type, is_repeat)
            
            # State-specific additional fines
            state_additional = 0
            if state_code and 'additional_fines' in state_rules:
                state_additional = state_rules['additional_fines'].get(violation_type, 0)
            
            # Time-based fine multiplier
            fine_multiplier = violation.get('fine_multiplier', 1.0)
            
            violation_fine = int((base_fine + state_additional) * fine_multiplier)
            total_fine += violation_fine
            total_points += self.get_penalty_points(violation_type)
            
            fine_breakdown[violation_type] = {
                'base_fine': base_fine,
                'state_additional': state_additional,
                'multiplier': fine_multiplier,
                'total': violation_fine,
                'points': self.get_penalty_points(violation_type)
            }
        
        return {
            'total_fine_amount': total_fine,
            'total_penalty_points': total_points,
            'license_suspension_risk': total_points >= self.penalty_points_threshold,
            'breakdown': fine_breakdown
        }
    
    def get_rules_summary(self) -> Dict[str, Any]:
        """Get summary of all traffic rules"""
        return {
            'total_violation_types': len(self.fines),
            'max_penalty_points': max([rule.get('penalty_points', 0) for rule in self.fines.values()]),
            'penalty_points_threshold': self.penalty_points_threshold,
            'supported_vehicle_types': list(self.vehicle_rules.keys()),
            'emergency_vehicle_types': list(self.emergency_priorities.keys()),
            'weather_conditions_supported': list(self.weather_adjustments.keys()),
            'road_types_supported': list(self.speed_limits.keys()),
            'states_with_variations': list(self.state_variations.keys())
        }
