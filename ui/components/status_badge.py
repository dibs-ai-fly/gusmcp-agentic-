"""
Status badge component
"""

import streamlit as st
from database.models import ProjectStatus

def render(status: str):
    """Render status badge"""
    
    status_colors = {
        ProjectStatus.DRAFT.value: "🟡",
        ProjectStatus.BUILDING.value: "🔵",
        ProjectStatus.REVIEWING.value: "🟣",
        ProjectStatus.READY.value: "🟢",
        ProjectStatus.RUNNING.value: "🔵",
        ProjectStatus.STOPPED.value: "🟠",
        ProjectStatus.ERROR.value: "🔴",
        ProjectStatus.ARCHIVED.value: "⚫"
    }
    
    emoji = status_colors.get(status, "⚪")
    return f"{emoji} {status.upper()}"

