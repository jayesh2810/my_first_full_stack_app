import streamlit as st
import os
import sys

# Add backend to path for imports
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'backend'))

from app_guide_agent import get_app_guidance_with_agent

def render_floating_guide(current_page=None):
    """Render a floating help guide widget that appears on all pages"""
    
    # Initialize session state for guide
    if 'guide_open' not in st.session_state:
        st.session_state.guide_open = False
    if 'guide_history' not in st.session_state:
        st.session_state.guide_history = []
    
    # Floating button in sidebar or as a floating element
    with st.sidebar:
        st.markdown("---")
        if st.button("❓ Help & Guide", use_container_width=True, type="secondary"):
            st.session_state.guide_open = not st.session_state.guide_open
        
        # Guide panel (shown when opened)
        if st.session_state.guide_open:
            st.markdown("### 🤖 App Guide Assistant")
            st.caption("Ask me anything about using this app!")
            
            # Display conversation history
            if st.session_state.guide_history:
                st.markdown("**Recent Questions:**")
                for i, (query, response) in enumerate(st.session_state.guide_history[-3:]):  # Show last 3
                    with st.expander(f"❓ {query[:40]}..." if len(query) > 40 else f"❓ {query}", expanded=False):
                        st.markdown(response)
                st.markdown("---")
            
            # Quick help buttons
            st.markdown("**Quick Help:**")
            col1, col2 = st.columns(2)
            with col1:
                if st.button("📝 How to generate offer?", use_container_width=True, key="help_offer"):
                    st.session_state.guide_query = "How do I generate an offer letter?"
                    st.session_state.ask_guide = True
            with col2:
                if st.button("📧 How to send email?", use_container_width=True, key="help_email"):
                    st.session_state.guide_query = "How do I send an offer letter via email?"
                    st.session_state.ask_guide = True
            
            col3, col4 = st.columns(2)
            with col3:
                if st.button("➕ How to add employee?", use_container_width=True, key="help_add"):
                    st.session_state.guide_query = "How do I add a new employee?"
                    st.session_state.ask_guide = True
            with col4:
                if st.button("📊 What is this page?", use_container_width=True, key="help_page"):
                    st.session_state.guide_query = f"What can I do on the {current_page} page?"
                    st.session_state.ask_guide = True
            
            st.markdown("---")
            
            # User query input
            user_query = st.text_input(
                "Ask a question:",
                placeholder="e.g., How do I...?",
                key="guide_query_input"
            )
            
            # Ask button
            ask_guide_button = st.button("💬 Ask", type="primary", use_container_width=True)
            
            # Check if quick help button was clicked
            if 'ask_guide' in st.session_state and st.session_state.ask_guide:
                user_query = st.session_state.guide_query
                ask_guide_button = True
                st.session_state.ask_guide = False
            
            # Process query
            if ask_guide_button and user_query.strip():
                if not os.getenv("OPENAI_API_KEY"):
                    st.error("⚠️ OpenAI API key not set. Guide features require API key.")
                else:
                    with st.spinner("🤖 Thinking..."):
                        try:
                            response = get_app_guidance_with_agent(user_query.strip(), current_page)
                            
                            # Store in history (keep last 10)
                            st.session_state.guide_history.append((user_query.strip(), response))
                            if len(st.session_state.guide_history) > 10:
                                st.session_state.guide_history.pop(0)
                            
                            # Display response
                            st.markdown("**💡 Guide Response:**")
                            st.info(response)
                            
                        except Exception as e:
                            st.error(f"❌ Error: {str(e)}")
            
            # Clear history button
            if st.session_state.guide_history:
                if st.button("🗑️ Clear History", use_container_width=True):
                    st.session_state.guide_history = []
                    st.rerun()

