import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime, timedelta
import numpy as np

class TrafficDashboard:
    """
    Real-time traffic monitoring dashboard
    Shows traffic flow, signal status, and vehicle detection data
    """
    
    def __init__(self):
        self.chart_colors = {
            'car': '#3498db',
            'motorcycle': '#e74c3c',
            'auto_rickshaw': '#f39c12',
            'bus': '#9b59b6',
            'truck': '#2ecc71',
            'bicycle': '#95a5a6'
        }
        
        self.density_colors = {
            'light': '#2ecc71',
            'moderate': '#f39c12',
            'heavy': '#e74c3c'
        }
    
    def render(self):
        """Render the main traffic dashboard"""
        st.header("📊 Traffic Dashboard")
        
        # Get current language
        lang_support = st.session_state.get('language_support')
        current_lang = st.session_state.get('language', 'english')
        
        # Real-time metrics row
        self._render_real_time_metrics()
        
        # Main dashboard sections
        tab1, tab2, tab3, tab4 = st.tabs([
            "🚦 Signal Status",
            "🚗 Vehicle Flow",
            "📈 Traffic Trends",
            "🌍 Junction Overview"
        ])
        
        with tab1:
            self._render_signal_status()
        
        with tab2:
            self._render_vehicle_flow()
        
        with tab3:
            self._render_traffic_trends()
        
        with tab4:
            self._render_junction_overview()
    
    def _render_real_time_metrics(self):
        """Render real-time metrics cards"""
        # Get current data from session state
        vehicle_detector = st.session_state.get('vehicle_detector')
        signal_controller = st.session_state.get('signal_controller')
        adaptive_timing = st.session_state.get('adaptive_timing')
        
        if not all([vehicle_detector, signal_controller, adaptive_timing]):
            st.warning("⚠️ System components not fully initialized")
            return
        
        # Get real-time data
        vehicle_counts = vehicle_detector.get_vehicle_counts()
        signal_state = signal_controller.get_current_state()
        density_data = adaptive_timing.get_current_density()
        
        # Create metrics columns
        col1, col2, col3, col4, col5 = st.columns(5)
        
        with col1:
            total_vehicles = sum(vehicle_counts.values())
            st.metric(
                label="🚗 Total Vehicles",
                value=total_vehicles,
                delta=f"+{np.random.randint(0, 5)}" if total_vehicles > 0 else None
            )
        
        with col2:
            avg_density = np.mean(list(density_data.values()))
            density_color = "normal"
            if avg_density > 80:
                density_color = "inverse"
            elif avg_density > 60:
                density_color = "off"
            
            st.metric(
                label="📊 Traffic Density",
                value=f"{avg_density:.1f}%",
                delta=f"{np.random.uniform(-2, 2):.1f}%" if avg_density > 0 else None
            )
        
        with col3:
            # Current signal phase
            if signal_state['north_south'] == 'green':
                signal_phase = "NS Green"
                signal_emoji = "🟢"
            elif signal_state['east_west'] == 'green':
                signal_phase = "EW Green"
                signal_emoji = "🟢"
            else:
                signal_phase = "All Red"
                signal_emoji = "🔴"
            
            st.metric(
                label="🚦 Current Phase",
                value=f"{signal_emoji} {signal_phase}",
                delta=f"{signal_state['countdown']}s remaining"
            )
        
        with col4:
            # Emergency status
            emergency_status = "Normal"
            emergency_delta = None
            
            if signal_state.get('emergency_active', False):
                emergency_status = "Emergency Active"
                emergency_delta = "⚠️ Override"
            
            st.metric(
                label="🚨 Emergency Status",
                value=emergency_status,
                delta=emergency_delta
            )
        
        with col5:
            # System efficiency (simulated)
            efficiency = np.random.uniform(75, 95)
            efficiency_delta = f"{np.random.uniform(-2, 2):.1f}%"
            
            st.metric(
                label="⚡ System Efficiency",
                value=f"{efficiency:.1f}%",
                delta=efficiency_delta
            )
    
    def _render_signal_status(self):
        """Render signal status section"""
        st.subheader("🚦 Traffic Signal Status")
        
        signal_controller = st.session_state.get('signal_controller')
        if not signal_controller:
            st.error("Signal controller not available")
            return
        
        # Get signal data
        signal_state = signal_controller.get_current_state()
        traffic_flow = signal_controller.get_traffic_flow_data()
        
        # Signal visualization
        col1, col2 = st.columns([2, 1])
        
        with col1:
            # Create signal diagram
            fig = self._create_signal_diagram(signal_state)
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Signal timing information
            st.markdown("### ⏰ Timing Information")
            
            st.info(f"**Current Countdown:** {signal_state['countdown']} seconds")
            
            if signal_state.get('emergency_active', False):
                st.error("🚨 **Emergency Override Active**")
            elif signal_state.get('manual_override', False):
                st.warning("🔧 **Manual Override Active**")
            else:
                st.success("🔄 **Automatic Mode**")
            
            # Next phase prediction
            if signal_state['north_south'] == 'green':
                next_phase = "East-West Green"
            elif signal_state['east_west'] == 'green':
                next_phase = "North-South Green"
            else:
                next_phase = "Phase Transition"
            
            st.info(f"**Next Phase:** {next_phase}")
        
        # Traffic flow by direction
        st.markdown("### 📊 Traffic Flow by Direction")
        
        flow_cols = st.columns(4)
        directions = ['north_south', 'east_west']
        
        for i, direction in enumerate(['North', 'South', 'East', 'West']):
            with flow_cols[i]:
                # Get flow data for direction
                flow_key = 'north_south' if direction.lower() in ['north', 'south'] else 'east_west'
                flow_data = traffic_flow.get(flow_key, {})
                
                density = flow_data.get('density', 0)
                queue_length = flow_data.get('queue_length', 0)
                
                # Determine status color
                if density > 70:
                    status = "🔴 Heavy"
                elif density > 40:
                    status = "🟡 Moderate"
                else:
                    status = "🟢 Light"
                
                st.metric(
                    label=f"{direction} Direction",
                    value=status,
                    delta=f"Queue: {queue_length}"
                )
    
    def _create_signal_diagram(self, signal_state):
        """Create interactive signal diagram"""
        fig = go.Figure()
        
        # Draw intersection
        # Horizontal road
        fig.add_shape(
            type="rect",
            x0=-2, y0=-0.5, x1=2, y1=0.5,
            fillcolor="gray", line=dict(color="black")
        )
        
        # Vertical road
        fig.add_shape(
            type="rect",
            x0=-0.5, y0=-2, x1=0.5, y1=2,
            fillcolor="gray", line=dict(color="black")
        )
        
        # Signal lights
        signal_size = 0.3
        
        # North signal
        ns_color = self._get_signal_color(signal_state['north_south'])
        fig.add_shape(
            type="circle",
            x0=-signal_size, y0=1.2, x1=signal_size, y1=1.8,
            fillcolor=ns_color, line=dict(color="black")
        )
        
        # South signal
        fig.add_shape(
            type="circle",
            x0=-signal_size, y0=-1.8, x1=signal_size, y1=-1.2,
            fillcolor=ns_color, line=dict(color="black")
        )
        
        # East signal
        ew_color = self._get_signal_color(signal_state['east_west'])
        fig.add_shape(
            type="circle",
            x0=1.2, y0=-signal_size, x1=1.8, y1=signal_size,
            fillcolor=ew_color, line=dict(color="black")
        )
        
        # West signal
        fig.add_shape(
            type="circle",
            x0=-1.8, y0=-signal_size, x1=-1.2, y1=signal_size,
            fillcolor=ew_color, line=dict(color="black")
        )
        
        # Add countdown text
        fig.add_annotation(
            x=0, y=0,
            text=f"{signal_state['countdown']}s",
            showarrow=False,
            font=dict(size=20, color="white"),
            bgcolor="black",
            bordercolor="white",
            borderwidth=2
        )
        
        # Direction labels
        fig.add_annotation(x=0, y=2.2, text="NORTH", showarrow=False)
        fig.add_annotation(x=0, y=-2.2, text="SOUTH", showarrow=False)
        fig.add_annotation(x=2.2, y=0, text="EAST", showarrow=False)
        fig.add_annotation(x=-2.2, y=0, text="WEST", showarrow=False)
        
        fig.update_layout(
            title="Traffic Signal Status",
            xaxis=dict(range=[-3, 3], showticklabels=False, showgrid=False),
            yaxis=dict(range=[-3, 3], showticklabels=False, showgrid=False),
            showlegend=False,
            height=400,
            plot_bgcolor='lightblue'
        )
        
        return fig
    
    def _get_signal_color(self, state):
        """Get color for signal state"""
        color_map = {
            'green': '#2ecc71',
            'yellow': '#f39c12',
            'red': '#e74c3c'
        }
        return color_map.get(state, '#95a5a6')
    
    def _render_vehicle_flow(self):
        """Render vehicle flow analysis"""
        st.subheader("🚗 Vehicle Flow Analysis")
        
        vehicle_detector = st.session_state.get('vehicle_detector')
        db_manager = st.session_state.get('db_manager')
        
        if not all([vehicle_detector, db_manager]):
            st.error("Required components not available")
            return
        
        # Time range selector
        time_range = st.selectbox(
            "Select Time Range",
            ["Last Hour", "Last 4 Hours", "Last 24 Hours"],
            index=1
        )
        
        hours_map = {"Last Hour": 1, "Last 4 Hours": 4, "Last 24 Hours": 24}
        hours = hours_map[time_range]
        
        # Get vehicle count data
        vehicle_counts_df = db_manager.get_vehicle_counts_by_hour(hours)
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Vehicle type distribution
            if not vehicle_counts_df.empty:
                # Aggregate by vehicle type
                type_totals = vehicle_counts_df.groupby('vehicle_type')['count'].sum().reset_index()
                
                fig_pie = px.pie(
                    type_totals,
                    values='count',
                    names='vehicle_type',
                    title="Vehicle Type Distribution",
                    color_discrete_map=self.chart_colors
                )
                
                st.plotly_chart(fig_pie, use_container_width=True)
            else:
                st.info("No vehicle data available for the selected time range")
        
        with col2:
            # Current vehicle counts (live data)
            current_counts = vehicle_detector.get_vehicle_counts()
            
            if current_counts:
                # Create bar chart for current counts
                current_df = pd.DataFrame([
                    {'vehicle_type': k, 'count': v} 
                    for k, v in current_counts.items()
                ])
                
                fig_bar = px.bar(
                    current_df,
                    x='vehicle_type',
                    y='count',
                    title="Current Vehicle Counts",
                    color='vehicle_type',
                    color_discrete_map=self.chart_colors
                )
                
                fig_bar.update_layout(showlegend=False)
                st.plotly_chart(fig_bar, use_container_width=True)
            else:
                st.info("No live vehicle data available")
        
        # Hourly traffic flow
        if not vehicle_counts_df.empty:
            st.markdown("### 📈 Hourly Traffic Flow")
            
            # Aggregate by hour
            hourly_totals = vehicle_counts_df.groupby('hour')['count'].sum().reset_index()
            hourly_totals['hour'] = pd.to_datetime(hourly_totals['hour'])
            
            fig_line = px.line(
                hourly_totals,
                x='hour',
                y='count',
                title=f"Total Vehicle Count - {time_range}",
                markers=True
            )
            
            fig_line.update_layout(
                xaxis_title="Time",
                yaxis_title="Vehicle Count"
            )
            
            st.plotly_chart(fig_line, use_container_width=True)
            
            # Vehicle type trends
            if len(vehicle_counts_df['vehicle_type'].unique()) > 1:
                fig_trends = px.line(
                    vehicle_counts_df,
                    x='hour',
                    y='count',
                    color='vehicle_type',
                    title="Vehicle Type Trends",
                    color_discrete_map=self.chart_colors
                )
                
                st.plotly_chart(fig_trends, use_container_width=True)
    
    def _render_traffic_trends(self):
        """Render traffic trends and analytics"""
        st.subheader("📈 Traffic Trends & Analytics")
        
        db_manager = st.session_state.get('db_manager')
        adaptive_timing = st.session_state.get('adaptive_timing')
        
        if not all([db_manager, adaptive_timing]):
            st.error("Required components not available")
            return
        
        # Get traffic flow trends
        flow_df = db_manager.get_traffic_flow_trends(hours=24)
        
        if not flow_df.empty:
            col1, col2 = st.columns(2)
            
            with col1:
                # Traffic density trends
                fig_density = px.line(
                    flow_df,
                    x='time_bucket',
                    y='avg_density',
                    color='direction',
                    title="Traffic Density Trends (24 Hours)",
                    labels={'avg_density': 'Average Density (%)', 'time_bucket': 'Time'}
                )
                
                fig_density.update_layout(
                    yaxis=dict(range=[0, 100])
                )
                
                st.plotly_chart(fig_density, use_container_width=True)
            
            with col2:
                # Queue length trends
                fig_queue = px.line(
                    flow_df,
                    x='time_bucket',
                    y='avg_queue_length',
                    color='direction',
                    title="Queue Length Trends (24 Hours)",
                    labels={'avg_queue_length': 'Average Queue Length', 'time_bucket': 'Time'}
                )
                
                st.plotly_chart(fig_queue, use_container_width=True)
            
            # Peak hours analysis
            st.markdown("### 🕐 Peak Hours Analysis")
            
            peak_analysis = db_manager.get_peak_hours_analysis(days=7)
            
            if not peak_analysis.empty:
                # Create heatmap for peak hours
                peak_analysis['hour'] = peak_analysis['hour'].astype(int)
                
                fig_heatmap = px.bar(
                    peak_analysis.head(12),  # Top 12 hours
                    x='hour',
                    y='avg_density',
                    title="Average Traffic Density by Hour (Last 7 Days)",
                    labels={'avg_density': 'Average Density (%)', 'hour': 'Hour of Day'},
                    color='avg_density',
                    color_continuous_scale='RdYlGn_r'
                )
                
                st.plotly_chart(fig_heatmap, use_container_width=True)
                
                # Peak hours summary
                top_3_hours = peak_analysis.head(3)
                
                peak_cols = st.columns(3)
                for i, (_, row) in enumerate(top_3_hours.iterrows()):
                    with peak_cols[i]:
                        hour = int(row['hour'])
                        density = row['avg_density']
                        
                        # Format hour
                        hour_str = f"{hour:02d}:00"
                        
                        st.metric(
                            label=f"Peak Hour #{i+1}",
                            value=hour_str,
                            delta=f"{density:.1f}% density"
                        )
        
        else:
            st.info("No traffic flow data available for trend analysis")
        
        # Performance metrics
        st.markdown("### ⚡ System Performance")
        
        performance_metrics = adaptive_timing.get_performance_metrics()
        
        if performance_metrics:
            perf_cols = st.columns(3)
            
            with perf_cols[0]:
                st.metric(
                    label="Average Wait Time",
                    value=f"{performance_metrics.get('average_wait_time', 0):.1f}s"
                )
            
            with perf_cols[1]:
                st.metric(
                    label="Average Throughput",
                    value=f"{performance_metrics.get('average_throughput', 0):.1f}"
                )
            
            with perf_cols[2]:
                st.metric(
                    label="System Efficiency",
                    value=f"{performance_metrics.get('average_efficiency', 0):.1f}%"
                )
        else:
            st.info("Performance metrics will be available after system operation")
    
    def _render_junction_overview(self):
        """Render junction overview with map and statistics"""
        st.subheader("🌍 Junction Overview")
        
        # Simulated junction data (in a real implementation, this would come from actual data)
        junction_data = {
            'junction_id': 'TJ001',
            'location': 'MG Road & Brigade Road Intersection',
            'coordinates': {'lat': 12.9716, 'lon': 77.5946},  # Bangalore coordinates
            'camera_count': 4,
            'last_maintenance': '2024-09-15',
            'uptime': 99.2
        }
        
        col1, col2 = st.columns([1, 1])
        
        with col1:
            st.markdown("### 📍 Junction Information")
            
            st.info(f"""
            **Junction ID:** {junction_data['junction_id']}
            
            **Location:** {junction_data['location']}
            
            **Cameras:** {junction_data['camera_count']} active
            
            **Last Maintenance:** {junction_data['last_maintenance']}
            
            **System Uptime:** {junction_data['uptime']}%
            """)
            
            # Status indicators
            st.markdown("### 🔧 System Status")
            
            status_data = [
                {"component": "Traffic Signals", "status": "✅ Operational"},
                {"component": "Vehicle Detection", "status": "✅ Operational"},
                {"component": "Violation Detection", "status": "✅ Operational"},
                {"component": "Emergency Override", "status": "✅ Operational"},
                {"component": "Database", "status": "✅ Operational"},
                {"component": "Network Connection", "status": "✅ Operational"}
            ]
            
            for item in status_data:
                st.write(f"**{item['component']}:** {item['status']}")
        
        with col2:
            st.markdown("### 📊 Today's Summary")
            
            # Get database manager for statistics
            db_manager = st.session_state.get('db_manager')
            
            if db_manager:
                # Get today's statistics
                today_violations = db_manager.get_violations_summary(hours=24)
                today_vehicles = db_manager.get_vehicle_counts_by_hour(hours=24)
                
                summary_stats = {
                    "Total Vehicles Detected": len(today_vehicles) if not today_vehicles.empty else 0,
                    "Total Violations": len(today_violations) if not today_violations.empty else 0,
                    "Emergency Overrides": np.random.randint(0, 5),  # Simulated
                    "System Efficiency": f"{np.random.uniform(88, 96):.1f}%"
                }
                
                for stat_name, stat_value in summary_stats.items():
                    st.metric(label=stat_name, value=stat_value)
            
            # Weather impact
            st.markdown("### 🌤️ Current Conditions")
            
            current_weather = st.session_state.get('current_weather', 'clear')
            weather_impact = {
                'clear': {'impact': 'Minimal', 'color': 'green'},
                'rain': {'impact': 'Moderate', 'color': 'orange'},
                'fog': {'impact': 'High', 'color': 'red'},
                'dust_storm': {'impact': 'High', 'color': 'red'},
                'night': {'impact': 'Low', 'color': 'blue'}
            }
            
            impact_info = weather_impact.get(current_weather, weather_impact['clear'])
            
            if impact_info['color'] == 'green':
                st.success(f"Weather Impact: {impact_info['impact']}")
            elif impact_info['color'] == 'orange':
                st.warning(f"Weather Impact: {impact_info['impact']}")
            elif impact_info['color'] == 'red':
                st.error(f"Weather Impact: {impact_info['impact']}")
            else:
                st.info(f"Weather Impact: {impact_info['impact']}")
        
        # Recent activity log
        st.markdown("### 📝 Recent Activity Log")
        
        # Simulate recent activities
        recent_activities = [
            {"time": "14:32", "activity": "Emergency vehicle detected - Ambulance", "status": "✅"},
            {"time": "14:30", "activity": "Signal timing optimized for peak traffic", "status": "🔄"},
            {"time": "14:28", "activity": "Red light violation detected - Car", "status": "🚨"},
            {"time": "14:25", "activity": "Traffic density: Heavy on North-South", "status": "📊"},
            {"time": "14:22", "activity": "System performance check completed", "status": "✅"}
        ]
        
        activity_df = pd.DataFrame(recent_activities)
        
        for _, activity in activity_df.iterrows():
            col_time, col_activity, col_status = st.columns([1, 4, 1])
            
            with col_time:
                st.write(activity['time'])
            
            with col_activity:
                st.write(activity['activity'])
            
            with col_status:
                st.write(activity['status'])
