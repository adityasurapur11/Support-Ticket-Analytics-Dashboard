import streamlit as st
import pandas as pd
import sqlite3
import plotly.express as px
import plotly.graph_objects as go
import os

st.set_page_config(page_title="Support Ticket Analytics", page_icon="📊", layout="wide")

# Custom CSS for better aesthetics
st.markdown("""
<style>
    .metric-card {
        background-color: #262730;
        border-radius: 10px;
        padding: 20px;
        text-align: center;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    .metric-value {
        font-size: 2rem;
        font-weight: bold;
        color: #4facf7;
    }
    .metric-label {
        font-size: 1rem;
        color: #a0aab2;
    }
</style>
""", unsafe_allow_html=True)

# Database connection
@st.cache_resource
def get_connection():
    db_path = os.path.join('data', 'tickets.db')
    return sqlite3.connect(db_path, check_same_thread=False)

conn = get_connection()

# Load data with caching
@st.cache_data(ttl=600)
def load_data(query, params=()):
    return pd.read_sql_query(query, conn, params=params)

# --- Sidebar Filters ---
st.sidebar.title("Dashboard Filters")

# Fetch unique departments and priorities for filters
depts_df = load_data("SELECT DISTINCT department FROM tickets WHERE department IS NOT NULL")
priorities_df = load_data("SELECT DISTINCT priority FROM tickets WHERE priority IS NOT NULL")

departments = depts_df['department'].tolist()
priorities = priorities_df['priority'].tolist()

selected_depts = st.sidebar.multiselect("Select Departments", options=departments, default=departments)
selected_priorities = st.sidebar.multiselect("Select Priorities", options=priorities, default=priorities)

# Date filter
min_max_date = load_data("SELECT MIN(created_date) as min_date, MAX(created_date) as max_date FROM tickets")
start_date_db = pd.to_datetime(min_max_date['min_date'][0]).date()
end_date_db = pd.to_datetime(min_max_date['max_date'][0]).date()

date_range = st.sidebar.date_input("Select Date Range", [start_date_db, end_date_db], min_value=start_date_db, max_value=end_date_db)

if len(date_range) == 2:
    start_date, end_date = date_range
else:
    start_date, end_date = start_date_db, end_date_db

# Construct dynamic WHERE clause based on filters
where_clauses = ["1=1"]
params = []

if selected_depts:
    placeholders = ','.join('?' for _ in selected_depts)
    where_clauses.append(f"department IN ({placeholders})")
    params.extend(selected_depts)
else:
    where_clauses.append("1=0") # No data if nothing selected

if selected_priorities:
    placeholders = ','.join('?' for _ in selected_priorities)
    where_clauses.append(f"priority IN ({placeholders})")
    params.extend(selected_priorities)
else:
    where_clauses.append("1=0")

where_clauses.append("created_date >= ? AND created_date <= ?")
params.extend([str(start_date), str(end_date)])

where_sql = " AND ".join(where_clauses)

# --- Dashboard Header ---
st.title("📊 Support Ticket Analytics Dashboard")
st.markdown("Monitor support ticket volume, identify escalation bottlenecks, and track team performance.")

# --- KPIs ---
st.markdown("### Key Performance Indicators")
col1, col2, col3, col4 = st.columns(4)

# 1. Total Volume
total_volume_query = f"SELECT COUNT(*) as total FROM tickets WHERE {where_sql}"
total_volume_df = load_data(total_volume_query, params)
total_tickets = total_volume_df['total'][0]

# 2. Avg Resolution Time (only closed tickets)
avg_res_time_query = f"SELECT AVG(resolution_time_hours) as avg_time FROM tickets WHERE status = 'Closed' AND {where_sql}"
avg_res_time_df = load_data(avg_res_time_query, params)
avg_res_time = avg_res_time_df['avg_time'][0]
avg_res_time_str = f"{avg_res_time:.1f} hrs" if pd.notnull(avg_res_time) else "N/A"

# 3. Escalation Rate
escalation_query = f"SELECT SUM(CASE WHEN escalation_level != 'Level 1' THEN 1 ELSE 0 END) as escalated, COUNT(*) as total FROM tickets WHERE {where_sql}"
escalation_df = load_data(escalation_query, params)
escalation_rate = (escalation_df['escalated'][0] / escalation_df['total'][0]) * 100 if escalation_df['total'][0] > 0 else 0
escalation_rate_str = f"{escalation_rate:.1f}%"

# 4. Open Tickets
open_tickets_query = f"SELECT COUNT(*) as open_t FROM tickets WHERE status != 'Closed' AND {where_sql}"
open_tickets_df = load_data(open_tickets_query, params)
open_tickets = open_tickets_df['open_t'][0]

with col1:
    st.markdown(f'<div class="metric-card"><div class="metric-value">{total_tickets:,}</div><div class="metric-label">Total Tickets</div></div>', unsafe_allow_html=True)
with col2:
    st.markdown(f'<div class="metric-card"><div class="metric-value">{avg_res_time_str}</div><div class="metric-label">Avg Resolution Time</div></div>', unsafe_allow_html=True)
with col3:
    st.markdown(f'<div class="metric-card"><div class="metric-value">{escalation_rate_str}</div><div class="metric-label">Escalation Rate</div></div>', unsafe_allow_html=True)
with col4:
    st.markdown(f'<div class="metric-card"><div class="metric-value">{open_tickets:,}</div><div class="metric-label">Open Tickets</div></div>', unsafe_allow_html=True)

st.markdown("---")

# --- Visualizations ---
row1_col1, row1_col2 = st.columns(2)

# Module 1: Time-Series Volume
with row1_col1:
    st.markdown("### 📈 Ticket Volume Over Time (Peak Months)")
    vol_query = f"""
    SELECT created_year || '-' || printf('%02d', created_month) as month, COUNT(*) as volume
    FROM tickets
    WHERE {where_sql}
    GROUP BY created_year, created_month
    ORDER BY created_year, created_month
    """
    vol_df = load_data(vol_query, params)
    if not vol_df.empty:
        fig1 = px.line(vol_df, x='month', y='volume', markers=True, template="plotly_dark",
                       color_discrete_sequence=['#4facf7'])
        fig1.update_layout(xaxis_title="Month", yaxis_title="Ticket Volume")
        st.plotly_chart(fig1, use_container_width=True)
    else:
        st.info("No data available for the selected filters.")

# Module 2: Escalation Bottlenecks (Resolution Time by Level)
with row1_col2:
    st.markdown("### ⏳ Escalation Bottlenecks (Avg Time)")
    bottleneck_query = f"""
    SELECT escalation_level, department, AVG(resolution_time_hours) as avg_time
    FROM tickets
    WHERE status = 'Closed' AND {where_sql}
    GROUP BY escalation_level, department
    """
    bottleneck_df = load_data(bottleneck_query, params)
    if not bottleneck_df.empty:
        fig2 = px.bar(bottleneck_df, x='escalation_level', y='avg_time', color='department',
                      barmode='group', template="plotly_dark",
                      labels={'avg_time': 'Avg Resolution Time (Hours)', 'escalation_level': 'Escalation Level'})
        st.plotly_chart(fig2, use_container_width=True)
    else:
        st.info("No data available for the selected filters.")

row2_col1, row2_col2 = st.columns(2)

# Module 3: Category Breakdown
with row2_col1:
    st.markdown("### 🏷️ Ticket Volume by Category")
    cat_query = f"""
    SELECT category, COUNT(*) as count
    FROM tickets
    WHERE {where_sql}
    GROUP BY category
    ORDER BY count DESC
    LIMIT 10
    """
    cat_df = load_data(cat_query, params)
    if not cat_df.empty:
        fig3 = px.pie(cat_df, names='category', values='count', hole=0.4, template="plotly_dark",
                      color_discrete_sequence=px.colors.sequential.Tealgrn)
        st.plotly_chart(fig3, use_container_width=True)
    else:
        st.info("No data available for the selected filters.")

# Module 4: Resolution Time Distribution
with row2_col2:
    st.markdown("### 📊 Resolution Time Distribution")
    dist_query = f"""
    SELECT resolution_time_hours
    FROM tickets
    WHERE status = 'Closed' AND resolution_time_hours <= 200 AND {where_sql}
    LIMIT 5000
    """ # Limiting to 5000 rows for rendering speed in distplot, and filtering out extreme outliers > 200h
    dist_df = load_data(dist_query, params)
    if not dist_df.empty:
        fig4 = px.histogram(dist_df, x="resolution_time_hours", nbins=40, template="plotly_dark",
                            color_discrete_sequence=['#ff9f43'])
        fig4.update_layout(xaxis_title="Resolution Time (Hours)", yaxis_title="Frequency")
        st.plotly_chart(fig4, use_container_width=True)
    else:
        st.info("No data available for the selected filters.")

st.markdown("---")

# Module 5 & 6: Department Workload and Priority
st.markdown("### 🏢 Department Workload & Priority Breakdown")
row3_col1, row3_col2 = st.columns(2)

with row3_col1:
    workload_query = f"""
    SELECT department, status, COUNT(*) as count
    FROM tickets
    WHERE {where_sql}
    GROUP BY department, status
    """
    workload_df = load_data(workload_query, params)
    if not workload_df.empty:
        fig5 = px.bar(workload_df, x='department', y='count', color='status',
                      template="plotly_dark", barmode='stack',
                      color_discrete_map={'Closed': '#28c76f', 'Open': '#ea5455', 'In Progress': '#ff9f43', 'Waiting on Customer': '#7367f0'})
        st.plotly_chart(fig5, use_container_width=True)

with row3_col2:
    priority_query = f"""
    SELECT department, priority, COUNT(*) as count
    FROM tickets
    WHERE {where_sql}
    GROUP BY department, priority
    """
    priority_df = load_data(priority_query, params)
    if not priority_df.empty:
        # Sort priorities logically
        priority_order = ['Low', 'Medium', 'High', 'Critical']
        priority_df['priority'] = pd.Categorical(priority_df['priority'], categories=priority_order, ordered=True)
        priority_df = priority_df.sort_values(['department', 'priority'])
        
        fig6 = px.bar(priority_df, x='department', y='count', color='priority',
                      template="plotly_dark", barmode='group',
                      color_discrete_map={'Low': '#28c76f', 'Medium': '#ff9f43', 'High': '#ea5455', 'Critical': '#d63031'})
        st.plotly_chart(fig6, use_container_width=True)
