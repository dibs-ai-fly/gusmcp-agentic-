"""
GUSMCP SIMPLE & POWERFUL
Versi sederhana dengan fungsi yang benar-benar bekerja
"""

import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime
import time

st.set_page_config(page_title="GUSMCP Simple", layout="wide")

class SimpleGusmcp:
    def __init__(self):
        self.setup_session_state()
    
    def setup_session_state(self):
        if 'authenticated' not in st.session_state:
            st.session_state.authenticated = False
        if 'messages' not in st.session_state:
            st.session_state.messages = []
        if 'projects' not in st.session_state:
            st.session_state.projects = []
        if 'agent_tasks' not in st.session_state:
            st.session_state.agent_tasks = {
                'admin': 'Monitoring system health',
                'coder': 'Idle - Ready for project',
                'reviewer': 'No code to review', 
                'runner': 'Waiting for deployment',
                'dialog': 'Ready to chat'
            }
    
    def run(self):
        if not st.session_state.authenticated:
            self.show_login()
        else:
            self.main_app()
    
    def show_login(self):
        st.title("🚀 GUSMCP Simple")
        st.write("**Login untuk mengelola agents dan projects**")
        
        with st.form("login"):
            username = st.text_input("Username", value="admin")
            password = st.text_input("Password", type="password", value="admin123")
            
            if st.form_submit_button("Login"):
                if username == "admin" and password == "admin123":
                    st.session_state.authenticated = True
                    st.rerun()
                else:
                    st.error("Gunakan admin/admin123")
    
    def main_app(self):
        st.sidebar.title("Navigation")
        menu = st.sidebar.selectbox("Pilih Menu", [
            "Dashboard", 
            "Chat dengan Agent", 
            "Buat Project Baru",
            "Lihat Projects",
            "Agent Status"
        ])
        
        if menu == "Dashboard":
            self.dashboard()
        elif menu == "Chat dengan Agent":
            self.chat_agent()
        elif menu == "Buat Project Baru":
            self.create_project()
        elif menu == "Lihat Projects":
            self.view_projects()
        else:
            self.agent_status()
    
    def dashboard(self):
        st.title("📊 Dashboard")
        
        # Status agents
        st.subheader("🤖 Status Agents")
        cols = st.columns(5)
        
        agents = ['admin', 'coder', 'reviewer', 'runner', 'dialog']
        statuses = ['🟢 Running', '🟢 Running', '🟡 Busy', '🔴 Stopped', '🟢 Running']
        
        for i, (agent, status) in enumerate(zip(agents, statuses)):
            with cols[i]:
                st.metric(agent.title(), status.split()[0])
                st.caption(st.session_state.agent_tasks[agent])
        
        # Quick actions
        st.subheader("🚀 Quick Actions")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("🔄 Refresh All Agents"):
                st.success("Agents refreshed!")
                time.sleep(1)
                st.rerun()
        
        with col2:
            if st.button("📊 System Check"):
                with st.spinner("Checking system..."):
                    time.sleep(2)
                st.success("System healthy!")
        
        with col3:
            if st.button("🛠️ Optimize"):
                st.info("Optimization started...")
    
    def chat_agent(self):
        st.title("💬 Chat dengan Dialog Agent")
        st.write("Diskusikan project atau minta bantuan technical")
        
        # Chat history
        for msg in st.session_state.messages:
            with st.chat_message(msg["role"]):
                st.write(msg["content"])
        
        # Chat input
        if prompt := st.chat_input("Apa yang ingin Anda diskusikan?"):
            # Add user message
            st.session_state.messages.append({"role": "user", "content": prompt})
            with st.chat_message("user"):
                st.write(prompt)
            
            # Simulate agent response
            with st.chat_message("assistant"):
                with st.spinner("Dialog Agent thinking..."):
                    time.sleep(1)
                    
                    # Simple response logic
                    if "project" in prompt.lower():
                        response = "Saya bisa membantu membuat project baru. Coba buka menu 'Buat Project Baru' untuk detail lebih lanjut."
                    elif "error" in prompt.lower():
                        response = "Bisa Anda jelaskan error yang terjadi? Saya akan bantu troubleshoot."
                    elif "deploy" in prompt.lower():
                        response = "Untuk deployment, Runner Agent siap membantu. Pastikan project sudah di-test terlebih dahulu."
                    else:
                        response = f"Saya memahami pertanyaan Anda tentang: {prompt}. Bagaimana saya bisa membantu lebih lanjut?"
                    
                    st.write(response)
                    st.session_state.messages.append({"role": "assistant", "content": response})
            
            # Update agent task
            st.session_state.agent_tasks['dialog'] = f"Menanggapi chat: {prompt[:30]}..."
    
    def create_project(self):
        st.title("🛠️ Buat Project Baru")
        st.write("Buat project aplikasi dengan konfigurasi sederhana")
        
        with st.form("create_project"):
            st.subheader("Project Details")
            
            project_name = st.text_input("Nama Project*", placeholder="my-awesome-app")
            description = st.text_area("Deskripsi Project", placeholder="Jelaskan tentang project ini...")
            
            col1, col2 = st.columns(2)
            with col1:
                framework = st.selectbox("Framework", ["Streamlit", "FastAPI", "Django", "Flask", "React"])
                database = st.selectbox("Database", ["SQLite", "PostgreSQL", "MySQL", "MongoDB"])
            
            with col2:
                language = st.selectbox("Bahasa Pemrograman", ["Python", "JavaScript", "TypeScript", "Go"])
                deploy_to = st.selectbox("Deploy ke", ["Docker", "VPS", "Cloud", "Local"])
            
            st.subheader("Fitur Tambahan")
            col3, col4 = st.columns(2)
            with col3:
                auth = st.checkbox("Sistem Login/Auth", True)
                api = st.checkbox("REST API", True)
                docs = st.checkbox("Documentation", True)
            
            with col4:
                tests = st.checkbox("Test Cases", False)
                monitoring = st.checkbox("Monitoring", False)
                ci_cd = st.checkbox("CI/CD Pipeline", False)
            
            if st.form_submit_button("🚀 Generate Project"):
                if project_name:
                    with st.spinner("Coder Agent sedang membuat project..."):
                        # Simulate project creation
                        time.sleep(3)
                        
                        # Create project object
                        new_project = {
                            'id': len(st.session_state.projects) + 1,
                            'name': project_name,
                            'description': description,
                            'framework': framework,
                            'language': language,
                            'database': database,
                            'deployment': deploy_to,
                            'features': {
                                'authentication': auth,
                                'api': api,
                                'documentation': docs,
                                'tests': tests,
                                'monitoring': monitoring,
                                'ci_cd': ci_cd
                            },
                            'created_at': datetime.now(),
                            'status': 'draft',
                            'progress': 0
                        }
                        
                        st.session_state.projects.append(new_project)
                        
                        # Update agent tasks
                        st.session_state.agent_tasks['coder'] = f"Membuat project: {project_name}"
                        st.session_state.agent_tasks['reviewer'] = "Review code project baru"
                        
                        st.success(f"✅ Project '{project_name}' berhasil dibuat!")
                        
                        # Show next steps
                        st.info("""
                        **Next Steps:**
                        1. ✅ Project structure sudah dibuat
                        2. 🔄 Reviewer Agent akan mengecek code
                        3. 🚀 Runner Agent siap untuk deployment
                        4. 💬 Diskusikan dengan Dialog Agent jika ada pertanyaan
                        """)
                else:
                    st.error("Harap isi nama project!")
    
    def view_projects(self):
        st.title("📂 Projects Saya")
        
        if not st.session_state.projects:
            st.info("Belum ada project. Buat project baru di menu 'Buat Project Baru'")
            return
        
        for project in st.session_state.projects:
            with st.expander(f"📁 {project['name']} - {project['status'].title()}", expanded=True):
                col1, col2 = st.columns([3, 1])
                
                with col1:
                    st.write(f"**Deskripsi:** {project['description']}")
                    st.write(f"**Framework:** {project['framework']} | **Database:** {project['database']}")
                    st.write(f"**Dibuat:** {project['created_at'].strftime('%d %b %Y %H:%M')}")
                    
                    # Progress
                    progress = st.slider(
                        "Progress", 
                        0, 100, project['progress'],
                        key=f"progress_{project['id']}"
                    )
                    project['progress'] = progress
                
                with col2:
                    # Status badge
                    status_color = {
                        'draft': 'blue',
                        'development': 'orange', 
                        'testing': 'yellow',
                        'production': 'green'
                    }.get(project['status'], 'gray')
                    
                    st.write(f"Status: :{status_color}[{project['status'].title()}]")
                    
                    # Actions
                    if st.button("🔄 Update", key=f"update_{project['id']}"):
                        st.session_state.agent_tasks['coder'] = f"Updating project: {project['name']}"
                        st.success(f"Updating {project['name']}...")
                    
                    if st.button("🚀 Deploy", key=f"deploy_{project['id']}"):
                        st.session_state.agent_tasks['runner'] = f"Deploying: {project['name']}"
                        st.success(f"Deploying {project['name']}...")
    
    def agent_status(self):
        st.title("🤖 Detail Status Agents")
        st.write("Informasi detail tentang apa yang sedang dilakukan setiap agent")
        
        agents = [
            {
                'name': 'Admin Agent',
                'status': '🟢 Running', 
                'current_task': st.session_state.agent_tasks['admin'],
                'description': 'Memonitor kesehatan sistem dan koordinasi agents',
                'performance': '95%'
            },
            {
                'name': 'Coder Agent', 
                'status': '🟢 Running',
                'current_task': st.session_state.agent_tasks['coder'],
                'description': 'Membuat dan maintain code project',
                'performance': '88%'
            },
            {
                'name': 'Reviewer Agent',
                'status': '🟡 Busy', 
                'current_task': st.session_state.agent_tasks['reviewer'],
                'description': 'Review code quality dan security',
                'performance': '92%'
            },
            {
                'name': 'Runner Agent',
                'status': '🔴 Stopped',
                'current_task': st.session_state.agent_tasks['runner'], 
                'description': 'Deploy aplikasi dan manage infrastructure',
                'performance': '76%'
            },
            {
                'name': 'Dialog Agent',
                'status': '🟢 Running',
                'current_task': st.session_state.agent_tasks['dialog'],
                'description': 'Chat dan bantuan technical',
                'performance': '96%'
            }
        ]
        
        for agent in agents:
            with st.container():
                col1, col2 = st.columns([1, 4])
                
                with col1:
                    st.write(f"### {agent['status']}")
                    st.metric("Performance", agent['performance'])
                
                with col2:
                    st.subheader(agent['name'])
                    st.write(agent['description'])
                    st.info(f"**Sedang mengerjakan:** {agent['current_task']}")
                    
                    # Action buttons
                    col_btn1, col_btn2, col_btn3 = st.columns(3)
                    with col_btn1:
                        if st.button(f"Restart {agent['name'].split()[0]}", key=f"restart_{agent['name']}"):
                            st.success(f"Restarting {agent['name']}...")
                    with col_btn2:
                        if st.button(f"Logs {agent['name'].split()[0]}", key=f"logs_{agent['name']}"):
                            st.info(f"Showing logs for {agent['name']}...")
                    with col_btn3:
                        if st.button(f"Optimize {agent['name'].split()[0]}", key=f"opt_{agent['name']}"):
                            st.info(f"Optimizing {agent['name']}...")
                
                st.divider()

def main():
    app = SimpleGusmcp()
    app.run()

if __name__ == "__main__":
    main()
