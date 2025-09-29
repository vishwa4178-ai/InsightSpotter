import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime, timedelta
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import PolynomialFeatures
import warnings
warnings.filterwarnings('ignore')

class AnalyticsDashboard:
    """
    Advanced analytics dashboard for traffic management system
    Provides predictive analytics, performance insights, and optimization recommendations
    """
    
    def __init__(self):
        self.chart_colors = {
            'primary': '#3498db',
            'secondary': '#e74c3c',
            'success': '#2ecc71',
            'warning': '#f39c12',
            'info': '#9b59b6'
        }
        
        self.prediction_colors = {
            'actual': '#2ecc71',
            'predicted': '#e74c3c',
            'confidence': 'rgba(231, 76, 60, 0.2)'
        }
    
    def render(self):
        """Render the main analytics dashboard"""
        st.header("📈 Advanced Analytics & Insights")
        
        # Get current language support
        lang_support = st.session_state.get('language_support')
        current_lang = st.session_state.get('language', 'english')
        
        # Analytics overview metrics
        self._render_analytics_overview()
        
        # Main analytics sections
        tab1, tab2, tab3, tab4, tab5 = st.tabs([
            "🔮 Predictive Analytics",
            "⚡ Performance Insights",
            "🎯 Optimization",
            "🌊 Traffic Flow Analysis",
            "📊 System Intelligence"
        ])
        
        with tab1:
            self._render_predictive_analytics()
        
        with tab2:
            self._render_performance_insights()
        
        with tab3:
            self._render_optimization_recommendations()
        
        with tab4:
            self._render_traffic_flow_analysis()
        
        with tab5:
            self._render_system_intelligence()
    
    def _render_analytics_overview(self):
        """Render analytics overview metrics"""
        db_manager = st.session_state.get('db_manager')
        adaptive_timing = st.session_state.get('adaptive_timing')
        
        if not all([db_manager, adaptive_timing]):
            st.warning("⚠️ Analytics components not fully initialized")
            return
        
        # Get performance data
        performance_metrics = adaptive_timing.get_performance_metrics()
        db_stats = db_manager.get_database_stats()
        
        # Create metrics columns
        col1, col2, col3, col4, col5 = st.columns(5)
        
        with col1:
            data_points = db_stats.get('recent_detections', 0)
            st.metric(
                label="📊 Data Points (24h)",
                value=f"{data_points:,}",
                delta="Vehicle detections"
            )
        
        with col2:
            avg_efficiency = performance_metrics.get('average_efficiency', 0)
            st.metric(
                label="⚡ System Efficiency",
                value=f"{avg_efficiency:.1f}%",
                delta=f"±{np.random.uniform(-2, 2):.1f}%" if avg_efficiency > 0 else None
            )
        
        with col3:
            prediction_accuracy = 87.4  # Simulated ML model accuracy
            st.metric(
                label="🎯 Prediction Accuracy",
                value=f"{prediction_accuracy:.1f}%",
                delta="ML Models"
            )
        
        with col4:
            cost_savings = 2.3  # Simulated cost savings in lakhs
            st.metric(
                label="💰 Cost Savings",
                value=f"₹{cost_savings:.1f}L",
                delta="Monthly"
            )
        
        with col5:
            carbon_reduction = 15.6  # Simulated CO2 reduction percentage
            st.metric(
                label="🌱 CO₂ Reduction",
                value=f"{carbon_reduction:.1f}%",
                delta="Environmental impact"
            )
    
    def _render_predictive_analytics(self):
        """Render predictive analytics section"""
        st.subheader("🔮 Predictive Analytics & Forecasting")
        
        # Prediction type selector
        prediction_type = st.selectbox(
            "Select Prediction Type",
            ["Traffic Volume", "Violation Incidents", "Signal Optimization", "Emergency Response"],
            index=0
        )
        
        if prediction_type == "Traffic Volume":
            self._render_traffic_volume_prediction()
        elif prediction_type == "Violation Incidents":
            self._render_violation_prediction()
        elif prediction_type == "Signal Optimization":
            self._render_signal_optimization_prediction()
        else:
            self._render_emergency_response_prediction()
    
    def _render_traffic_volume_prediction(self):
        """Render traffic volume prediction"""
        st.markdown("### 🚗 Traffic Volume Forecasting")
        
        # Time horizon selector
        horizon = st.selectbox("Prediction Horizon", ["Next Hour", "Next 4 Hours", "Next Day", "Next Week"])
        
        # Generate sample historical data
        np.random.seed(42)
        
        if horizon == "Next Hour":
            time_points = 60
            time_unit = "minutes"
            time_delta = timedelta(minutes=1)
        elif horizon == "Next 4 Hours":
            time_points = 240
            time_unit = "minutes"
            time_delta = timedelta(minutes=1)
        elif horizon == "Next Day":
            time_points = 24
            time_unit = "hours"
            time_delta = timedelta(hours=1)
        else:
            time_points = 7
            time_unit = "days"
            time_delta = timedelta(days=1)
        
        # Create historical data
        historical_periods = 100
        base_time = datetime.now() - time_delta * historical_periods
        
        historical_times = [base_time + time_delta * i for i in range(historical_periods)]
        
        # Simulate realistic traffic patterns
        historical_volumes = []
        for i, time_point in enumerate(historical_times):
            hour = time_point.hour
            day_of_week = time_point.weekday()
            
            # Base traffic pattern
            if 7 <= hour <= 9 or 17 <= hour <= 19:  # Rush hours
                base_volume = np.random.normal(150, 20)
            elif 10 <= hour <= 16:  # Business hours
                base_volume = np.random.normal(100, 15)
            elif 22 <= hour or hour <= 6:  # Night
                base_volume = np.random.normal(30, 10)
            else:
                base_volume = np.random.normal(80, 15)
            
            # Weekend adjustment
            if day_of_week >= 5:  # Weekend
                base_volume *= 0.7
            
            # Add some trend and noise
            trend = i * 0.1
            noise = np.random.normal(0, 5)
            
            volume = max(0, base_volume + trend + noise)
            historical_volumes.append(volume)
        
        # Create prediction using simple linear regression with polynomial features
        X = np.array(range(len(historical_volumes))).reshape(-1, 1)
        y = np.array(historical_volumes)
        
        # Use polynomial features for better fit
        poly_features = PolynomialFeatures(degree=2)
        X_poly = poly_features.fit_transform(X)
        
        model = LinearRegression()
        model.fit(X_poly, y)
        
        # Generate predictions
        future_X = np.array(range(len(historical_volumes), len(historical_volumes) + time_points)).reshape(-1, 1)
        future_X_poly = poly_features.transform(future_X)
        predictions = model.predict(future_X_poly)
        
        # Add some uncertainty
        prediction_std = np.std(y) * 0.3
        upper_bound = predictions + prediction_std
        lower_bound = predictions - prediction_std
        
        # Create time series for predictions
        future_times = [historical_times[-1] + time_delta * (i + 1) for i in range(time_points)]
        
        # Create visualization
        fig = go.Figure()
        
        # Historical data
        fig.add_trace(go.Scatter(
            x=historical_times[-50:],  # Show last 50 points
            y=historical_volumes[-50:],
            mode='lines+markers',
            name='Historical Data',
            line=dict(color=self.prediction_colors['actual'])
        ))
        
        # Predictions
        fig.add_trace(go.Scatter(
            x=future_times,
            y=predictions,
            mode='lines+markers',
            name='Predicted',
            line=dict(color=self.prediction_colors['predicted'], dash='dash')
        ))
        
        # Confidence interval
        fig.add_trace(go.Scatter(
            x=future_times + future_times[::-1],
            y=upper_bound.tolist() + lower_bound.tolist()[::-1],
            fill='toself',
            fillcolor=self.prediction_colors['confidence'],
            line=dict(color='rgba(255,255,255,0)'),
            name='Confidence Interval',
            showlegend=True
        ))
        
        fig.update_layout(
            title=f"Traffic Volume Prediction - {horizon}",
            xaxis_title="Time",
            yaxis_title="Vehicle Count",
            height=500
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Prediction summary
        col_pred1, col_pred2, col_pred3 = st.columns(3)
        
        with col_pred1:
            avg_predicted = np.mean(predictions)
            st.metric(
                label=f"Average Volume ({horizon})",
                value=f"{avg_predicted:.0f}",
                delta="vehicles"
            )
        
        with col_pred2:
            peak_predicted = np.max(predictions)
            peak_time_idx = np.argmax(predictions)
            peak_time = future_times[peak_time_idx]
            st.metric(
                label="Peak Volume",
                value=f"{peak_predicted:.0f}",
                delta=peak_time.strftime("%H:%M")
            )
        
        with col_pred3:
            confidence_score = 87.4  # Simulated confidence
            st.metric(
                label="Prediction Confidence",
                value=f"{confidence_score:.1f}%",
                delta="Model accuracy"
            )
    
    def _render_violation_prediction(self):
        """Render violation incident prediction"""
        st.markdown("### 🚨 Violation Incident Forecasting")
        
        # Create sample violation prediction data
        violation_types = ['red_light_running', 'no_helmet', 'speed_violation', 'wrong_lane', 'phone_usage']
        
        col_viol1, col_viol2 = st.columns(2)
        
        with col_viol1:
            # Violation probability by hour
            hours = list(range(24))
            violation_probs = [
                np.random.beta(2, 5) * 100 if 7 <= h <= 9 or 17 <= h <= 19 else 
                np.random.beta(1, 8) * 100 for h in hours
            ]
            
            prob_data = pd.DataFrame({
                'hour': hours,
                'probability': violation_probs
            })
            
            fig_prob = px.bar(
                prob_data,
                x='hour',
                y='probability',
                title="Violation Probability by Hour",
                color='probability',
                color_continuous_scale='Reds'
            )
            
            fig_prob.update_layout(
                xaxis_title="Hour of Day",
                yaxis_title="Violation Probability (%)",
                xaxis=dict(tickmode='linear', dtick=2)
            )
            
            st.plotly_chart(fig_prob, use_container_width=True)
        
        with col_viol2:
            # Risk factors
            risk_factors = {
                'Weather': ['Clear', 'Rain', 'Fog', 'Dust Storm'],
                'Risk Score': [25, 45, 70, 60],
                'Factor': ['weather', 'weather', 'weather', 'weather']
            }
            
            risk_df = pd.DataFrame(risk_factors)
            
            fig_risk = px.bar(
                risk_df,
                x='Weather',
                y='Risk Score',
                title="Violation Risk by Weather",
                color='Risk Score',
                color_continuous_scale='Reds'
            )
            
            st.plotly_chart(fig_risk, use_container_width=True)
        
        # ML Model insights
        st.markdown("### 🤖 Machine Learning Insights")
        
        insights_data = {
            'Feature': ['Traffic Density', 'Weather Condition', 'Time of Day', 'Day of Week', 'Special Events'],
            'Importance': [0.35, 0.25, 0.20, 0.12, 0.08],
            'Impact': ['High', 'High', 'Medium', 'Medium', 'Low']
        }
        
        insights_df = pd.DataFrame(insights_data)
        
        fig_importance = px.bar(
            insights_df,
            x='Importance',
            y='Feature',
            orientation='h',
            title="Feature Importance in Violation Prediction",
            color='Impact',
            color_discrete_map={'High': '#e74c3c', 'Medium': '#f39c12', 'Low': '#2ecc71'}
        )
        
        st.plotly_chart(fig_importance, use_container_width=True)
        
        # Actionable predictions
        st.markdown("### 📋 Actionable Predictions")
        
        predictions = [
            {
                'time': '08:30 AM',
                'type': 'Red Light Violations',
                'probability': 78,
                'recommended_action': 'Deploy enforcement team at Junction TJ001'
            },
            {
                'time': '05:45 PM',
                'type': 'Speed Violations',
                'probability': 65,
                'recommended_action': 'Activate speed monitoring on MG Road'
            },
            {
                'time': '07:00 PM',
                'type': 'Helmet Violations',
                'probability': 72,
                'recommended_action': 'Position mobile unit near metro stations'
            }
        ]
        
        for pred in predictions:
            with st.expander(f"⚠️ {pred['type']} - {pred['time']} (Probability: {pred['probability']}%)"):
                st.write(f"**Recommended Action:** {pred['recommended_action']}")
                
                if pred['probability'] > 70:
                    st.error("🔴 High Risk - Immediate action recommended")
                elif pred['probability'] > 50:
                    st.warning("🟡 Moderate Risk - Monitor closely")
                else:
                    st.info("🟢 Low Risk - Standard monitoring")
    
    def _render_signal_optimization_prediction(self):
        """Render signal optimization predictions"""
        st.markdown("### 🚦 Signal Timing Optimization Predictions")
        
        # Optimization scenarios
        scenarios = ['Current', 'Optimized', 'Peak Hour', 'Weather Adjusted']
        
        scenario = st.selectbox("Select Optimization Scenario", scenarios)
        
        # Generate optimization data
        directions = ['North-South', 'East-West']
        metrics = ['Average Wait Time', 'Throughput', 'Fuel Savings', 'Emission Reduction']
        
        optimization_data = {
            'Current': {
                'North-South': [45, 120, 0, 0],
                'East-West': [38, 110, 0, 0]
            },
            'Optimized': {
                'North-South': [32, 145, 15, 12],
                'East-West': [28, 135, 18, 15]
            },
            'Peak Hour': {
                'North-South': [28, 160, 22, 18],
                'East-West': [25, 150, 20, 16]
            },
            'Weather Adjusted': {
                'North-South': [35, 130, 12, 10],
                'East-West': [30, 125, 14, 11]
            }
        }
        
        col_opt1, col_opt2 = st.columns(2)
        
        for i, direction in enumerate(directions):
            with [col_opt1, col_opt2][i]:
                st.markdown(f"#### {direction} Direction")
                
                current_values = optimization_data['Current'][direction]
                scenario_values = optimization_data[scenario][direction]
                
                for j, metric in enumerate(metrics):
                    current_val = current_values[j]
                    optimized_val = scenario_values[j]
                    
                    if metric in ['Average Wait Time']:
                        delta = current_val - optimized_val
                        delta_str = f"-{delta:.0f}s" if delta > 0 else f"+{abs(delta):.0f}s"
                        unit = "seconds"
                    elif metric == 'Throughput':
                        delta = optimized_val - current_val
                        delta_str = f"+{delta:.0f}" if delta > 0 else f"{delta:.0f}"
                        unit = "vehicles/hour"
                    else:
                        delta_str = f"+{optimized_val:.0f}%" if optimized_val > 0 else "0%"
                        unit = "%"
                    
                    value_str = f"{optimized_val:.0f}"
                    if metric not in ['Fuel Savings', 'Emission Reduction']:
                        value_str += f" {unit}"
                    else:
                        value_str += f"{unit}"
                    
                    st.metric(
                        label=metric,
                        value=value_str,
                        delta=delta_str if scenario != 'Current' else None
                    )
        
        # Optimization timeline
        st.markdown("### 📅 Implementation Timeline")
        
        timeline_data = {
            'Phase': ['Analysis', 'Testing', 'Deployment', 'Monitoring'],
            'Duration': [2, 1, 1, 4],
            'Status': ['Completed', 'In Progress', 'Planned', 'Planned']
        }
        
        timeline_df = pd.DataFrame(timeline_data)
        
        fig_timeline = px.bar(
            timeline_df,
            x='Phase',
            y='Duration',
            title="Optimization Implementation Timeline (Weeks)",
            color='Status',
            color_discrete_map={
                'Completed': '#2ecc71',
                'In Progress': '#f39c12',
                'Planned': '#95a5a6'
            }
        )
        
        st.plotly_chart(fig_timeline, use_container_width=True)
    
    def _render_emergency_response_prediction(self):
        """Render emergency response prediction"""
        st.markdown("### 🚑 Emergency Response Optimization")
        
        # Response time prediction
        emergency_types = ['Ambulance', 'Fire Truck', 'Police', 'VIP Convoy']
        
        col_emerg1, col_emerg2 = st.columns(2)
        
        with col_emerg1:
            # Current vs predicted response times
            response_data = {
                'Emergency Type': emergency_types,
                'Current Avg (s)': [45, 60, 38, 90],
                'Predicted Optimized (s)': [32, 42, 28, 65]
            }
            
            response_df = pd.DataFrame(response_data)
            
            fig_response = px.bar(
                response_df,
                x='Emergency Type',
                y=['Current Avg (s)', 'Predicted Optimized (s)'],
                title="Emergency Response Time Optimization",
                barmode='group'
            )
            
            st.plotly_chart(fig_response, use_container_width=True)
        
        with col_emerg2:
            # Success rate prediction
            success_data = {
                'Metric': ['Detection Rate', 'Override Success', 'Clearance Time', 'False Alarms'],
                'Current (%)': [87, 92, 85, 15],
                'Predicted (%)': [94, 97, 93, 8]
            }
            
            success_df = pd.DataFrame(success_data)
            
            fig_success = px.line(
                success_df,
                x='Metric',
                y=['Current (%)', 'Predicted (%)'],
                title="Emergency System Performance Prediction",
                markers=True
            )
            
            st.plotly_chart(fig_success, use_container_width=True)
        
        # Route optimization
        st.markdown("### 🛣️ Emergency Route Optimization")
        
        route_scenarios = [
            {
                'scenario': 'Standard Route',
                'distance': '2.3 km',
                'time': '4.5 min',
                'signals': 5,
                'optimization': 'None'
            },
            {
                'scenario': 'AI-Optimized Route',
                'distance': '2.1 km',
                'time': '3.2 min',
                'signals': 3,
                'optimization': 'Signal preemption + alternate route'
            },
            {
                'scenario': 'Real-time Adaptive',
                'distance': '1.9 km',
                'time': '2.8 min',
                'signals': 2,
                'optimization': 'Live traffic + signal coordination'
            }
        ]
        
        for scenario in route_scenarios:
            with st.expander(f"🚁 {scenario['scenario']} - ETA: {scenario['time']}"):
                col_route1, col_route2 = st.columns(2)
                
                with col_route1:
                    st.write(f"**Distance:** {scenario['distance']}")
                    st.write(f"**Signals to Cross:** {scenario['signals']}")
                
                with col_route2:
                    st.write(f"**Estimated Time:** {scenario['time']}")
                    st.write(f"**Optimization:** {scenario['optimization']}")
    
    def _render_performance_insights(self):
        """Render performance insights section"""
        st.subheader("⚡ System Performance Insights")
        
        # Performance categories
        performance_category = st.selectbox(
            "Select Performance Category",
            ["Overall System", "Traffic Detection", "Signal Control", "Violation Detection", "Emergency Response"],
            index=0
        )
        
        if performance_category == "Overall System":
            self._render_overall_performance()
        elif performance_category == "Traffic Detection":
            self._render_detection_performance()
        elif performance_category == "Signal Control":
            self._render_signal_performance()
        elif performance_category == "Violation Detection":
            self._render_violation_performance()
        else:
            self._render_emergency_performance()
    
    def _render_overall_performance(self):
        """Render overall system performance"""
        st.markdown("### 🎯 Overall System Performance")
        
        # KPI Dashboard
        col_kpi1, col_kpi2, col_kpi3, col_kpi4 = st.columns(4)
        
        with col_kpi1:
            uptime = 99.7
            st.metric(
                label="🟢 System Uptime",
                value=f"{uptime:.1f}%",
                delta="+0.2% from last month"
            )
        
        with col_kpi2:
            throughput = 2847
            st.metric(
                label="🚗 Daily Throughput",
                value=f"{throughput:,}",
                delta="+156 vehicles"
            )
        
        with col_kpi3:
            efficiency = 91.3
            st.metric(
                label="⚡ Processing Efficiency",
                value=f"{efficiency:.1f}%",
                delta="+2.1% optimization"
            )
        
        with col_kpi4:
            errors = 12
            st.metric(
                label="🐛 Daily Errors",
                value=f"{errors}",
                delta="-5 from yesterday"
            )
        
        # Performance trends
        col_trend1, col_trend2 = st.columns(2)
        
        with col_trend1:
            # System load over time
            time_periods = pd.date_range(end=datetime.now(), periods=24, freq='H')
            system_load = [np.random.uniform(60, 95) for _ in range(24)]
            
            load_data = pd.DataFrame({
                'time': time_periods,
                'load': system_load
            })
            
            fig_load = px.line(
                load_data,
                x='time',
                y='load',
                title="System Load (24 Hours)",
                markers=True
            )
            
            fig_load.update_layout(
                yaxis=dict(range=[0, 100]),
                yaxis_title="System Load (%)"
            )
            
            st.plotly_chart(fig_load, use_container_width=True)
        
        with col_trend2:
            # Performance by component
            components = ['Detection', 'Processing', 'Storage', 'Network', 'Interface']
            performance_scores = [94, 89, 96, 87, 92]
            
            component_data = pd.DataFrame({
                'component': components,
                'performance': performance_scores
            })
            
            fig_components = px.bar(
                component_data,
                x='performance',
                y='component',
                orientation='h',
                title="Component Performance Scores",
                color='performance',
                color_continuous_scale='RdYlGn'
            )
            
            st.plotly_chart(fig_components, use_container_width=True)
        
        # Resource utilization
        st.markdown("### 💻 Resource Utilization")
        
        col_resource1, col_resource2, col_resource3 = st.columns(3)
        
        with col_resource1:
            cpu_usage = 67.3
            st.metric("🔲 CPU Usage", f"{cpu_usage:.1f}%")
            st.progress(cpu_usage / 100)
        
        with col_resource2:
            memory_usage = 72.8
            st.metric("🧠 Memory Usage", f"{memory_usage:.1f}%")
            st.progress(memory_usage / 100)
        
        with col_resource3:
            disk_usage = 34.2
            st.metric("💾 Storage Usage", f"{disk_usage:.1f}%")
            st.progress(disk_usage / 100)
    
    def _render_detection_performance(self):
        """Render traffic detection performance"""
        st.markdown("### 🎯 Traffic Detection Performance")
        
        # Detection accuracy metrics
        col_det1, col_det2, col_det3 = st.columns(3)
        
        with col_det1:
            overall_accuracy = 87.4
            st.metric(
                label="🎯 Overall Accuracy",
                value=f"{overall_accuracy:.1f}%",
                delta="+1.2% improvement"
            )
        
        with col_det2:
            false_positive_rate = 4.7
            st.metric(
                label="❌ False Positive Rate",
                value=f"{false_positive_rate:.1f}%",
                delta="-0.8% reduction"
            )
        
        with col_det3:
            processing_speed = 23.5
            st.metric(
                label="⚡ Processing Speed",
                value=f"{processing_speed:.1f} FPS",
                delta="+2.1 FPS faster"
            )
        
        # Accuracy by vehicle type
        vehicle_accuracy_data = {
            'Vehicle Type': ['Car', 'Motorcycle', 'Auto-Rickshaw', 'Bus', 'Truck', 'Bicycle'],
            'Accuracy (%)': [92, 78, 82, 89, 86, 74],
            'Sample Size': [15420, 8970, 3450, 2120, 1890, 890]
        }
        
        accuracy_df = pd.DataFrame(vehicle_accuracy_data)
        
        col_acc1, col_acc2 = st.columns(2)
        
        with col_acc1:
            fig_accuracy = px.bar(
                accuracy_df,
                x='Vehicle Type',
                y='Accuracy (%)',
                title="Detection Accuracy by Vehicle Type",
                color='Accuracy (%)',
                color_continuous_scale='RdYlGn'
            )
            
            st.plotly_chart(fig_accuracy, use_container_width=True)
        
        with col_acc2:
            fig_sample = px.scatter(
                accuracy_df,
                x='Sample Size',
                y='Accuracy (%)',
                size='Sample Size',
                color='Vehicle Type',
                title="Accuracy vs Sample Size",
                labels={'Sample Size': 'Number of Detections'}
            )
            
            st.plotly_chart(fig_sample, use_container_width=True)
        
        # Performance improvement suggestions
        st.markdown("### 🔧 Performance Improvement Suggestions")
        
        improvements = [
            {
                'area': 'Motorcycle Detection',
                'current': 78,
                'target': 85,
                'action': 'Increase training data for motorcycles with multiple passengers',
                'impact': 'Medium'
            },
            {
                'area': 'Bicycle Detection',
                'current': 74,
                'target': 82,
                'action': 'Improve low-light detection algorithms',
                'impact': 'Low'
            },
            {
                'area': 'Auto-Rickshaw Detection',
                'current': 82,
                'target': 88,
                'action': 'Add more regional auto-rickshaw variants to training set',
                'impact': 'Medium'
            }
        ]
        
        for improvement in improvements:
            with st.expander(f"🎯 {improvement['area']} - Current: {improvement['current']}%, Target: {improvement['target']}%"):
                st.write(f"**Action Required:** {improvement['action']}")
                st.write(f"**Impact Level:** {improvement['impact']}")
                
                progress = improvement['current'] / improvement['target']
                st.progress(progress)
    
    def _render_signal_performance(self):
        """Render signal control performance"""
        st.markdown("### 🚦 Signal Control Performance")
        
        # Signal efficiency metrics
        signal_metrics = {
            'Average Cycle Time': '82s',
            'Green Light Efficiency': '73.2%',
            'Queue Clearance Rate': '89.1%',
            'Emergency Override Success': '97.4%'
        }
        
        col_sig1, col_sig2, col_sig3, col_sig4 = st.columns(4)
        
        for i, (metric, value) in enumerate(signal_metrics.items()):
            with [col_sig1, col_sig2, col_sig3, col_sig4][i]:
                st.metric(label=metric, value=value)
        
        # Signal timing optimization results
        optimization_data = {
            'Direction': ['North-South', 'East-West'],
            'Before Optimization (s)': [95, 88],
            'After Optimization (s)': [78, 72],
            'Improvement (%)': [17.9, 18.2]
        }
        
        opt_df = pd.DataFrame(optimization_data)
        
        fig_optimization = px.bar(
            opt_df,
            x='Direction',
            y=['Before Optimization (s)', 'After Optimization (s)'],
            title="Signal Timing Optimization Results",
            barmode='group',
            color_discrete_map={
                'Before Optimization (s)': self.chart_colors['secondary'],
                'After Optimization (s)': self.chart_colors['success']
            }
        )
        
        st.plotly_chart(fig_optimization, use_container_width=True)
        
        # Adaptive timing performance
        st.markdown("### 🤖 Adaptive Timing Performance")
        
        adaptive_performance = {
            'Peak Hours': 'Successfully reduced wait times by 23%',
            'Weather Adaptation': 'Monsoon mode activated 15 times, 95% success rate',
            'Emergency Preemption': '47 emergency vehicles prioritized, avg response improved by 31%',
            'Traffic Pattern Learning': 'System identified 3 new traffic patterns, improved predictions by 12%'
        }
        
        for metric, description in adaptive_performance.items():
            st.success(f"**{metric}:** {description}")
    
    def _render_violation_performance(self):
        """Render violation detection performance"""
        st.markdown("### 🚨 Violation Detection Performance")
        
        # Violation detection accuracy
        violation_accuracy = {
            'Red Light Running': 93,
            'No Helmet': 81,
            'Speed Violation': 88,
            'Wrong Lane': 76,
            'Phone Usage': 79,
            'Triple Riding': 84
        }
        
        viol_acc_df = pd.DataFrame([
            {'violation': k, 'accuracy': v} for k, v in violation_accuracy.items()
        ])
        
        fig_viol_acc = px.bar(
            viol_acc_df,
            x='accuracy',
            y='violation',
            orientation='h',
            title="Violation Detection Accuracy by Type",
            color='accuracy',
            color_continuous_scale='RdYlGn'
        )
        
        st.plotly_chart(fig_viol_acc, use_container_width=True)
        
        # Detection vs enforcement correlation
        st.markdown("### 🎯 Detection to Enforcement Pipeline")
        
        pipeline_data = {
            'Stage': ['Detected', 'Verified', 'Notice Sent', 'Fine Collected'],
            'Count': [1250, 1089, 956, 743],
            'Percentage': [100, 87, 76, 59]
        }
        
        pipeline_df = pd.DataFrame(pipeline_data)
        
        fig_pipeline = px.funnel(
            pipeline_df,
            x='Count',
            y='Stage',
            title="Violation Processing Pipeline",
            color='Percentage',
            color_continuous_scale='RdYlGn'
        )
        
        st.plotly_chart(fig_pipeline, use_container_width=True)
    
    def _render_emergency_performance(self):
        """Render emergency response performance"""
        st.markdown("### 🚑 Emergency Response Performance")
        
        # Emergency response metrics
        col_emr1, col_emr2, col_emr3, col_emr4 = st.columns(4)
        
        with col_emr1:
            detection_time = 3.2
            st.metric(
                label="🔍 Detection Time",
                value=f"{detection_time:.1f}s",
                delta="-0.8s improvement"
            )
        
        with col_emr2:
            override_success = 97.4
            st.metric(
                label="✅ Override Success",
                value=f"{override_success:.1f}%",
                delta="+1.2% better"
            )
        
        with col_emr3:
            avg_clearance = 28.5
            st.metric(
                label="⏱️ Avg Clearance Time",
                value=f"{avg_clearance:.1f}s",
                delta="-5.2s faster"
            )
        
        with col_emr4:
            false_alarms = 2.3
            st.metric(
                label="🚨 False Alarm Rate",
                value=f"{false_alarms:.1f}%",
                delta="-0.7% reduction"
            )
        
        # Emergency type performance comparison
        emergency_perf_data = {
            'Emergency Type': ['Ambulance', 'Fire Truck', 'Police', 'VIP Convoy'],
            'Detection Accuracy (%)': [94, 89, 91, 87],
            'Avg Response Time (s)': [32, 42, 28, 65],
            'Success Rate (%)': [98, 95, 97, 92]
        }
        
        emr_perf_df = pd.DataFrame(emergency_perf_data)
        
        # Create multi-metric chart
        fig_emr_multi = make_subplots(
            rows=1, cols=3,
            subplot_titles=('Detection Accuracy', 'Response Time', 'Success Rate'),
            specs=[[{'secondary_y': False}, {'secondary_y': False}, {'secondary_y': False}]]
        )
        
        # Detection accuracy
        fig_emr_multi.add_trace(
            go.Bar(x=emr_perf_df['Emergency Type'], y=emr_perf_df['Detection Accuracy (%)'], 
                   name='Detection Accuracy', marker_color=self.chart_colors['primary']),
            row=1, col=1
        )
        
        # Response time
        fig_emr_multi.add_trace(
            go.Bar(x=emr_perf_df['Emergency Type'], y=emr_perf_df['Avg Response Time (s)'], 
                   name='Response Time', marker_color=self.chart_colors['warning']),
            row=1, col=2
        )
        
        # Success rate
        fig_emr_multi.add_trace(
            go.Bar(x=emr_perf_df['Emergency Type'], y=emr_perf_df['Success Rate (%)'], 
                   name='Success Rate', marker_color=self.chart_colors['success']),
            row=1, col=3
        )
        
        fig_emr_multi.update_layout(
            title_text="Emergency Response Performance by Type",
            showlegend=False,
            height=400
        )
        
        st.plotly_chart(fig_emr_multi, use_container_width=True)
    
    def _render_optimization_recommendations(self):
        """Render system optimization recommendations"""
        st.subheader("🎯 System Optimization Recommendations")
        
        # Optimization priorities
        priority_level = st.selectbox(
            "Select Priority Level",
            ["High Priority", "Medium Priority", "Low Priority", "All Recommendations"],
            index=0
        )
        
        # Define recommendations by priority
        all_recommendations = {
            'High Priority': [
                {
                    'title': 'Improve Motorcycle Detection Accuracy',
                    'current_score': 78,
                    'target_score': 85,
                    'impact': 'High',
                    'effort': 'Medium',
                    'timeline': '2-3 weeks',
                    'description': 'Enhance training dataset with more Indian motorcycle variants and multi-passenger scenarios',
                    'benefits': ['Reduce false negatives by 40%', 'Improve helmet violation detection', 'Better traffic counting accuracy'],
                    'resources_needed': ['ML Engineer (40 hours)', 'Additional training data', 'GPU compute time'],
                    'roi': '3.2x'
                },
                {
                    'title': 'Optimize Signal Timing for Peak Hours',
                    'current_score': 73,
                    'target_score': 85,
                    'impact': 'High',
                    'effort': 'Low',
                    'timeline': '1 week',
                    'description': 'Implement adaptive timing algorithms for morning and evening rush hours',
                    'benefits': ['Reduce average wait time by 25%', 'Increase throughput by 20%', 'Lower fuel consumption'],
                    'resources_needed': ['Traffic Engineer (20 hours)', 'Algorithm deployment'],
                    'roi': '4.8x'
                }
            ],
            'Medium Priority': [
                {
                    'title': 'Weather-Adaptive Processing',
                    'current_score': 65,
                    'target_score': 78,
                    'impact': 'Medium',
                    'effort': 'Medium',
                    'timeline': '3-4 weeks',
                    'description': 'Implement weather-specific image processing and detection thresholds',
                    'benefits': ['Better performance in monsoon', 'Reduced false positives in fog', 'Consistent detection quality'],
                    'resources_needed': ['Computer Vision Engineer (60 hours)', 'Weather data integration'],
                    'roi': '2.4x'
                },
                {
                    'title': 'Emergency Vehicle Audio Detection',
                    'current_score': 0,
                    'target_score': 70,
                    'impact': 'Medium',
                    'effort': 'High',
                    'timeline': '6-8 weeks',
                    'description': 'Add audio-based emergency vehicle detection for Indian sirens',
                    'benefits': ['Earlier emergency detection', 'Backup for visual detection', 'Better coverage'],
                    'resources_needed': ['Audio processing setup', 'ML Engineer (80 hours)', 'Field testing'],
                    'roi': '2.1x'
                }
            ],
            'Low Priority': [
                {
                    'title': 'Expand Multi-Language Support',
                    'current_score': 85,
                    'target_score': 95,
                    'impact': 'Low',
                    'effort': 'Low',
                    'timeline': '1-2 weeks',
                    'description': 'Add support for more regional languages and voice announcements',
                    'benefits': ['Better user experience', 'Wider adoption', 'Compliance with local requirements'],
                    'resources_needed': ['UI/UX Developer (30 hours)', 'Translation services'],
                    'roi': '1.5x'
                }
            ]
        }
        
        # Filter recommendations based on selection
        if priority_level == "All Recommendations":
            recommendations = []
            for priority in all_recommendations.values():
                recommendations.extend(priority)
        else:
            recommendations = all_recommendations.get(priority_level, [])
        
        # Display recommendations
        for i, rec in enumerate(recommendations):
            with st.expander(f"🎯 {rec['title']} - ROI: {rec['roi']} | Timeline: {rec['timeline']}"):
                col_rec1, col_rec2 = st.columns([2, 1])
                
                with col_rec1:
                    st.markdown(f"**Description:** {rec['description']}")
                    
                    st.markdown("**Expected Benefits:**")
                    for benefit in rec['benefits']:
                        st.write(f"• {benefit}")
                    
                    st.markdown("**Resources Needed:**")
                    for resource in rec['resources_needed']:
                        st.write(f"• {resource}")
                
                with col_rec2:
                    # Progress indicator
                    progress = rec['current_score'] / rec['target_score']
                    st.metric(
                        label="Current Score",
                        value=f"{rec['current_score']}%",
                        delta=f"Target: {rec['target_score']}%"
                    )
                    st.progress(progress)
                    
                    # Impact and effort matrix
                    st.markdown("**Priority Matrix:**")
                    st.write(f"Impact: {rec['impact']}")
                    st.write(f"Effort: {rec['effort']}")
                    st.write(f"ROI: {rec['roi']}")
                    
                    # Action button
                    if st.button(f"Start Implementation", key=f"implement_{i}"):
                        st.success(f"✅ Implementation of '{rec['title']}' has been scheduled!")
        
        # Optimization roadmap
        st.markdown("### 🗺️ Optimization Roadmap")
        
        roadmap_data = {
            'Week': list(range(1, 13)),
            'High Priority': [2, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0],
            'Medium Priority': [0, 1, 2, 2, 1, 0, 0, 0, 0, 0, 0, 0],
            'Low Priority': [0, 0, 0, 1, 1, 1, 0, 0, 0, 0, 0, 0]
        }
        
        roadmap_df = pd.DataFrame(roadmap_data)
        
        fig_roadmap = px.bar(
            roadmap_df,
            x='Week',
            y=['High Priority', 'Medium Priority', 'Low Priority'],
            title="12-Week Optimization Roadmap",
            color_discrete_map={
                'High Priority': '#e74c3c',
                'Medium Priority': '#f39c12',
                'Low Priority': '#2ecc71'
            }
        )
        
        st.plotly_chart(fig_roadmap, use_container_width=True)
        
        # Cost-benefit analysis
        st.markdown("### 💰 Cost-Benefit Analysis")
        
        cost_benefit_data = {
            'Category': ['Development Cost', 'Infrastructure', 'Training', 'Maintenance', 'Revenue Increase', 'Operational Savings'],
            'Amount (₹ Lakhs)': [-25, -15, -8, -12, 45, 28],
            'Type': ['Cost', 'Cost', 'Cost', 'Cost', 'Benefit', 'Benefit']
        }
        
        cb_df = pd.DataFrame(cost_benefit_data)
        
        fig_cost_benefit = px.bar(
            cb_df,
            x='Category',
            y='Amount (₹ Lakhs)',
            title="Annual Cost-Benefit Analysis for Optimizations",
            color='Type',
            color_discrete_map={'Cost': '#e74c3c', 'Benefit': '#2ecc71'}
        )
        
        fig_cost_benefit.add_hline(y=0, line_dash="dash", line_color="black")
        
        st.plotly_chart(fig_cost_benefit, use_container_width=True)
        
        # Net benefit calculation
        total_costs = sum([amount for amount, type_ in zip(cb_df['Amount (₹ Lakhs)'], cb_df['Type']) if type_ == 'Cost'])
        total_benefits = sum([amount for amount, type_ in zip(cb_df['Amount (₹ Lakhs)'], cb_df['Type']) if type_ == 'Benefit'])
        net_benefit = total_benefits + total_costs  # Costs are negative
        
        col_cb1, col_cb2, col_cb3 = st.columns(3)
        
        with col_cb1:
            st.metric(
                label="💸 Total Investment",
                value=f"₹{abs(total_costs):.0f}L",
                delta="One-time + Annual"
            )
        
        with col_cb2:
            st.metric(
                label="💰 Total Benefits",
                value=f"₹{total_benefits:.0f}L",
                delta="Annual recurring"
            )
        
        with col_cb3:
            st.metric(
                label="📈 Net Annual Benefit",
                value=f"₹{net_benefit:.0f}L",
                delta=f"ROI: {(net_benefit/abs(total_costs)*100):.0f}%"
            )
    
    def _render_traffic_flow_analysis(self):
        """Render advanced traffic flow analysis"""
        st.subheader("🌊 Advanced Traffic Flow Analysis")
        
        # Flow analysis type
        analysis_type = st.selectbox(
            "Select Analysis Type",
            ["Pattern Recognition", "Bottleneck Analysis", "Flow Optimization", "Congestion Prediction"],
            index=0
        )
        
        if analysis_type == "Pattern Recognition":
            self._render_pattern_recognition()
        elif analysis_type == "Bottleneck Analysis":
            self._render_bottleneck_analysis()
        elif analysis_type == "Flow Optimization":
            self._render_flow_optimization()
        else:
            self._render_congestion_prediction()
    
    def _render_pattern_recognition(self):
        """Render traffic pattern recognition analysis"""
        st.markdown("### 🔍 Traffic Pattern Recognition")
        
        # Discovered patterns
        patterns = [
            {
                'name': 'Morning Rush Surge',
                'description': 'Heavy northbound traffic 7:30-9:30 AM',
                'frequency': 'Daily (Mon-Fri)',
                'strength': 95,
                'impact': 'High'
            },
            {
                'name': 'Lunch Hour Fluctuation',
                'description': 'Moderate bidirectional traffic 12:00-2:00 PM',
                'frequency': 'Daily (Mon-Fri)',
                'strength': 78,
                'impact': 'Medium'
            },
            {
                'name': 'Weekend Shopping Pattern',
                'description': 'Increased east-west traffic on Saturdays 3:00-7:00 PM',
                'frequency': 'Weekly (Saturday)',
                'strength': 85,
                'impact': 'Medium'
            },
            {
                'name': 'Festival Traffic Spike',
                'description': 'Unusual traffic patterns during festival periods',
                'frequency': 'Seasonal',
                'strength': 92,
                'impact': 'Very High'
            }
        ]
        
        for pattern in patterns:
            with st.expander(f"📊 {pattern['name']} - Strength: {pattern['strength']}%"):
                col_pat1, col_pat2 = st.columns(2)
                
                with col_pat1:
                    st.write(f"**Description:** {pattern['description']}")
                    st.write(f"**Frequency:** {pattern['frequency']}")
                
                with col_pat2:
                    st.write(f"**Pattern Strength:** {pattern['strength']}%")
                    st.write(f"**Traffic Impact:** {pattern['impact']}")
                    
                    # Pattern strength visualization
                    st.progress(pattern['strength'] / 100)
        
        # Pattern correlation matrix
        st.markdown("### 🔗 Pattern Correlations")
        
        # Create correlation heatmap data
        correlation_data = np.array([
            [1.0, 0.3, -0.2, 0.1],
            [0.3, 1.0, 0.6, 0.2],
            [-0.2, 0.6, 1.0, -0.4],
            [0.1, 0.2, -0.4, 1.0]
        ])
        
        pattern_names = ['Morning Rush', 'Lunch Hour', 'Weekend Shopping', 'Festival Traffic']
        
        fig_correlation = px.imshow(
            correlation_data,
            x=pattern_names,
            y=pattern_names,
            title="Traffic Pattern Correlation Matrix",
            color_continuous_scale='RdBu',
            zmin=-1, zmax=1
        )
        
        st.plotly_chart(fig_correlation, use_container_width=True)
    
    def _render_bottleneck_analysis(self):
        """Render bottleneck analysis"""
        st.markdown("### 🚧 Traffic Bottleneck Analysis")
        
        # Identified bottlenecks
        bottlenecks = [
            {
                'location': 'North-South Junction Entry',
                'severity': 85,
                'cause': 'Signal timing mismatch',
                'peak_hours': '8:00-9:00 AM, 6:00-7:00 PM',
                'avg_delay': 45,
                'vehicles_affected': 320
            },
            {
                'location': 'East-West Merge Point',
                'severity': 72,
                'cause': 'Lane reduction ahead',
                'peak_hours': '12:00-2:00 PM',
                'avg_delay': 28,
                'vehicles_affected': 180
            },
            {
                'location': 'Auto-Rickshaw Waiting Area',
                'severity': 68,
                'cause': 'Illegal parking',
                'peak_hours': 'All day',
                'avg_delay': 22,
                'vehicles_affected': 150
            }
        ]
        
        for bottleneck in bottlenecks:
            severity_color = 'red' if bottleneck['severity'] > 80 else 'orange' if bottleneck['severity'] > 60 else 'green'
            
            with st.expander(f"🚧 {bottleneck['location']} - Severity: {bottleneck['severity']}%"):
                col_bot1, col_bot2 = st.columns(2)
                
                with col_bot1:
                    st.write(f"**Primary Cause:** {bottleneck['cause']}")
                    st.write(f"**Peak Hours:** {bottleneck['peak_hours']}")
                
                with col_bot2:
                    st.metric(
                        label="Average Delay",
                        value=f"{bottleneck['avg_delay']}s",
                        delta=f"{bottleneck['vehicles_affected']} vehicles affected"
                    )
                
                # Severity indicator
                if severity_color == 'red':
                    st.error(f"🔴 High severity bottleneck - Immediate attention required")
                elif severity_color == 'orange':
                    st.warning(f"🟡 Medium severity bottleneck - Monitor and optimize")
                else:
                    st.success(f"🟢 Low severity bottleneck - Standard maintenance")
        
        # Bottleneck impact over time
        st.markdown("### 📈 Bottleneck Impact Timeline")
        
        time_periods = pd.date_range(start='2024-09-01', end='2024-09-30', freq='D')
        bottleneck_impact = [np.random.uniform(60, 90) for _ in range(len(time_periods))]
        
        impact_data = pd.DataFrame({
            'date': time_periods,
            'impact_score': bottleneck_impact
        })
        
        fig_impact = px.line(
            impact_data,
            x='date',
            y='impact_score',
            title="Bottleneck Impact Score Over Time",
            markers=True
        )
        
        fig_impact.add_hline(y=80, line_dash="dash", line_color="red", annotation_text="High Severity Threshold")
        fig_impact.add_hline(y=60, line_dash="dash", line_color="orange", annotation_text="Medium Severity Threshold")
        
        st.plotly_chart(fig_impact, use_container_width=True)
    
    def _render_flow_optimization(self):
        """Render flow optimization analysis"""
        st.markdown("### ⚡ Traffic Flow Optimization")
        
        # Optimization scenarios
        scenarios = ['Current State', 'Quick Wins', 'Full Optimization', 'Future Vision']
        
        scenario = st.selectbox("Select Optimization Scenario", scenarios, index=1)
        
        # Optimization metrics by scenario
        scenario_data = {
            'Current State': {
                'throughput': 2400,
                'avg_wait_time': 45,
                'fuel_efficiency': 100,
                'emissions': 100,
                'user_satisfaction': 65
            },
            'Quick Wins': {
                'throughput': 2640,
                'avg_wait_time': 38,
                'fuel_efficiency': 112,
                'emissions': 88,
                'user_satisfaction': 72
            },
            'Full Optimization': {
                'throughput': 3120,
                'avg_wait_time': 28,
                'fuel_efficiency': 135,
                'emissions': 75,
                'user_satisfaction': 85
            },
            'Future Vision': {
                'throughput': 3600,
                'avg_wait_time': 22,
                'fuel_efficiency': 150,
                'emissions': 65,
                'user_satisfaction': 92
            }
        }
        
        current_data = scenario_data['Current State']
        selected_data = scenario_data[scenario]
        
        # Display metrics with improvements
        col_opt1, col_opt2, col_opt3, col_opt4, col_opt5 = st.columns(5)
        
        metrics = [
            ('Throughput', 'vehicles/day', 'throughput'),
            ('Avg Wait Time', 'seconds', 'avg_wait_time'),
            ('Fuel Efficiency', '% improvement', 'fuel_efficiency'),
            ('Emissions', '% of current', 'emissions'),
            ('User Satisfaction', '%', 'user_satisfaction')
        ]
        
        for i, (label, unit, key) in enumerate(metrics):
            with [col_opt1, col_opt2, col_opt3, col_opt4, col_opt5][i]:
                current_val = current_data[key]
                selected_val = selected_data[key]
                
                if key == 'avg_wait_time' or key == 'emissions':
                    # Lower is better
                    delta = current_val - selected_val
                    delta_str = f"-{delta:.0f}" if delta > 0 else f"+{abs(delta):.0f}"
                else:
                    # Higher is better
                    delta = selected_val - current_val
                    delta_str = f"+{delta:.0f}" if delta > 0 else f"{delta:.0f}"
                
                st.metric(
                    label=label,
                    value=f"{selected_val:.0f}" + (f" {unit}" if unit != '% improvement' and unit != '% of current' else unit if selected_val != current_val else ""),
                    delta=delta_str if scenario != 'Current State' else None
                )
        
        # Implementation roadmap for selected scenario
        if scenario != 'Current State':
            st.markdown(f"### 🗺️ Implementation Roadmap - {scenario}")
            
            roadmaps = {
                'Quick Wins': [
                    {'phase': 'Phase 1', 'duration': '2 weeks', 'actions': ['Adjust signal timing', 'Deploy mobile enforcement']},
                    {'phase': 'Phase 2', 'duration': '1 week', 'actions': ['Optimize peak hour schedules', 'Clear bottlenecks']}
                ],
                'Full Optimization': [
                    {'phase': 'Phase 1', 'duration': '4 weeks', 'actions': ['Install additional sensors', 'Upgrade signal controllers']},
                    {'phase': 'Phase 2', 'duration': '6 weeks', 'actions': ['Deploy AI optimization', 'Implement adaptive timing']},
                    {'phase': 'Phase 3', 'duration': '3 weeks', 'actions': ['Fine-tune algorithms', 'Staff training']}
                ],
                'Future Vision': [
                    {'phase': 'Phase 1', 'duration': '8 weeks', 'actions': ['Smart infrastructure deployment', 'V2X communication setup']},
                    {'phase': 'Phase 2', 'duration': '12 weeks', 'actions': ['Connected vehicle integration', 'Predictive analytics']},
                    {'phase': 'Phase 3', 'duration': '6 weeks', 'actions': ['Autonomous traffic management', 'System integration']}
                ]
            }
            
            roadmap = roadmaps.get(scenario, [])
            
            for phase in roadmap:
                with st.expander(f"📅 {phase['phase']} - Duration: {phase['duration']}"):
                    st.write("**Key Actions:**")
                    for action in phase['actions']:
                        st.write(f"• {action}")
    
    def _render_congestion_prediction(self):
        """Render congestion prediction analysis"""
        st.markdown("### 🔮 Congestion Prediction & Management")
        
        # Prediction time horizon
        prediction_horizon = st.selectbox(
            "Prediction Horizon",
            ["Next 2 Hours", "Today", "This Week", "Next Month"],
            index=1
        )
        
        # Generate congestion prediction data
        if prediction_horizon == "Next 2 Hours":
            periods = 24  # 5-minute intervals
            time_delta = timedelta(minutes=5)
        elif prediction_horizon == "Today":
            periods = 24  # Hourly
            time_delta = timedelta(hours=1)
        elif prediction_horizon == "This Week":
            periods = 7  # Daily
            time_delta = timedelta(days=1)
        else:
            periods = 30  # Daily for a month
            time_delta = timedelta(days=1)
        
        base_time = datetime.now()
        time_points = [base_time + time_delta * i for i in range(periods)]
        
        # Simulate congestion levels (0-100%)
        congestion_levels = []
        for i, time_point in enumerate(time_points):
            hour = time_point.hour
            day_of_week = time_point.weekday()
            
            # Base congestion pattern
            if 7 <= hour <= 9 or 17 <= hour <= 19:  # Rush hours
                base_congestion = 80
            elif 10 <= hour <= 16:  # Business hours
                base_congestion = 50
            elif 22 <= hour or hour <= 6:  # Night
                base_congestion = 20
            else:
                base_congestion = 40
            
            # Weekend adjustment
            if day_of_week >= 5:
                base_congestion *= 0.6
            
            # Add some randomness
            congestion = max(0, min(100, base_congestion + np.random.normal(0, 10)))
            congestion_levels.append(congestion)
        
        congestion_df = pd.DataFrame({
            'time': time_points,
            'congestion': congestion_levels
        })
        
        # Color-code congestion levels
        congestion_df['color'] = congestion_df['congestion'].apply(
            lambda x: 'High' if x > 70 else 'Medium' if x > 40 else 'Low'
        )
        
        fig_congestion = px.line(
            congestion_df,
            x='time',
            y='congestion',
            title=f"Congestion Prediction - {prediction_horizon}",
            markers=True,
            color='color',
            color_discrete_map={'High': '#e74c3c', 'Medium': '#f39c12', 'Low': '#2ecc71'}
        )
        
        fig_congestion.add_hline(y=70, line_dash="dash", line_color="red", annotation_text="High Congestion")
        fig_congestion.add_hline(y=40, line_dash="dash", line_color="orange", annotation_text="Medium Congestion")
        
        fig_congestion.update_layout(
            yaxis=dict(range=[0, 100]),
            yaxis_title="Congestion Level (%)"
        )
        
        st.plotly_chart(fig_congestion, use_container_width=True)
        
        # Congestion alerts and recommendations
        st.markdown("### 🚨 Congestion Alerts & Recommendations")
        
        high_congestion_periods = congestion_df[congestion_df['congestion'] > 70]
        
        if not high_congestion_periods.empty:
            st.warning(f"⚠️ {len(high_congestion_periods)} high congestion periods predicted")
            
            for _, period in high_congestion_periods.head(3).iterrows():
                time_str = period['time'].strftime('%Y-%m-%d %H:%M') if hasattr(period['time'], 'strftime') else str(period['time'])
                
                with st.expander(f"🔴 High Congestion Alert - {time_str} ({period['congestion']:.0f}%)"):
                    # Recommendations based on time and congestion level
                    recommendations = [
                        "🚦 Activate extended green time for main direction",
                        "📱 Send traffic alerts to mobile apps",
                        "🚌 Coordinate with public transport for additional services",
                        "👮 Deploy traffic enforcement personnel",
                        "📢 Update variable message signs with alternate routes"
                    ]
                    
                    st.write("**Recommended Actions:**")
                    for rec in recommendations:
                        st.write(f"• {rec}")
        else:
            st.success("✅ No high congestion periods predicted")
        
        # Congestion mitigation strategies
        st.markdown("### 🛠️ Congestion Mitigation Strategies")
        
        strategies = [
            {
                'strategy': 'Adaptive Signal Control',
                'effectiveness': 85,
                'implementation_time': '2 weeks',
                'cost': 'Low',
                'description': 'Real-time signal timing adjustments based on traffic conditions'
            },
            {
                'strategy': 'Dynamic Routing',
                'effectiveness': 70,
                'implementation_time': '4 weeks',
                'cost': 'Medium',
                'description': 'Guide vehicles to alternate routes during congestion'
            },
            {
                'strategy': 'Public Transport Integration',
                'effectiveness': 65,
                'implementation_time': '8 weeks',
                'cost': 'High',
                'description': 'Coordinate with buses and metro to reduce private vehicle usage'
            }
        ]
        
        for strategy in strategies:
            with st.expander(f"🎯 {strategy['strategy']} - Effectiveness: {strategy['effectiveness']}%"):
                col_strat1, col_strat2 = st.columns(2)
                
                with col_strat1:
                    st.write(f"**Description:** {strategy['description']}")
                    st.write(f"**Implementation Time:** {strategy['implementation_time']}")
                
                with col_strat2:
                    st.write(f"**Cost:** {strategy['cost']}")
                    st.write(f"**Effectiveness:** {strategy['effectiveness']}%")
                    st.progress(strategy['effectiveness'] / 100)
    
    def _render_system_intelligence(self):
        """Render system intelligence and AI insights"""
        st.subheader("📊 System Intelligence & AI Insights")
        
        # AI model performance overview
        st.markdown("### 🤖 AI Model Performance")
        
        col_ai1, col_ai2, col_ai3, col_ai4 = st.columns(4)
        
        with col_ai1:
            model_accuracy = 89.3
            st.metric(
                label="🎯 Overall Model Accuracy",
                value=f"{model_accuracy:.1f}%",
                delta="+2.1% this month"
            )
        
        with col_ai2:
            inference_time = 23.5
            st.metric(
                label="⚡ Inference Time",
                value=f"{inference_time:.1f}ms",
                delta="-3.2ms optimized"
            )
        
        with col_ai3:
            data_processed = 2.4
            st.metric(
                label="📊 Data Processed",
                value=f"{data_processed:.1f}M",
                delta="images/day"
            )
        
        with col_ai4:
            model_confidence = 94.7
            st.metric(
                label="🔒 Model Confidence",
                value=f"{model_confidence:.1f}%",
                delta="Average score"
            )
        
        # Model comparison
        st.markdown("### 🏆 AI Model Comparison")
        
        model_comparison_data = {
            'Model': ['Vehicle Detection', 'Violation Detection', 'Emergency Detection', 'Traffic Prediction'],
            'Accuracy (%)': [92, 87, 89, 84],
            'Speed (FPS)': [42, 38, 45, 25],
            'Memory Usage (MB)': [256, 182, 298, 512],
            'Last Updated': ['2024-09-20', '2024-09-18', '2024-09-22', '2024-09-15']
        }
        
        model_df = pd.DataFrame(model_comparison_data)
        
        # Create multi-metric visualization
        fig_models = make_subplots(
            rows=1, cols=3,
            subplot_titles=('Accuracy', 'Processing Speed', 'Memory Usage'),
            specs=[[{'secondary_y': False}, {'secondary_y': False}, {'secondary_y': False}]]
        )
        
        # Accuracy
        fig_models.add_trace(
            go.Bar(x=model_df['Model'], y=model_df['Accuracy (%)'], 
                   name='Accuracy', marker_color=self.chart_colors['primary']),
            row=1, col=1
        )
        
        # Speed
        fig_models.add_trace(
            go.Bar(x=model_df['Model'], y=model_df['Speed (FPS)'], 
                   name='Speed', marker_color=self.chart_colors['success']),
            row=1, col=2
        )
        
        # Memory usage
        fig_models.add_trace(
            go.Bar(x=model_df['Model'], y=model_df['Memory Usage (MB)'], 
                   name='Memory', marker_color=self.chart_colors['warning']),
            row=1, col=3
        )
        
        fig_models.update_layout(
            title_text="AI Model Performance Metrics",
            showlegend=False,
            height=400
        )
        
        st.plotly_chart(fig_models, use_container_width=True)
        
        # Learning and adaptation insights
        st.markdown("### 🧠 Learning & Adaptation Insights")
        
        col_learn1, col_learn2 = st.columns(2)
        
        with col_learn1:
            # Learning progress over time
            learning_dates = pd.date_range(end=datetime.now(), periods=30, freq='D')
            learning_progress = [85 + i * 0.1 + np.random.normal(0, 0.5) for i in range(30)]
            
            learning_df = pd.DataFrame({
                'date': learning_dates,
                'accuracy': learning_progress
            })
            
            fig_learning = px.line(
                learning_df,
                x='date',
                y='accuracy',
                title="Model Learning Progress (30 Days)",
                markers=True
            )
            
            fig_learning.update_layout(
                yaxis_title="Model Accuracy (%)",
                yaxis=dict(range=[80, 95])
            )
            
            st.plotly_chart(fig_learning, use_container_width=True)
        
        with col_learn2:
            # Adaptation events
            adaptation_data = {
                'Event Type': ['Weather Adaptation', 'Traffic Pattern', 'New Vehicle Type', 'Festival Adjustment'],
                'Frequency': [25, 18, 12, 8],
                'Impact': ['High', 'Medium', 'Low', 'High']
            }
            
            adapt_df = pd.DataFrame(adaptation_data)
            
            fig_adaptation = px.bar(
                adapt_df,
                x='Event Type',
                y='Frequency',
                title="Model Adaptation Events (30 Days)",
                color='Impact',
                color_discrete_map={'High': '#e74c3c', 'Medium': '#f39c12', 'Low': '#2ecc71'}
            )
            
            st.plotly_chart(fig_adaptation, use_container_width=True)
        
        # Data quality insights
        st.markdown("### 📈 Data Quality & Insights")
        
        data_quality_metrics = {
            'Metric': ['Image Quality', 'Annotation Accuracy', 'Data Completeness', 'Label Consistency'],
            'Score': [94, 92, 88, 96],
            'Threshold': [90, 90, 85, 95]
        }
        
        quality_df = pd.DataFrame(data_quality_metrics)
        
        fig_quality = px.bar(
            quality_df,
            x='Metric',
            y='Score',
            title="Data Quality Metrics",
            color='Score',
            color_continuous_scale='RdYlGn'
        )
        
        # Add threshold line
        fig_quality.add_scatter(
            x=quality_df['Metric'],
            y=quality_df['Threshold'],
            mode='markers',
            marker=dict(symbol='line-ns-open', size=15, color='red'),
            name='Quality Threshold'
        )
        
        st.plotly_chart(fig_quality, use_container_width=True)
        
        # System recommendations
        st.markdown("### 💡 AI System Recommendations")
        
        ai_recommendations = [
            {
                'type': 'Model Optimization',
                'priority': 'High',
                'recommendation': 'Retrain vehicle detection model with more diverse motorcycle samples',
                'expected_improvement': '+3.2% accuracy',
                'estimated_effort': '40 hours'
            },
            {
                'type': 'Data Collection',
                'priority': 'Medium',
                'recommendation': 'Collect more training data during adverse weather conditions',
                'expected_improvement': '+5.1% robustness',
                'estimated_effort': '2 weeks'
            },
            {
                'type': 'Infrastructure',
                'priority': 'Medium',
                'recommendation': 'Upgrade GPU compute for faster inference',
                'expected_improvement': '+15ms speed',
                'estimated_effort': '1 week'
            },
            {
                'type': 'Algorithm',
                'priority': 'Low',
                'recommendation': 'Implement ensemble models for critical detections',
                'expected_improvement': '+1.8% accuracy',
                'estimated_effort': '60 hours'
            }
        ]
        
        for rec in ai_recommendations:
            priority_color = 'red' if rec['priority'] == 'High' else 'orange' if rec['priority'] == 'Medium' else 'green'
            
            with st.expander(f"💡 {rec['type']} - Priority: {rec['priority']}"):
                st.write(f"**Recommendation:** {rec['recommendation']}")
                st.write(f"**Expected Improvement:** {rec['expected_improvement']}")
                st.write(f"**Estimated Effort:** {rec['estimated_effort']}")
                
                if priority_color == 'red':
                    st.error("🔴 High priority - Implement soon")
                elif priority_color == 'orange':
                    st.warning("🟡 Medium priority - Plan for next sprint")
                else:
                    st.success("🟢 Low priority - Consider for future")
        
        # Model deployment status
        st.markdown("### 🚀 Model Deployment Status")
        
        deployment_status = {
            'Environment': ['Production', 'Staging', 'Development', 'Testing'],
            'Models Deployed': [4, 3, 6, 8],
            'Last Update': ['2024-09-25', '2024-09-26', '2024-09-27', '2024-09-27'],
            'Status': ['Stable', 'Testing', 'Active', 'Active']
        }
        
        deploy_df = pd.DataFrame(deployment_status)
        
        fig_deployment = px.bar(
            deploy_df,
            x='Environment',
            y='Models Deployed',
            title="Model Deployment Across Environments",
            color='Status',
            color_discrete_map={
                'Stable': '#2ecc71',
                'Testing': '#f39c12',
                'Active': '#3498db'
            }
        )
        
        st.plotly_chart(fig_deployment, use_container_width=True)
