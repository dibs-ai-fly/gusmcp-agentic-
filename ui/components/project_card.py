"""
Project card component
"""

import streamlit as st
from database.models import ProjectStatus

def render(project: dict, orchestrator):
    """Render project card"""
    
    with st.container():
        col1, col2, col3 = st.columns([3, 1, 1])
        
        with col1:
            st.markdown(f"### {project['name']}")
            st.caption(f"ID: {project['project_id']}")
            if project.get('description'):
                st.markdown(f"_{project['description'][:100]}_")
        
        with col2:
            from ui.components.status_badge import render as render_badge
            st.markdown(render_badge(project['status']))
            st.caption(f"v{project['version']}")
        
        with col3:
            # Action buttons
            if project['status'] == ProjectStatus.READY.value:
                if st.button("▶️", key=f"run_{project['id']}", help="Run"):
                    result = orchestrator.run_project(project['project_id'])
                    if result['status'] == 'success':
                        st.success("Started!")
                        st.rerun()
            
            if project['status'] == ProjectStatus.RUNNING.value:
                if st.button("🛑", key=f"stop_{project['id']}", help="Stop"):
                    result = orchestrator.stop_project(project['project_id'])
                    if result['status'] == 'success':
                        st.success("Stopped!")
                        st.rerun()
        
        st.markdown("---")

