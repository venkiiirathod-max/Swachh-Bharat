from flask import Blueprint, render_template, jsonify, request
from app.models.complaint import Complaint
import folium
import os

map_bp = Blueprint('map', __name__)

@map_bp.route('/')
def view_map():
    complaints = Complaint.query.filter_by(is_fake=False).filter(
        Complaint.latitude.isnot(None),
        Complaint.longitude.isnot(None)
    ).all()

    # Default center: Mysuru
    m = folium.Map(location=[12.2958, 76.6394], zoom_start=13,
                   tiles='CartoDB positron')

    color_map = {
        'Pending': 'red',
        'In Progress': 'orange',
        'Resolved': 'green',
        'Rejected': 'gray'
    }
    icon_map = {
        'Pending': 'exclamation-triangle',
        'In Progress': 'spinner',
        'Resolved': 'check-circle',
        'Rejected': 'times-circle'
    }

    for c in complaints:
        color = color_map.get(c.status, 'blue')
        popup_html = f"""
        <div style="min-width:200px;font-family:sans-serif">
          <b style="color:#2d6a4f">#{c.complaint_no}</b><br>
          <b>{c.title}</b><br>
          <span class="badge" style="background:{'#dc3545' if c.status=='Pending' else '#198754' if c.status=='Resolved' else '#fd7e14'};color:white;padding:2px 6px;border-radius:3px">{c.status}</span><br>
          <small>📍 {c.ward}</small><br>
          <small>🗂 {c.category}</small><br>
          <small>📅 {c.created_at.strftime('%d %b %Y')}</small>
        </div>
        """
        folium.Marker(
            location=[c.latitude, c.longitude],
            popup=folium.Popup(popup_html, max_width=250),
            tooltip=f"{c.status}: {c.title[:40]}",
            icon=folium.Icon(color=color, icon='trash', prefix='fa')
        ).add_to(m)

    # Legend
    legend_html = """
    <div style="position:fixed;bottom:30px;left:30px;z-index:1000;background:white;
         padding:15px;border-radius:10px;box-shadow:0 2px 10px rgba(0,0,0,.3);font-family:sans-serif;">
      <b style="color:#2d6a4f">Complaint Status</b><br>
      <span style="color:red">● </span> Pending<br>
      <span style="color:orange">● </span> In Progress<br>
      <span style="color:green">● </span> Resolved<br>
      <span style="color:gray">● </span> Rejected
    </div>
    """
    m.get_root().html.add_child(folium.Element(legend_html))

    map_html = m._repr_html_()
    stats = {
        'total': len(complaints),
        'pending': sum(1 for c in complaints if c.status == 'Pending'),
        'resolved': sum(1 for c in complaints if c.status == 'Resolved'),
        'in_progress': sum(1 for c in complaints if c.status == 'In Progress'),
    }
    return render_template('map/map.html', map_html=map_html, stats=stats)

@map_bp.route('/api/complaints')
def complaints_geojson():
    complaints = Complaint.query.filter_by(is_fake=False).filter(
        Complaint.latitude.isnot(None),
        Complaint.longitude.isnot(None)
    ).all()
    features = []
    for c in complaints:
        features.append({
            'type': 'Feature',
            'geometry': {'type': 'Point', 'coordinates': [c.longitude, c.latitude]},
            'properties': {
                'id': c.id, 'title': c.title, 'status': c.status,
                'category': c.category, 'ward': c.ward,
                'complaint_no': c.complaint_no
            }
        })
    return jsonify({'type': 'FeatureCollection', 'features': features})
