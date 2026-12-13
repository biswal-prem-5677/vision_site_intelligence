"""One module per page, plus the registry that drives both the sidebar and the router."""
from app.ui.pages import ai_reports, analytics, assets, dashboard, events, live_monitor, safety, safety_zones, settings

# label -> (icon, render function). Order is the order shown in the sidebar.
PAGES = {
    "Dashboard": ("📊", dashboard.render_dashboard),
    "Live Monitor": ("📹", live_monitor.render_live_monitor),
    "Safety": ("🛡️", safety.render_safety),
    "Safety Zones": ("📍", safety_zones.render_safety_zones),
    "Assets": ("🚜", assets.render_assets),
    "Events": ("📋", events.render_events),
    "Analytics": ("📈", analytics.render_analytics),
    "AI Reports": ("🤖", ai_reports.render_ai_reports),
    "Settings": ("⚙️", settings.render_settings),
}
