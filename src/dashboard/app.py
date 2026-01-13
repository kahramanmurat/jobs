import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta

from data_queries import DataQueries
from visualizations import (
    plot_hiring_trends,
    plot_top_skills,
    plot_salary_distribution,
    plot_top_companies,
    plot_location_distribution,
    plot_seniority_distribution
)


# Page configuration
st.set_page_config(
    page_title="Job Market Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        text-align: center;
        padding: 1rem 0;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    </style>
""", unsafe_allow_html=True)


@st.cache_resource
def get_data_queries():
    """Initialize data queries (cached)"""
    return DataQueries()


def main():
    """Main dashboard application"""

    # Header
    st.markdown('<h1 class="main-header">Job Market Analytics Platform</h1>', unsafe_allow_html=True)
    st.markdown("---")

    # Initialize data queries
    try:
        queries = get_data_queries()
    except Exception as e:
        st.error(f"Failed to connect to database: {e}")
        st.stop()

    # Sidebar filters
    st.sidebar.header("Filters")

    # Date range
    days_back = st.sidebar.slider(
        "Days to look back",
        min_value=7,
        max_value=90,
        value=30,
        step=7
    )

    # Get filter options
    categories = queries.get_categories()
    companies = queries.get_top_companies(limit=50)
    locations = queries.get_locations()

    # Category filter
    selected_categories = st.sidebar.multiselect(
        "Job Categories",
        options=categories,
        default=[]
    )

    # Company filter
    selected_companies = st.sidebar.multiselect(
        "Companies",
        options=companies,
        default=[]
    )

    # Location filter
    selected_locations = st.sidebar.multiselect(
        "Locations",
        options=locations,
        default=[]
    )

    # Remote jobs filter
    show_remote_only = st.sidebar.checkbox("Remote jobs only", value=False)

    # Salary filter
    salary_range = st.sidebar.slider(
        "Minimum Salary (thousands)",
        min_value=0,
        max_value=300,
        value=0,
        step=10
    )

    # Apply filters
    filters = {
        'days_back': days_back,
        'categories': selected_categories if selected_categories else None,
        'companies': selected_companies if selected_companies else None,
        'locations': selected_locations if selected_locations else None,
        'remote_only': show_remote_only,
        'min_salary': salary_range * 1000 if salary_range > 0 else None
    }

    # ========== OVERVIEW METRICS ==========
    st.header("Overview Metrics")

    metrics = queries.get_overview_metrics(filters)

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            label="Total Jobs",
            value=f"{metrics.get('total_jobs', 0):,}"
        )

    with col2:
        avg_salary = metrics.get('avg_salary', 0)
        st.metric(
            label="Average Salary",
            value=f"${avg_salary:,.0f}" if avg_salary else "N/A"
        )

    with col3:
        st.metric(
            label="Companies Hiring",
            value=f"{metrics.get('unique_companies', 0):,}"
        )

    with col4:
        remote_pct = metrics.get('remote_percentage', 0)
        st.metric(
            label="Remote Jobs",
            value=f"{remote_pct:.1f}%"
        )

    st.markdown("---")

    # ========== HIRING TRENDS ==========
    st.header("Hiring Trends")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Job Postings Over Time")
        trend_data = queries.get_hiring_trends(filters)
        if not trend_data.empty:
            fig = plot_hiring_trends(trend_data)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No trend data available")

    with col2:
        st.subheader("Jobs by Seniority Level")
        seniority_data = queries.get_seniority_distribution(filters)
        if not seniority_data.empty:
            fig = plot_seniority_distribution(seniority_data)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No seniority data available")

    st.markdown("---")

    # ========== SKILLS ANALYSIS ==========
    st.header("In-Demand Skills")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Top 20 Skills")
        top_skills = queries.get_top_skills(filters, limit=20)
        if not top_skills.empty:
            fig = plot_top_skills(top_skills)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No skills data available")

    with col2:
        st.subheader("Skills by Average Salary")
        skills_salary = queries.get_skills_by_salary(filters, limit=15)
        if not skills_salary.empty:
            fig = px.bar(
                skills_salary,
                x='avg_salary',
                y='skill_name',
                orientation='h',
                title='Top Paying Skills',
                labels={'avg_salary': 'Average Salary', 'skill_name': 'Skill'}
            )
            fig.update_layout(yaxis={'categoryorder': 'total ascending'})
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No salary data for skills")

    st.markdown("---")

    # ========== SALARY INSIGHTS ==========
    st.header("Salary Insights")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Salary Distribution")
        salary_data = queries.get_salary_distribution(filters)
        if not salary_data.empty:
            fig = plot_salary_distribution(salary_data)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No salary data available")

    with col2:
        st.subheader("Average Salary by Category")
        category_salary = queries.get_salary_by_category(filters)
        if not category_salary.empty:
            fig = px.bar(
                category_salary.head(10),
                x='avg_salary',
                y='category',
                orientation='h',
                title='Salary by Job Category',
                labels={'avg_salary': 'Average Salary', 'category': 'Category'}
            )
            fig.update_layout(yaxis={'categoryorder': 'total ascending'})
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No category salary data available")

    st.markdown("---")

    # ========== COMPANIES & LOCATIONS ==========
    st.header("Companies & Locations")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Top Hiring Companies")
        top_companies_data = queries.get_top_hiring_companies(filters, limit=15)
        if not top_companies_data.empty:
            fig = plot_top_companies(top_companies_data)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No company data available")

    with col2:
        st.subheader("Jobs by Location")
        location_data = queries.get_location_distribution(filters, limit=15)
        if not location_data.empty:
            fig = plot_location_distribution(location_data)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No location data available")

    st.markdown("---")

    # ========== DETAILED DATA TABLE ==========
    st.header("Job Listings")

    col1, col2 = st.columns([3, 1])

    with col1:
        # Search functionality
        search_query = st.text_input("Search jobs by title or company")
        if search_query:
            filters['search_query'] = search_query

    with col2:
        # Sort order selector
        sort_option = st.selectbox(
            "Sort by",
            ["Salary (High to Low)", "Salary (Low to High)", "Date (Newest First)", "Date (Oldest First)"]
        )

    jobs_data = queries.get_jobs_detail(filters, limit=100)

    if not jobs_data.empty:
        # Apply sorting based on selection
        if sort_option == "Salary (High to Low)":
            jobs_data = jobs_data.sort_values('salary_avg', ascending=False, na_position='last')
        elif sort_option == "Salary (Low to High)":
            jobs_data = jobs_data.sort_values('salary_avg', ascending=True, na_position='last')
        elif sort_option == "Date (Newest First)":
            jobs_data = jobs_data.sort_values('created_at', ascending=False, na_position='last')
        elif sort_option == "Date (Oldest First)":
            jobs_data = jobs_data.sort_values('created_at', ascending=True, na_position='last')

        # Format the data for display
        display_df = jobs_data[[
            'title', 'company', 'location', 'salary_avg',
            'seniority_level', 'created_at'
        ]].copy()

        display_df['salary_avg'] = display_df['salary_avg'].apply(
            lambda x: f"${x:,.0f}" if pd.notna(x) else "N/A"
        )
        display_df['created_at'] = pd.to_datetime(display_df['created_at']).dt.strftime('%Y-%m-%d')

        display_df.columns = ['Title', 'Company', 'Location', 'Salary', 'Level', 'Posted']

        st.dataframe(
            display_df,
            use_container_width=True,
            height=400
        )

        # Download button
        csv = jobs_data.to_csv(index=False)
        st.download_button(
            label="Download data as CSV",
            data=csv,
            file_name=f"jobs_{datetime.now().strftime('%Y%m%d')}.csv",
            mime="text/csv"
        )
    else:
        st.info("No jobs found matching the filters")

    # Footer
    st.markdown("---")
    st.markdown(
        "<div style='text-align: center; color: #666;'>"
        "Job Market Analytics Platform | Data updated daily | "
        f"Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M')}"
        "</div>",
        unsafe_allow_html=True
    )


if __name__ == "__main__":
    main()
