import streamlit as st
import cv2
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
import sqlite3
import threading
import time
from PIL import Image

# Import custom modules
from models.vehicle_detector import VehicleDetector
from models.violation_detector import ViolationDetector
from traffic.signal_controller import SignalController
from traffic.adaptive_timing import AdaptiveTimingAlgorithm
from traffic.emergency_override import EmergencyOverride
from utils.database import DatabaseManager
from utils.image_processor import ImageProcessor
from utils.language_support import LanguageSupport
from config.traffic_rules import TrafficRules
from dashboard.traffic_dashboard import TrafficDashboard
from dashboard.violation_dashboard import ViolationDashboard
from dashboard.analytics_dashboard import AnalyticsDashboard

# Initialize session state
if 'system_initialized' not in st.session_state:
    st.session_state.system_initialized = False
    st.session_state.camera_active = False
    st.session_state.signal_controller = None
    st.session_state.vehicle_detector = None
    st.session_state.violation_detector = None
    st.session_state.db_manager = None
    st.session_state.language = 'english'
    st.session_state.current_weather = 'clear'

def initialize_system():
    """Initialize all system components"""
    try:
        # Initialize database
        st.session_state.db_manager = DatabaseManager()
        
        # Initialize AI models
        st.session_state.vehicle_detector = VehicleDetector()
        st.session_state.violation_detector = ViolationDetector()
        
        # Initialize traffic control systems
        st.session_state.signal_controller = SignalController()
        st.session_state.adaptive_timing = AdaptiveTimingAlgorithm()
        st.session_state.emergency_override = EmergencyOverride()
        
        # Initialize utilities
        st.session_state.image_processor = ImageProcessor()
        st.session_state.language_support = LanguageSupport()
        st.session_state.traffic_rules = TrafficRules()
        
        # Initialize dashboards
        st.session_state.traffic_dashboard = TrafficDashboard()
        st.session_state.violation_dashboard = ViolationDashboard()
        st.session_state.analytics_dashboard = AnalyticsDashboard()
        
        st.session_state.system_initialized = True
        return True
    except Exception as e:
        st.error(f"System initialization failed: {str(e)}")
        return False

def main():
    st.set_page_config(
        page_title="Smart Traffic Management System - India",
        page_icon="🚦",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Language selector in sidebar
    language_options = {
        'english': 'English',
        'hindi': 'हिंदी (Hindi)',
        'tamil': 'தமிழ் (Tamil)',
        'bengali': 'বাংলা (Bengali)',
        'marathi': 'मराठी (Marathi)',
        'gujarati': 'ગુજરાતી (Gujarati)'
    }
    
    with st.sidebar:
        st.title("🚦 Smart Traffic System")
        selected_lang = st.selectbox(
            "Select Language / भाषा चुनें",
            options=list(language_options.keys()),
            format_func=lambda x: language_options[x],
            key="language_selector"
        )
        st.session_state.language = selected_lang
        
        # Weather condition selector
        weather_options = ['clear', 'rain', 'fog', 'dust_storm', 'night']
        st.session_state.current_weather = st.selectbox(
            "Weather Condition",
            weather_options,
            index=0
        )
        
        # System status
        if st.session_state.system_initialized:
            st.success("✅ System Active")
        else:
            st.warning("⚠️ System Initializing...")
    
    # Initialize system if not already done
    if not st.session_state.system_initialized:
        with st.spinner("Initializing Smart Traffic Management System..."):
            if not initialize_system():
                st.error("Failed to initialize system. Please refresh the page.")
                return
    
    # Main navigation
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "🎥 Live Traffic Monitor",
        "📊 Traffic Dashboard", 
        "🚨 Violations",
        "📈 Analytics",
        "⚙️ System Control"
    ])
    
    with tab1:
        show_live_monitor()
    
    with tab2:
        st.session_state.traffic_dashboard.render()
    
    with tab3:
        st.session_state.violation_dashboard.render()
    
    with tab4:
        st.session_state.analytics_dashboard.render()
    
    with tab5:
        show_system_control()

def show_live_monitor():
    """Display live traffic monitoring interface"""
    st.header("🎥 Live Traffic Monitoring")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        # Camera feed section
        camera_placeholder = st.empty()
        
        if st.button("Start Camera Feed"):
            st.session_state.camera_active = True
            st.rerun()
        
        if st.button("Stop Camera Feed"):
            st.session_state.camera_active = False
            st.rerun()
        
        if st.session_state.camera_active:
            # Simulate camera feed with placeholder
            with camera_placeholder.container():
                st.info("📹 Live Camera Feed Active")
                st.write("Processing real-time traffic data...")
                
                # Show sample detection results
                detection_data = {
                    'Vehicle Type': ['Car', 'Motorcycle', 'Bus', 'Auto-rickshaw', 'Truck'],
                    'Count': [15, 8, 2, 5, 3],
                    'Lane': ['Lane 1', 'Lane 2', 'Lane 1', 'Lane 2', 'Lane 1']
                }
                df = pd.DataFrame(detection_data)
                st.dataframe(df, use_container_width=True)
    
    with col2:
        # Traffic signal status
        st.subheader("🚦 Signal Status")
        
        # Current signal state
        signal_state = st.session_state.signal_controller.get_current_state()
        
        if signal_state['north_south'] == 'green':
            st.success("🟢 North-South: GREEN")
        elif signal_state['north_south'] == 'yellow':
            st.warning("🟡 North-South: YELLOW")
        else:
            st.error("🔴 North-South: RED")
        
        if signal_state['east_west'] == 'green':
            st.success("🟢 East-West: GREEN")
        elif signal_state['east_west'] == 'yellow':
            st.warning("🟡 East-West: YELLOW")
        else:
            st.error("🔴 East-West: RED")
        
        # Next signal change countdown
        st.metric("Next Change", f"{signal_state['countdown']}s")
        
        # Emergency override status
        if signal_state['emergency_active']:
            st.error("🚨 Emergency Override Active")
        
        # Traffic density
        st.subheader("📊 Traffic Density")
        density_data = st.session_state.adaptive_timing.get_current_density()
        
        for direction, density in density_data.items():
            if density > 80:
                st.error(f"{direction}: {density}% (Heavy)")
            elif density > 50:
                st.warning(f"{direction}: {density}% (Moderate)")
            else:
                st.success(f"{direction}: {density}% (Light)")

def show_system_control():
    """Display system control interface"""
    st.header("⚙️ System Control Panel")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("🚦 Signal Control")
        
        # Manual signal override
        if st.button("Override to North-South Green"):
            st.session_state.signal_controller.manual_override('north_south', 'green')
            st.success("Signal overridden to North-South Green")
        
        if st.button("Override to East-West Green"):
            st.session_state.signal_controller.manual_override('east_west', 'green')
            st.success("Signal overridden to East-West Green")
        
        if st.button("Resume Automatic Control"):
            st.session_state.signal_controller.resume_automatic()
            st.success("Resumed automatic signal control")
        
        # Emergency button
        st.markdown("---")
        if st.button("🚨 EMERGENCY OVERRIDE", type="primary"):
            st.session_state.emergency_override.activate()
            st.error("Emergency override activated! All signals set to RED")
    
    with col2:
        st.subheader("📋 System Settings")
        
        # Detection sensitivity
        detection_sensitivity = st.slider(
            "Vehicle Detection Sensitivity",
            min_value=0.1,
            max_value=1.0,
            value=0.7,
            step=0.1
        )
        
        # Violation detection settings
        helmet_detection = st.checkbox("Helmet Detection", value=True)
        speed_monitoring = st.checkbox("Speed Monitoring", value=True)
        red_light_detection = st.checkbox("Red Light Violation Detection", value=True)
        
        # Timing parameters
        st.subheader("⏱️ Signal Timing")
        min_green_time = st.number_input("Minimum Green Time (seconds)", value=30, min_value=10, max_value=120)
        max_green_time = st.number_input("Maximum Green Time (seconds)", value=90, min_value=30, max_value=300)
        yellow_time = st.number_input("Yellow Time (seconds)", value=5, min_value=3, max_value=10)
        
        if st.button("Apply Settings"):
            # Update system settings
            st.session_state.vehicle_detector.set_sensitivity(detection_sensitivity)
            st.session_state.violation_detector.configure(
                helmet_detection=helmet_detection,
                speed_monitoring=speed_monitoring,
                red_light_detection=red_light_detection
            )
            st.session_state.signal_controller.update_timing(
                min_green=min_green_time,
                max_green=max_green_time,
                yellow=yellow_time
            )
            st.success("Settings applied successfully!")

if __name__ == "__main__":
    main()
