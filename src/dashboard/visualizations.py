import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


def plot_hiring_trends(df: pd.DataFrame) -> go.Figure:
    """Plot hiring trends over time"""
    fig = px.line(
        df,
        x='date',
        y='job_count',
        title='Daily Job Postings',
        labels={'date': 'Date', 'job_count': 'Number of Jobs'}
    )

    fig.update_traces(line_color='#667eea', line_width=2)

    fig.update_layout(
        hovermode='x unified',
        plot_bgcolor='white',
        xaxis=dict(showgrid=True, gridcolor='#f0f0f0'),
        yaxis=dict(showgrid=True, gridcolor='#f0f0f0')
    )

    return fig


def plot_top_skills(df: pd.DataFrame) -> go.Figure:
    """Plot top skills"""
    fig = px.bar(
        df,
        x='job_count',
        y='skill_name',
        orientation='h',
        title='Most In-Demand Skills',
        labels={'job_count': 'Number of Jobs', 'skill_name': 'Skill'},
        color='job_count',
        color_continuous_scale='Viridis'
    )

    fig.update_layout(
        yaxis={'categoryorder': 'total ascending'},
        showlegend=False,
        plot_bgcolor='white'
    )

    return fig


def plot_salary_distribution(df: pd.DataFrame) -> go.Figure:
    """Plot salary distribution"""
    fig = px.histogram(
        df,
        x='salary_avg',
        nbins=30,
        title='Salary Distribution',
        labels={'salary_avg': 'Salary ($)', 'count': 'Number of Jobs'},
        color_discrete_sequence=['#667eea']
    )

    fig.update_layout(
        showlegend=False,
        plot_bgcolor='white',
        xaxis=dict(showgrid=True, gridcolor='#f0f0f0'),
        yaxis=dict(showgrid=True, gridcolor='#f0f0f0')
    )

    return fig


def plot_top_companies(df: pd.DataFrame) -> go.Figure:
    """Plot top hiring companies"""
    fig = px.bar(
        df,
        x='job_count',
        y='company',
        orientation='h',
        title='Top Hiring Companies',
        labels={'job_count': 'Number of Jobs', 'company': 'Company'},
        color='job_count',
        color_continuous_scale='Blues'
    )

    fig.update_layout(
        yaxis={'categoryorder': 'total ascending'},
        showlegend=False,
        plot_bgcolor='white'
    )

    return fig


def plot_location_distribution(df: pd.DataFrame) -> go.Figure:
    """Plot job distribution by location"""
    fig = px.bar(
        df,
        x='job_count',
        y='city',
        orientation='h',
        title='Jobs by Location',
        labels={'job_count': 'Number of Jobs', 'city': 'City'},
        color='job_count',
        color_continuous_scale='Greens'
    )

    fig.update_layout(
        yaxis={'categoryorder': 'total ascending'},
        showlegend=False,
        plot_bgcolor='white'
    )

    return fig


def plot_seniority_distribution(df: pd.DataFrame) -> go.Figure:
    """Plot job distribution by seniority level"""
    # Define color mapping
    colors = {
        'Entry-Level': '#86efac',
        'Mid-Level': '#60a5fa',
        'Senior-Level': '#f472b6',
        'Management': '#a78bfa'
    }

    fig = px.pie(
        df,
        values='job_count',
        names='seniority_level',
        title='Jobs by Seniority Level',
        color='seniority_level',
        color_discrete_map=colors
    )

    fig.update_traces(
        textposition='inside',
        textinfo='percent+label',
        hovertemplate='<b>%{label}</b><br>Jobs: %{value}<br>Percentage: %{percent}'
    )

    fig.update_layout(showlegend=True)

    return fig


def plot_skill_salary_correlation(df: pd.DataFrame) -> go.Figure:
    """Plot relationship between skill demand and salary"""
    fig = px.scatter(
        df,
        x='job_count',
        y='avg_salary',
        text='skill_name',
        title='Skill Demand vs Average Salary',
        labels={
            'job_count': 'Number of Job Postings',
            'avg_salary': 'Average Salary ($)',
            'skill_name': 'Skill'
        },
        color='avg_salary',
        color_continuous_scale='Viridis',
        size='job_count',
        size_max=20
    )

    fig.update_traces(
        textposition='top center',
        textfont_size=8
    )

    fig.update_layout(
        plot_bgcolor='white',
        xaxis=dict(showgrid=True, gridcolor='#f0f0f0'),
        yaxis=dict(showgrid=True, gridcolor='#f0f0f0')
    )

    return fig


def plot_remote_vs_onsite(df: pd.DataFrame) -> go.Figure:
    """Plot remote vs on-site job distribution"""
    fig = px.pie(
        df,
        values='job_count',
        names='work_type',
        title='Remote vs On-Site Jobs',
        color_discrete_sequence=['#667eea', '#764ba2']
    )

    fig.update_traces(
        textposition='inside',
        textinfo='percent+label'
    )

    return fig
