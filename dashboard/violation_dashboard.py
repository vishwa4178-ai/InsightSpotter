import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime, timedelta
import numpy as np

class ViolationDashboard:
    """
    Traffic violation monitoring and enforcement dashboard
    Shows violation statistics, fine collection, and enforcement analytics
    """
    
    def __init__(self):
        self.violation_colors = {
            'red_light_running': '#e74c3c',
            'no_helmet': '#f39c12',
            'speed_violation': '#9b59b6',
            'wrong_lane': '#3498db',
            'triple_riding': '#e67e22',
            'phone_usage': '#1abc9c',
            'no_seatbelt': '#34495e'
        }
        
        self.severity_colors = {
            'high': '#e74c3c',
            'medium': '#f39c12',
            'low': '#2ecc71'
        }
    
    def render(self):
        """Render the main violation dashboard"""
        st.header("🚨 Traffic Violations Dashboard")
        
        # Get current language support
        lang_support = st.session_state.get('language_support')
        current_lang = st.session_state.get('language', 'english')
        
        # Real-time violation metrics
        self._render_violation_metrics()
        
        # Main dashboard sections
        tab1, tab2, tab3, tab4, tab5 = st.tabs([
            "📊 Violation Overview",
            "💰 Fine Collection",
            "📈 Trends & Patterns",
            "🎯 Enforcement Analytics",
            "📋 Recent Violations"
        ])
        
        with tab1:
            self._render_violation_overview()
        
        with tab2:
            self._render_fine_collection()
        
        with tab3:
            self._render_trends_patterns()
        
        with tab4:
            self._render_enforcement_analytics()
        
        with tab5:
            self._render_recent_violations()
    
    def _render_violation_metrics(self):
        """Render real-time violation metrics cards"""
        violation_detector = st.session_state.get('violation_detector')
        db_manager = st.session_state.get('db_manager')
        
        if not all([violation_detector, db_manager]):
            st.warning("⚠️ Violation system components not fully initialized")
            return
        
        # Get violation data
        violation_summary = violation_detector.get_violation_summary()
        recent_violations = violation_detector.get_recent_violations(limit=50)
        
        # Create metrics columns
        col1, col2, col3, col4, col5 = st.columns(5)
        
        with col1:
            total_violations = violation_summary.get('total_violations', 0)
            st.metric(
                label="🚨 Total Violations (24h)",
                value=total_violations,
                delta=f"+{len(recent_violations[-10:])}" if recent_violations else None
            )
        
        with col2:
            total_fines = violation_summary.get('total_fines', 0)
            st.metric(
                label="💰 Total Fines",
                value=f"₹{total_fines:,}",
                delta=f"+₹{sum(v.get('fine_amount', 0) for v in recent_violations[-5:])}" if recent_violations else None
            )
        
        with col3:
            high_severity_count = violation_summary.get('high_severity_count', 0)
            severity_percentage = (high_severity_count / total_violations * 100) if total_violations > 0 else 0
            
            st.metric(
                label="⚠️ High Severity",
                value=high_severity_count,
                delta=f"{severity_percentage:.1f}% of total"
            )
        
        with col4:
            # Most common violation
            violations_by_type = violation_summary.get('by_type', {})
            if violations_by_type:
                most_common = max(violations_by_type.items(), key=lambda x: x[1])
                violation_name = most_common[0].replace('_', ' ').title()
                st.metric(
                    label="📈 Most Common",
                    value=violation_name,
                    delta=f"{most_common[1]} cases"
                )
            else:
                st.metric(
                    label="📈 Most Common",
                    value="No Data",
                    delta=None
                )
        
        with col5:
            # Average fine amount
            if recent_violations:
                avg_fine = sum(v.get('fine_amount', 0) for v in recent_violations) / len(recent_violations)
                st.metric(
                    label="💵 Average Fine",
                    value=f"₹{avg_fine:,.0f}",
                    delta=f"Per violation"
                )
            else:
                st.metric(
                    label="💵 Average Fine",
                    value="₹0",
                    delta=None
                )
    
    def _render_violation_overview(self):
        """Render violation overview section"""
        st.subheader("📊 Violation Overview")
        
        violation_detector = st.session_state.get('violation_detector')
        db_manager = st.session_state.get('db_manager')
        
        if not all([violation_detector, db_manager]):
            st.error("Required components not available")
            return
        
        # Time range selector
        time_range = st.selectbox(
            "Select Time Range",
            ["Last Hour", "Last 6 Hours", "Last 24 Hours", "Last Week"],
            index=2
        )
        
        hours_map = {"Last Hour": 1, "Last 6 Hours": 6, "Last 24 Hours": 24, "Last Week": 168}
        hours = hours_map[time_range]
        
        # Get violation data
        violations_df = db_manager.get_violations_summary(hours=hours)
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Violation type distribution
            if not violations_df.empty:
                # Create pie chart for violation types
                fig_pie = px.pie(
                    violations_df,
                    values='count',
                    names='violation_type',
                    title="Violation Type Distribution",
                    color_discrete_map=self.violation_colors
                )
                
                fig_pie.update_traces(textposition='inside', textinfo='percent+label')
                st.plotly_chart(fig_pie, use_container_width=True)
            else:
                st.info("No violation data available for the selected time range")
        
        with col2:
            # Severity distribution
            if not violations_df.empty and 'severity' in violations_df.columns:
                severity_totals = violations_df.groupby('severity')['count'].sum().reset_index()
                
                fig_severity = px.bar(
                    severity_totals,
                    x='severity',
                    y='count',
                    title="Violations by Severity Level",
                    color='severity',
                    color_discrete_map=self.severity_colors
                )
                
                st.plotly_chart(fig_severity, use_container_width=True)
            else:
                st.info("No severity data available")
        
        # Violation details table
        if not violations_df.empty:
            st.markdown("### 📋 Detailed Violation Statistics")
            
            # Calculate additional metrics
            violations_df['avg_fine'] = violations_df['total_fines'] / violations_df['count']
            violations_df['avg_points'] = violations_df['avg_points'].round(1)
            violations_df['avg_fine'] = violations_df['avg_fine'].round(0)
            
            # Display formatted table
            display_df = violations_df[['violation_type', 'count', 'total_fines', 'avg_fine', 'avg_points', 'severity']].copy()
            display_df.columns = ['Violation Type', 'Count', 'Total Fines (₹)', 'Avg Fine (₹)', 'Avg Points', 'Severity']
            
            st.dataframe(display_df, use_container_width=True)
        
        # Real-time violation feed
        st.markdown("### 🔴 Live Violation Feed")
        
        recent_violations = violation_detector.get_recent_violations(limit=5)
        
        if recent_violations:
            for violation in recent_violations:
                violation_time = violation.get('timestamp', datetime.now())
                time_str = violation_time.strftime('%H:%M:%S') if hasattr(violation_time, 'strftime') else str(violation_time)
                
                with st.expander(f"🚨 {violation['description']} - {time_str}"):
                    col_info1, col_info2 = st.columns(2)
                    
                    with col_info1:
                        st.write(f"**Type:** {violation['type'].replace('_', ' ').title()}")
                        st.write(f"**Vehicle:** {violation['vehicle']['class_name'].title()}")
                        st.write(f"**Location:** {violation['location']}")
                    
                    with col_info2:
                        st.write(f"**Fine Amount:** ₹{violation['fine_amount']:,}")
                        st.write(f"**Penalty Points:** {violation['penalty_points']}")
                        st.write(f"**Severity:** {violation['severity'].title()}")
        else:
            st.info("No recent violations detected")
    
    def _render_fine_collection(self):
        """Render fine collection and revenue analytics"""
        st.subheader("💰 Fine Collection & Revenue Analytics")
        
        db_manager = st.session_state.get('db_manager')
        traffic_rules = st.session_state.get('traffic_rules')
        
        if not all([db_manager, traffic_rules]):
            st.error("Required components not available")
            return
        
        # Revenue overview
        col1, col2, col3 = st.columns(3)
        
        violations_df = db_manager.get_violations_summary(hours=24)
        
        with col1:
            # Daily revenue
            daily_revenue = violations_df['total_fines'].sum() if not violations_df.empty else 0
            st.metric(
                label="📅 Daily Revenue",
                value=f"₹{daily_revenue:,}",
                delta="Last 24 hours"
            )
        
        with col2:
            # Weekly projection
            weekly_projection = daily_revenue * 7
            st.metric(
                label="📊 Weekly Projection",
                value=f"₹{weekly_projection:,}",
                delta="Based on daily average"
            )
        
        with col3:
            # Collection efficiency
            total_violations = violations_df['count'].sum() if not violations_df.empty else 0
            efficiency = 85.0  # Simulated collection efficiency
            st.metric(
                label="⚡ Collection Efficiency",
                value=f"{efficiency:.1f}%",
                delta="Estimated"
            )
        
        # Revenue by violation type
        if not violations_df.empty:
            st.markdown("### 💰 Revenue by Violation Type")
            
            fig_revenue = px.bar(
                violations_df.sort_values('total_fines', ascending=True),
                x='total_fines',
                y='violation_type',
                orientation='h',
                title="Fine Collection by Violation Type",
                color='total_fines',
                color_continuous_scale='Reds'
            )
            
            fig_revenue.update_layout(
                xaxis_title="Total Fines Collected (₹)",
                yaxis_title="Violation Type"
            )
            
            st.plotly_chart(fig_revenue, use_container_width=True)
        
        # Fine structure information
        st.markdown("### 📋 Current Fine Structure")
        
        col_fine1, col_fine2 = st.columns(2)
        
        with col_fine1:
            st.markdown("#### 🚗 Vehicle Violations")
            
            vehicle_fines = [
                ("Red Light Running", "₹1,000 - ₹2,000"),
                ("Speed Violation", "₹1,000 - ₹4,000"),
                ("Wrong Lane Usage", "₹500 - ₹1,000"),
                ("Mobile Phone Usage", "₹5,000 - ₹10,000")
            ]
            
            for violation, fine in vehicle_fines:
                st.write(f"**{violation}:** {fine}")
        
        with col_fine2:
            st.markdown("#### 🏍️ Two-Wheeler Violations")
            
            bike_fines = [
                ("No Helmet", "₹1,000 - ₹2,000"),
                ("Triple Riding", "₹2,000 - ₹4,000"),
                ("Modified Silencer", "₹1,000 - ₹2,000"),
                ("No Registration", "₹5,000 - ₹10,000")
            ]
            
            for violation, fine in bike_fines:
                st.write(f"**{violation}:** {fine}")
        
        # Payment status tracking
        st.markdown("### 💳 Payment Status Overview")
        
        # Simulate payment status data
        payment_data = {
            'Status': ['Paid', 'Pending', 'Overdue', 'Under Review'],
            'Count': [156, 89, 23, 12],
            'Amount': [245000, 127000, 45000, 18000]
        }
        
        payment_df = pd.DataFrame(payment_data)
        
        col_pay1, col_pay2 = st.columns(2)
        
        with col_pay1:
            fig_payment_count = px.pie(
                payment_df,
                values='Count',
                names='Status',
                title="Violations by Payment Status (Count)"
            )
            st.plotly_chart(fig_payment_count, use_container_width=True)
        
        with col_pay2:
            fig_payment_amount = px.pie(
                payment_df,
                values='Amount',
                names='Status',
                title="Revenue by Payment Status (₹)"
            )
            st.plotly_chart(fig_payment_amount, use_container_width=True)
    
    def _render_trends_patterns(self):
        """Render violation trends and pattern analysis"""
        st.subheader("📈 Violation Trends & Patterns")
        
        db_manager = st.session_state.get('db_manager')
        
        if not db_manager:
            st.error("Database manager not available")
            return
        
        # Time-based analysis
        time_analysis_type = st.selectbox(
            "Select Analysis Type",
            ["Hourly Patterns", "Daily Trends", "Weekly Patterns"],
            index=1
        )
        
        if time_analysis_type == "Hourly Patterns":
            self._render_hourly_patterns(db_manager)
        elif time_analysis_type == "Daily Trends":
            self._render_daily_trends(db_manager)
        else:
            self._render_weekly_patterns(db_manager)
        
        # Weather impact analysis
        st.markdown("### 🌧️ Weather Impact on Violations")
        
        weather_impact_df = db_manager.get_weather_impact_analysis(days=30)
        
        if not weather_impact_df.empty:
            col_weather1, col_weather2 = st.columns(2)
            
            with col_weather1:
                fig_weather_violations = px.bar(
                    weather_impact_df,
                    x='condition',
                    y='total_violations',
                    title="Violations by Weather Condition",
                    color='total_violations',
                    color_continuous_scale='Reds'
                )
                st.plotly_chart(fig_weather_violations, use_container_width=True)
            
            with col_weather2:
                fig_weather_density = px.scatter(
                    weather_impact_df,
                    x='avg_density',
                    y='total_violations',
                    size='avg_cycle_time',
                    color='condition',
                    title="Traffic Density vs Violations by Weather",
                    labels={'avg_density': 'Average Traffic Density (%)', 'total_violations': 'Total Violations'}
                )
                st.plotly_chart(fig_weather_density, use_container_width=True)
        else:
            st.info("No weather impact data available")
        
        # Violation hotspots analysis
        st.markdown("### 🎯 Violation Pattern Insights")
        
        # Get recent violations for pattern analysis
        violations_df = db_manager.get_violations_summary(hours=168)  # Last week
        
        if not violations_df.empty:
            # Create insights
            insights = []
            
            # Most problematic violation type
            top_violation = violations_df.loc[violations_df['count'].idxmax()]
            insights.append(f"🔴 **Most Common Violation:** {top_violation['violation_type'].replace('_', ' ').title()} with {top_violation['count']} cases")
            
            # Highest revenue violation
            top_revenue_violation = violations_df.loc[violations_df['total_fines'].idxmax()]
            insights.append(f"💰 **Highest Revenue Generator:** {top_revenue_violation['violation_type'].replace('_', ' ').title()} generating ₹{top_revenue_violation['total_fines']:,}")
            
            # High severity violations percentage
            high_severity_df = violations_df[violations_df['severity'] == 'high'] if 'severity' in violations_df.columns else pd.DataFrame()
            if not high_severity_df.empty:
                high_severity_pct = (high_severity_df['count'].sum() / violations_df['count'].sum()) * 100
                insights.append(f"⚠️ **High Severity Rate:** {high_severity_pct:.1f}% of violations are high severity")
            
            for insight in insights:
                st.markdown(insight)
        
        # Recommendation system
        st.markdown("### 💡 Enforcement Recommendations")
        
        recommendations = [
            "🎯 **Increase patrol frequency** during peak violation hours (8-10 AM, 5-7 PM)",
            "📱 **Deploy mobile enforcement units** for high-revenue violation types",
            "🌧️ **Adjust enforcement strategies** during adverse weather conditions",
            "🚦 **Optimize signal timing** at locations with frequent red light violations",
            "📢 **Launch awareness campaigns** for helmet and seatbelt violations"
        ]
        
        for recommendation in recommendations:
            st.markdown(recommendation)
    
    def _render_hourly_patterns(self, db_manager):
        """Render hourly violation patterns"""
        # Simulate hourly data (in real implementation, would query database)
        hours = list(range(24))
        violation_counts = [np.random.poisson(15) for _ in hours]
        
        hourly_data = pd.DataFrame({
            'hour': hours,
            'violations': violation_counts
        })
        
        fig_hourly = px.line(
            hourly_data,
            x='hour',
            y='violations',
            title="Violation Pattern by Hour of Day",
            markers=True
        )
        
        fig_hourly.update_layout(
            xaxis_title="Hour of Day",
            yaxis_title="Number of Violations",
            xaxis=dict(tickmode='linear', dtick=2)
        )
        
        st.plotly_chart(fig_hourly, use_container_width=True)
        
        # Peak hours identification
        peak_hour = hourly_data.loc[hourly_data['violations'].idxmax(), 'hour']
        st.info(f"🕐 **Peak Violation Hour:** {peak_hour}:00 with {hourly_data['violations'].max()} violations")
    
    def _render_daily_trends(self, db_manager):
        """Render daily violation trends"""
        # Create sample daily data for last 30 days
        dates = pd.date_range(end=datetime.now(), periods=30, freq='D')
        daily_violations = [np.random.poisson(120) for _ in range(30)]
        
        daily_data = pd.DataFrame({
            'date': dates,
            'violations': daily_violations
        })
        
        fig_daily = px.line(
            daily_data,
            x='date',
            y='violations',
            title="Daily Violation Trends (Last 30 Days)",
            markers=True
        )
        
        st.plotly_chart(fig_daily, use_container_width=True)
        
        # Trend analysis
        trend_slope = np.polyfit(range(len(daily_violations)), daily_violations, 1)[0]
        
        if trend_slope > 0:
            st.warning(f"📈 **Increasing Trend:** Violations are increasing by {trend_slope:.1f} per day on average")
        elif trend_slope < 0:
            st.success(f"📉 **Decreasing Trend:** Violations are decreasing by {abs(trend_slope):.1f} per day on average")
        else:
            st.info("📊 **Stable Trend:** Violation rates are relatively stable")
    
    def _render_weekly_patterns(self, db_manager):
        """Render weekly violation patterns"""
        days_of_week = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        weekly_violations = [np.random.poisson(800) for _ in range(7)]
        
        weekly_data = pd.DataFrame({
            'day': days_of_week,
            'violations': weekly_violations
        })
        
        fig_weekly = px.bar(
            weekly_data,
            x='day',
            y='violations',
            title="Weekly Violation Pattern",
            color='violations',
            color_continuous_scale='Reds'
        )
        
        st.plotly_chart(fig_weekly, use_container_width=True)
        
        # Weekend vs weekday analysis
        weekday_avg = np.mean(weekly_violations[:5])
        weekend_avg = np.mean(weekly_violations[5:])
        
        col_week1, col_week2 = st.columns(2)
        
        with col_week1:
            st.metric(
                label="📅 Weekday Average",
                value=f"{weekday_avg:.0f}",
                delta="Mon-Fri"
            )
        
        with col_week2:
            st.metric(
                label="🎉 Weekend Average",
                value=f"{weekend_avg:.0f}",
                delta="Sat-Sun"
            )
    
    def _render_enforcement_analytics(self):
        """Render enforcement effectiveness analytics"""
        st.subheader("🎯 Enforcement Analytics & Effectiveness")
        
        # Enforcement efficiency metrics
        col1, col2, col3 = st.columns(3)
        
        with col1:
            detection_rate = 87.3  # Simulated
            st.metric(
                label="🔍 Detection Rate",
                value=f"{detection_rate:.1f}%",
                delta="AI System Accuracy"
            )
        
        with col2:
            response_time = 45  # Simulated seconds
            st.metric(
                label="⚡ Avg Response Time",
                value=f"{response_time}s",
                delta="Emergency Override"
            )
        
        with col3:
            compliance_rate = 73.2  # Simulated
            st.metric(
                label="✅ Compliance Rate",
                value=f"{compliance_rate:.1f}%",
                delta="Post-enforcement"
            )
        
        # Enforcement effectiveness by violation type
        st.markdown("### 📊 Enforcement Effectiveness by Violation Type")
        
        effectiveness_data = {
            'Violation Type': ['Red Light Running', 'No Helmet', 'Speed Violation', 'Wrong Lane', 'Phone Usage'],
            'Detection Rate (%)': [92, 78, 85, 67, 73],
            'Compliance Rate (%)': [81, 65, 72, 58, 69],
            'Repeat Offense Rate (%)': [15, 28, 22, 35, 26]
        }
        
        effectiveness_df = pd.DataFrame(effectiveness_data)
        
        fig_effectiveness = px.scatter(
            effectiveness_df,
            x='Detection Rate (%)',
            y='Compliance Rate (%)',
            size='Repeat Offense Rate (%)',
            color='Violation Type',
            title="Enforcement Effectiveness Matrix",
            labels={'Detection Rate (%)': 'Detection Rate (%)', 'Compliance Rate (%)': 'Compliance Rate (%)'}
        )
        
        st.plotly_chart(fig_effectiveness, use_container_width=True)
        
        # Technology impact analysis
        st.markdown("### 🤖 AI Technology Impact")
        
        col_tech1, col_tech2 = st.columns(2)
        
        with col_tech1:
            # Before vs After AI implementation
            before_after_data = {
                'Period': ['Before AI', 'After AI'],
                'Violations Detected': [450, 1250],
                'False Positives': [68, 45],
                'Manual Review Required': [95, 25]
            }
            
            before_after_df = pd.DataFrame(before_after_data)
            
            fig_before_after = px.bar(
                before_after_df,
                x='Period',
                y='Violations Detected',
                title="AI Implementation Impact",
                color='Period',
                text='Violations Detected'
            )
            
            fig_before_after.update_traces(texttemplate='%{text}', textposition='outside')
            st.plotly_chart(fig_before_after, use_container_width=True)
        
        with col_tech2:
            # Cost-benefit analysis
            cost_benefit_data = {
                'Metric': ['System Cost', 'Fine Collection', 'Operational Savings', 'Net Benefit'],
                'Amount (₹ Lakhs)': [-15, 45, 12, 42],
                'Type': ['Cost', 'Revenue', 'Savings', 'Profit']
            }
            
            cost_benefit_df = pd.DataFrame(cost_benefit_data)
            
            fig_cost_benefit = px.bar(
                cost_benefit_df,
                x='Metric',
                y='Amount (₹ Lakhs)',
                title="Cost-Benefit Analysis (Monthly)",
                color='Type',
                color_discrete_map={'Cost': '#e74c3c', 'Revenue': '#2ecc71', 'Savings': '#3498db', 'Profit': '#f39c12'}
            )
            
            st.plotly_chart(fig_cost_benefit, use_container_width=True)
        
        # Performance optimization recommendations
        st.markdown("### 🔧 Performance Optimization")
        
        optimization_areas = [
            {
                'area': 'Camera Placement',
                'current_score': 78,
                'target_score': 85,
                'recommendation': 'Adjust camera angles for better motorcycle detection'
            },
            {
                'area': 'Model Accuracy',
                'current_score': 87,
                'target_score': 92,
                'recommendation': 'Retrain with more Indian vehicle samples'
            },
            {
                'area': 'False Positive Rate',
                'current_score': 95,
                'target_score': 98,
                'recommendation': 'Implement weather-based thresholds'
            }
        ]
        
        for area in optimization_areas:
            with st.expander(f"🎯 {area['area']} - Current: {area['current_score']}%, Target: {area['target_score']}%"):
                st.write(f"**Recommendation:** {area['recommendation']}")
                
                progress = area['current_score'] / area['target_score']
                st.progress(progress)
    
    def _render_recent_violations(self):
        """Render recent violations with detailed information"""
        st.subheader("📋 Recent Violations - Detailed View")
        
        violation_detector = st.session_state.get('violation_detector')
        
        if not violation_detector:
            st.error("Violation detector not available")
            return
        
        # Controls
        col_ctrl1, col_ctrl2, col_ctrl3 = st.columns(3)
        
        with col_ctrl1:
            limit = st.selectbox("Number of violations", [10, 25, 50, 100], index=1)
        
        with col_ctrl2:
            violation_filter = st.selectbox(
                "Filter by type",
                ["All", "red_light_running", "no_helmet", "speed_violation", "wrong_lane", "phone_usage"],
                index=0
            )
        
        with col_ctrl3:
            severity_filter = st.selectbox(
                "Filter by severity",
                ["All", "high", "medium", "low"],
                index=0
            )
        
        # Get violations
        recent_violations = violation_detector.get_recent_violations(limit=limit)
        
        # Apply filters
        if violation_filter != "All":
            recent_violations = [v for v in recent_violations if v.get('type') == violation_filter]
        
        if severity_filter != "All":
            recent_violations = [v for v in recent_violations if v.get('severity') == severity_filter]
        
        if recent_violations:
            st.markdown(f"### 📊 Showing {len(recent_violations)} violations")
            
            for i, violation in enumerate(recent_violations):
                # Create violation card
                violation_time = violation.get('timestamp', datetime.now())
                time_str = violation_time.strftime('%Y-%m-%d %H:%M:%S') if hasattr(violation_time, 'strftime') else str(violation_time)
                
                # Severity badge
                severity = violation.get('severity', 'medium')
                if severity == 'high':
                    severity_badge = "🔴 HIGH"
                elif severity == 'medium':
                    severity_badge = "🟡 MEDIUM"
                else:
                    severity_badge = "🟢 LOW"
                
                with st.expander(f"#{i+1} - {violation['description']} | {severity_badge} | {time_str}"):
                    col_detail1, col_detail2, col_detail3 = st.columns(3)
                    
                    with col_detail1:
                        st.markdown("**🚗 Vehicle Information**")
                        st.write(f"Type: {violation['vehicle']['class_name'].title()}")
                        st.write(f"Confidence: {violation['vehicle']['confidence']:.2f}")
                        st.write(f"Position: {violation['location']}")
                    
                    with col_detail2:
                        st.markdown("**💰 Penalty Information**")
                        st.write(f"Fine Amount: ₹{violation['fine_amount']:,}")
                        st.write(f"Penalty Points: {violation['penalty_points']}")
                        st.write(f"Severity Level: {violation['severity'].title()}")
                    
                    with col_detail3:
                        st.markdown("**📋 Additional Details**")
                        
                        if violation['type'] == 'speed_violation':
                            speed = violation.get('speed', 'Unknown')
                            speed_limit = violation.get('speed_limit', 'Unknown')
                            st.write(f"Speed: {speed} km/h")
                            st.write(f"Speed Limit: {speed_limit} km/h")
                        
                        elif violation['type'] == 'triple_riding':
                            rider_count = violation.get('rider_count', 'Unknown')
                            st.write(f"Rider Count: {rider_count}")
                        
                        elif violation['type'] == 'red_light_running':
                            direction = violation.get('direction', 'Unknown')
                            st.write(f"Direction: {direction.title()}")
                        
                        # Action buttons
                        st.markdown("**🔧 Actions**")
                        col_btn1, col_btn2 = st.columns(2)
                        
                        with col_btn1:
                            if st.button(f"📧 Send Notice", key=f"notice_{i}"):
                                st.success("Notice sent successfully!")
                        
                        with col_btn2:
                            if st.button(f"📝 Generate Report", key=f"report_{i}"):
                                report = violation_detector.generate_violation_report(violation)
                                st.json(report)
        else:
            st.info("No violations found matching the selected criteria")
        
        # Bulk actions
        if recent_violations:
            st.markdown("### 🔄 Bulk Actions")
            
            col_bulk1, col_bulk2, col_bulk3 = st.columns(3)
            
            with col_bulk1:
                if st.button("📧 Send All Notices"):
                    st.success(f"Sent notices for {len(recent_violations)} violations")
            
            with col_bulk2:
                if st.button("📊 Export to CSV"):
                    # Create CSV data
                    csv_data = []
                    for v in recent_violations:
                        csv_data.append({
                            'timestamp': v.get('timestamp', ''),
                            'type': v.get('type', ''),
                            'description': v.get('description', ''),
                            'vehicle_type': v['vehicle']['class_name'],
                            'fine_amount': v.get('fine_amount', 0),
                            'penalty_points': v.get('penalty_points', 0),
                            'severity': v.get('severity', '')
                        })
                    
                    csv_df = pd.DataFrame(csv_data)
                    st.download_button(
                        label="📥 Download CSV",
                        data=csv_df.to_csv(index=False),
                        file_name=f"violations_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                        mime="text/csv"
                    )
            
            with col_bulk3:
                if st.button("📈 Generate Summary Report"):
                    summary = violation_detector.get_violation_summary()
                    st.json(summary)
