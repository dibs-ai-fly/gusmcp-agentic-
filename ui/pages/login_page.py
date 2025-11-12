"""
Login page for Xgus MCP Orchestrator
"""

import streamlit as st
from database.db_utils import authenticate_user, create_user

def render():
    """Render login page"""
    
    st.title("🤖 Xgus MCP Orchestrator")
    st.markdown("### Agentic Code Orchestration System")
    st.markdown("---")
    
    # Create tabs
    tab1, tab2 = st.tabs(["🔐 Login", "📝 Register"])
    
    with tab1:
        render_login()
    
    with tab2:
        render_register()

def render_login():
    """Render login form"""
    
    st.subheader("Login")
    
    with st.form("login_form", clear_on_submit=True):
        username = st.text_input("Username", key="login_username")
        password = st.text_input("Password", type="password", key="login_password")
        
        submit = st.form_submit_button("Login", use_container_width=True)
        
        if submit:
            if not username or not password:
                st.error("❌ Username dan password harus diisi!")
                return
            
            with st.spinner(f"Authenticating {username}..."):
                try:
                    # Authenticate
                    user = authenticate_user(username, password)
                    
                    if user:
                        # Set session state
                        st.session_state.authenticated = True
                        st.session_state.user = user
                        st.session_state.orchestrator = None  # Will be created in main app
                        st.session_state.current_page = 'dashboard'
                        
                        st.success(f"✅ Welcome, {user['username']}!")
                        st.rerun()
                    else:
                        st.error("❌ Username atau password salah!")
                        
                except Exception as e:
                    st.error(f"❌ Login error: {str(e)}")

def render_register():
    """Render registration form"""
    
    st.subheader("Register New Account")
    
    with st.form("register_form", clear_on_submit=True):
        username = st.text_input("Username")
        email = st.text_input("Email")
        password = st.text_input("Password", type="password")
        password_confirm = st.text_input("Confirm Password", type="password")
        full_name = st.text_input("Full Name (Optional)")
        
        submit = st.form_submit_button("Register", use_container_width=True)
        
        if submit:
            # Validation
            if not username or not email or not password:
                st.error("❌ Username, email, dan password harus diisi!")
                return
            
            if password != password_confirm:
                st.error("❌ Password tidak cocok!")
                return
            
            if len(password) < 6:
                st.error("❌ Password minimal 6 karakter!")
                return
            
            try:
                # Create user
                user = create_user(
                    username=username,
                    email=email,
                    password=password,
                    full_name=full_name if full_name else None
                )
                
                st.success("✅ Account created successfully! Please login.")
                
            except Exception as e:
                st.error(f"❌ Registration failed: {str(e)}")
                if "UNIQUE constraint failed" in str(e):
                    st.info("💡 Username or email already exists")
