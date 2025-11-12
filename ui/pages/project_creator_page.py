"""
Project Creator Page - Create new projects
"""

import streamlit as st

def render():
    """Render project creator"""
    
    st.title("➕ Create New Project")
    st.markdown("---")
    
    orchestrator = st.session_state.orchestrator
    
    # Project creation form
    with st.form("create_project_form"):
        st.subheader("Project Configuration")
        
        project_type = st.selectbox(
            "Project Type",
            [
                "video_generator",
                "web_scraper",
                "youtube_tool",
                "general"
            ],
            format_func=lambda x: x.replace("_", " ").title()
        )
        
        description = st.text_area(
            "Project Description",
            placeholder="Describe what your project should do...",
            height=100
        )
        
        auto_generate = st.checkbox(
            "Auto-generate code after creation",
            value=True,
            help="Automatically generate code using Agent Coder"
        )
        
        col1, col2 = st.columns([1, 3])
        
        with col1:
            submit = st.form_submit_button("🚀 Create Project", use_container_width=True)
        
        if submit:
            if not description:
                st.error("❌ Please provide a project description")
                return
            
            with st.spinner("Creating project..."):
                result = orchestrator.create_project(
                    project_type=project_type,
                    description=description,
                    auto_generate=auto_generate
                )
            
            if result['status'] == 'success':
                st.success(result['message'])
                
                # Show next steps
                if auto_generate:
                    st.info("✨ Code is being generated automatically. Check the Projects page in 10-15 seconds!")
                else:
                    st.info("📝 Project created. You can now generate code manually.")
                
                # Show dependencies
                if result['data'].get('dependencies'):
                    with st.expander("📦 Required Dependencies (Pre-installed)"):
                        st.code("\n".join([f"pip install {dep}" for dep in result['data']['dependencies']]))
            else:
                st.error(result['message'])
    
    # Separator
    st.markdown("---")
    
    # Chat section (separate from form to avoid re-submission)
    render_chat_section()

def render_chat_section():
    """Render chat section separately"""
    
    st.subheader("💬 Chat with Agent Dialog")
    st.caption("Ask me anything about creating projects or general questions")
    
    orchestrator = st.session_state.orchestrator
    
    # Initialize chat history in session state
    if 'chat_history' not in st.session_state:
        st.session_state.chat_history = []
    
    if 'chat_input_key' not in st.session_state:
        st.session_state.chat_input_key = 0
    
    # Display chat history
    chat_container = st.container()
    
    with chat_container:
        if st.session_state.chat_history:
            for msg in st.session_state.chat_history[-10:]:  # Show last 10 messages
                if msg['role'] == 'user':
                    with st.chat_message("user"):
                        st.markdown(msg['message'])
                else:
                    with st.chat_message("assistant"):
                        st.markdown(msg['message'])
        else:
            st.info("👋 Start a conversation! Ask me about projects, features, or how to use the system.")
    
    # Chat input (using chat_input for better UX)
    user_input = st.chat_input(
        "Ask me anything...",
        key=f"chat_input_{st.session_state.chat_input_key}"
    )
    
    # Process input
    if user_input:
        # Add user message to history
        st.session_state.chat_history.append({
            'role': 'user',
            'message': user_input
        })
        
        # Get agent response
        with st.spinner("Agent thinking..."):
            response = orchestrator.chat(user_input)
        
        # Add agent response to history
        st.session_state.chat_history.append({
            'role': 'agent',
            'message': response.get('message', 'No response')
        })
        
        # Increment key to reset input
        st.session_state.chat_input_key += 1
        
        # Rerun to show new messages
        st.rerun()
    
    # Clear chat button
    if st.button("🗑️ Clear Chat History"):
        st.session_state.chat_history = []
        st.session_state.chat_input_key += 1
        st.rerun()

