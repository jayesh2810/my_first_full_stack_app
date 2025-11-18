import streamlit as st
import os
import sys
import requests

# Add backend to path for imports
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'backend'))

from query_offers_agent import query_offers_with_agent


def render_query_offers_page():
    """Render the AI Assistant page for querying offer letters database"""
    st.title("🤖 AI Assistant for Offer Letters")
    st.markdown("---")
    st.info("💡 Ask me anything about the offer letters database! I can help you with statistics, employee information, status updates, and more.")
    
    # Initialize session state for chat history
    if 'offer_query_history' not in st.session_state:
        st.session_state.offer_query_history = []
    
    # Display chat history
    if st.session_state.offer_query_history:
        st.markdown("### 💬 Conversation History")
        for i, (query, response) in enumerate(st.session_state.offer_query_history):
            with st.expander(f"Q: {query[:60]}..." if len(query) > 60 else f"Q: {query}", expanded=(i == len(st.session_state.offer_query_history) - 1)):
                st.markdown(response)
        st.markdown("---")
    
    # Query input
    user_query = st.text_area(
        "Ask a question about offer letters:",
        placeholder="Examples:\n- How many offers have been sent?\n- List all pending offers\n- Which department has the most offers?\n- Show me all accepted offers\n- What is the status of employee EMP0001?\n- How many offers are pending response?",
        height=100
    )
    
    col_query1, col_query2 = st.columns([1, 4])
    
    with col_query1:
        ask_button = st.button("🤖 Ask AI", type="primary", use_container_width=True)
    
    with col_query2:
        if st.button("🗑️ Clear History", use_container_width=True):
            st.session_state.offer_query_history = []
            st.rerun()
    
    # Show OpenAI API key status
    if not os.getenv("OPENAI_API_KEY"):
        st.warning("⚠️ OpenAI API key not set. Please configure it in your environment.")
    elif ask_button and user_query.strip():
        with st.spinner("🤖 AI agent is analyzing the database and preparing your answer..."):
            try:
                # response = query_offers_with_agent(user_query.strip())
                # Call the Flask API endpoint
                api_url = "http://localhost:5000/query_offers"
                payload = {"query": user_query.strip()}
                headers = {"Content-Type": "application/json"}

                response = requests.post(api_url, json=payload, headers=headers)
                response_data = response.json()
                if response.status_code == 200:
                    response = response_data.get("response", "No response from AI agent.")
                else:
                    response = f"Error from AI agent: {response_data.get('error', 'Unknown error')}"
                
                # Store in history
                st.session_state.offer_query_history.append((user_query.strip(), response))
                
                # Display response
                st.markdown("### ✅ AI Response")
                st.markdown(response)
                
                # Auto-rerun to show in history
                st.rerun()
                
            except Exception as e:
                st.error(f"❌ Error querying database: {str(e)}")
                st.exception(e)
    elif ask_button and not user_query.strip():
        st.warning("⚠️ Please enter a question before asking.")

