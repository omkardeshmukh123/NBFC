"""
Chart components for admin panel
"""

import plotly.graph_objects as go
import plotly.express as px

def confidence_pie_chart(stats):
    """Pie chart for confidence levels"""
    labels = ['High Confidence', 'Need Review', 'Other']
    values = [
        stats['high_confidence'],
        stats['need_review'],
        stats['processed'] - stats['high_confidence'] - stats['need_review']
    ]
    
    colors = ['#00c853', '#ff9800', '#9e9e9e']
    
    fig = go.Figure(data=[go.Pie(
        labels=labels,
        values=values,
        marker=dict(colors=colors),
        hole=0.4
    )])
    
    fig.update_layout(
        title="Confidence Distribution",
        height=300,
        showlegend=True
    )
    
    return fig

def focus_bar_chart(focus_dist):
    """Bar chart for lending focus distribution"""
    if not focus_dist:
        return None
    
    focuses = list(focus_dist.keys())
    counts = list(focus_dist.values())
    
    fig = go.Figure(data=[go.Bar(
        x=focuses,
        y=counts,
        marker_color='#1976d2'
    )])
    
    fig.update_layout(
        title="NBFCs by Lending Focus",
        xaxis_title="Lending Focus",
        yaxis_title="Count",
        height=350
    )
    
    return fig

def progress_gauge(processed, total):
    """Gauge chart for processing progress"""
    percentage = (processed / total * 100) if total > 0 else 0
    
    fig = go.Figure(go.Indicator(
        mode="gauge+number+delta",
        value=percentage,
        domain={'x': [0, 1], 'y': [0, 1]},
        title={'text': "Processing Progress"},
        delta={'reference': 100},
        gauge={
            'axis': {'range': [None, 100]},
            'bar': {'color': "#1976d2"},
            'steps': [
                {'range': [0, 50], 'color': "#ffebee"},
                {'range': [50, 80], 'color': "#fff3e0"},
                {'range': [80, 100], 'color': "#e8f5e9"}
            ],
            'threshold': {
                'line': {'color': "red", 'width': 4},
                'thickness': 0.75,
                'value': 90
            }
        }
    ))
    
    fig.update_layout(height=250)
    
    return fig

def contact_extraction_chart(with_contacts, total_processed):
    """Chart showing contact extraction rate"""
    rate = (with_contacts / total_processed * 100) if total_processed > 0 else 0
    
    fig = go.Figure(go.Indicator(
        mode="number+delta",
        value=rate,
        number={'suffix': "%"},
        title={'text': "Contact Extraction Rate"},
        delta={'reference': 50, 'relative': False},
        domain={'x': [0, 1], 'y': [0, 1]}
    ))
    
    fig.update_layout(height=200)
    
    return fig