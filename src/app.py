import streamlit as st
import pandas as pd
from indexer import Indexer
from datetime import datetime

# Page Configuration
st.set_page_config(
    page_title="TrASH Search Engine",
    page_icon="🔍",
    layout="wide"
)

# Custom CSS for aesthetics
st.markdown("""
<style>
    .main {
        background-color: #f0f2f6;
    }
    .stButton>button {
        color: white;
        background-color: #ff4b4b;
        border-radius: 10px;
    }
    .search-result {
        background-color: white;
        padding: 20px;
        border-radius: 10px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        margin-bottom: 20px;
    }
    .highlight {
        background-color: #ffff00;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

def main():
    st.title("🦅 TrASH: Trump Automated Search Hub")
    st.markdown("### *Making Search Great Again*")

    # Initialize Indexer
    try:
        indexer = Indexer()
        if not indexer.es.ping():
            st.error("Cannot connect to ElasticSearch. Please ensure it is running.")
            return
    except Exception as e:
        st.error(f"Connection Error: {e}")
        return

    # Sidebar Filters
    st.sidebar.header("Filters")
    
    # Date Range
    min_date = datetime(2009, 1, 1)
    max_date = datetime(2025, 12, 31)
    
    start_date, end_date = st.sidebar.date_input(
        "Date Range",
        value=(min_date, datetime.now()),
        min_value=min_date,
        max_value=max_date
    )

    # Reaction Filters
    min_likes = st.sidebar.number_input("Min Likes", min_value=0, value=0)
    min_shares = st.sidebar.number_input("Min Shares", min_value=0, value=0)
    post_type = st.sidebar.selectbox("Post Type", ["All", "video", "photo", "link", "status"])

    # Search Area
    st.header("Search")
    col1, col2 = st.columns([3, 1])
    
    with col1:
        query = st.text_input("Enter search terms...", placeholder="e.g. 'Clinton' AND 'email'", key="search_input")
    
    with col2:
        top_k = st.number_input("Top K Results", min_value=1, max_value=100, value=10)

    # Initialize session state
    if 'should_search' not in st.session_state:
        st.session_state.should_search = False
        st.session_state.last_query = ""
    
    # Update session state when search button is clicked
    if st.button("Search"):
        st.session_state.should_search = True
        st.session_state.last_query = query
    
    # Also search if query is typed (for convenience)
    if query and query != st.session_state.last_query:
        st.session_state.should_search = True
        st.session_state.last_query = query
    
    if st.session_state.should_search:
        # Build Filters
        filters = {}
        
        # Add date range filter
        filters['status_published'] = {
            'gte': start_date.isoformat(),
            'lte': end_date.isoformat()
        }
        
        if min_likes > 0:
            filters['num_likes'] = {'gte': min_likes}
            
        if min_shares > 0:
            filters['num_shares'] = {'gte': min_shares}
            
        if post_type != "All":
            filters['status_type'] = post_type

        # Execute Search - use session state query if available
        active_query = st.session_state.last_query if st.session_state.last_query else query
        with st.spinner("Searching..."):
            results = indexer.search(query_text=active_query if active_query.strip() else None, filters=filters, size=top_k)
        
        hits = results['hits']['hits']
        total = results['hits']['total']['value']
        
        st.success(f"Found {total} results ({results['took']}ms)")
        
        # Display Results
        for hit in hits:
            score = hit['_score']
            source = hit['_source']
            msg = source.get('status_message', 'No content')
            published = source.get('status_published', 'Unknown Date')
            
            with st.container():
                st.markdown(f"""
                <div class="search-result">
                    <h4>{published} <span style="font-size:0.8em; color:gray">Score: {score:.2f}</span></h4>
                    <p>{msg[:300]}...</p>
                    <p><b>Likes:</b> {source.get('num_likes', 0)} | <b>Shares:</b> {source.get('num_shares', 0)} | <b>Type:</b> {source.get('status_type', 'N/A')}</p>
                </div>
                """, unsafe_allow_html=True)
                
                with st.expander("View Full Post Details"):
                    st.json(source)
                    st.markdown("---")
                    st.markdown("### Full Text")
                    st.write(msg)
                    
                    if st.button("Find Similar Posts", key=f"similar_{hit['_id']}"):
                        with st.spinner("Finding similar posts..."):
                            similar = indexer.find_similar(msg)
                            st.markdown("### Similar Posts")
                            for s_hit in similar['hits']['hits']:
                                s_score = s_hit['_score']
                                s_source = s_hit['_source']
                                st.info(f"({s_score:.2f}) {s_source.get('status_message', '')[:200]}...")
                    
                    # Delete button
                    if st.button("🗑️ Delete Post", key=f"delete_{hit['_id']}", type="secondary"):
                        if indexer.delete_document(hit['_id']):
                            st.success("Post deleted!")
                            # Force refresh by incrementing counter
                            if 'refresh_counter' not in st.session_state:
                                st.session_state.refresh_counter = 0
                            st.session_state.refresh_counter += 1
                            st.rerun()
                        else:
                            st.error("Failed to delete post.")

    # Sidebar - Index Management (Admin)
    st.sidebar.markdown("---")
    st.sidebar.header("Admin")
    if st.sidebar.button("Re-Index Data"):
        with st.sidebar.status("Indexing..."):
            from data_processor import DataProcessor
            processor = DataProcessor("data/Facebook posts by DonaldTrump.csv")
            data = processor.process_data()
            indexer.create_index() # Ensure index exists
            indexer.index_data(data)
            st.sidebar.success(f"Indexed {len(data)} documents!")

if __name__ == "__main__":
    main()
