"""
Xgus MCP Orchestrator - Main Streamlit App
"""

import streamlit as st
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from ui.pages import (
    login_page,
    dashboard_page,
    project_manager_page,
    project_creator_page,
    project_runner_page,
    logs_viewer_page
)
from database.init_db import initialize
from core.agent_processor import start_processor

st.set_page_config(
    page_title="Xgus MCP Orchestrator",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

@st.cache_resource
def init_db():
    """Initialize database (once)"""
    initialize()
    return True

@st.cache_resource
def init_processor():
    """Start processor (once)"""
    start_processor()
    return True

def init_session_state():
    """Initialize session state"""
    defaults = {
        'authenticated': False,
        'user': None,
        'current_page': 'dashboard',
        'orchestrator': None,
        'orchestrator_initialized': False
    }
    
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value

def get_orchestrator():
    """Get or create orchestrator (singleton per session)"""
    if not st.session_state.get('orchestrator_initialized', False) and st.session_state.user:
        from core.agent_orchestrator import AgentOrchestrator
        st.session_state.orchestrator = AgentOrchestrator(
            user_id=st.session_state.user['id']
        )
        st.session_state.orchestrator_initialized = True
    
    return st.session_state.orchestrator

def main():
    """Main application"""
    init_db()
    init_processor()
    init_session_state()
    
    if not st.session_state.authenticated:
        login_page.render()
    else:
        get_orchestrator()
        render_app()

def render_app():
    """Render main app"""
    
    with st.sidebar:
        st.title("🤖 Xgus MCP")
        st.markdown("---")
        
        user = st.session_state.user
        st.markdown(f"👤 **{user['username']}**")
        
        if user.get('is_admin', False):
            st.markdown("🛡️ `Admin`")
        
        st.markdown("---")
        st.success("✅ Active")
        st.markdown("---")
        
        st.subheader("📋 Navigation")
        
        pages = {
            "🏠 Dashboard": "dashboard",
            "📂 Projects": "projects",
            "➕ New Project": "create",
            "▶️ Run Project": "run",
            "📊 Logs": "logs"
        }
        
        for label, page_key in pages.items():
            is_current = st.session_state.current_page == page_key
            if st.button(
                label,
                use_container_width=True,
                key=f"nav_{page_key}",
                disabled=is_current,
                type="primary" if is_current else "secondary"
            ):
                st.session_state.current_page = page_key
                st.rerun()
        
        st.markdown("---")
        
        if st.button("🚪 Logout", use_container_width=True):
            st.session_state.clear()
            st.rerun()
    
    # Main content
    current_page = st.session_state.current_page
    
    try:
        if current_page == "dashboard":
            dashboard_page.render()
        elif current_page == "projects":
            project_manager_page.render()
        elif current_page == "create":
            project_creator_page.render()
        elif current_page == "run":
            project_runner_page.render()
        elif current_page == "logs":
            logs_viewer_page.render()
    except Exception as e:
        st.error(f"❌ Error: {str(e)}")
        st.exception(e)

if __name__ == "__main__":
    main()
