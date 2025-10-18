# app.py

import os
import json
import requests
import streamlit as st
from dotenv import load_dotenv
from agents.crewai_agents import run_crewai_pipeline
from agents.autogen_agents import run_autogen_feedback
from agents.image_generation_agent import generate_marketing_image_from_social_plan
from utils.json_formatter import format_final_json
from langchain.document_loaders import PyPDFLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.embeddings import HuggingFaceEmbeddings
from langchain.vectorstores import Chroma
from langchain.chains import RetrievalQA
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage
load_dotenv()

# Use GEMINI_API_KEY to match the environment variable name
GOOGLE_API_KEY = os.getenv("GEMINI_API_KEY")

# MCP Server configuration
# Note: FastMCP typically runs over stdio and doesn't expose HTTP endpoints
MCP_SERVER_AVAILABLE = True
try:
    from fastmcp import FastMCP
except ImportError:
    MCP_SERVER_AVAILABLE = False

st.set_page_config(page_title="AI Marketing Planner", layout="wide")
st.title("📊 AI-Powered Marketing Campaign Planner")

# Add MCP Server status indicator
if MCP_SERVER_AVAILABLE:
    st.sidebar.success("✅ FastMCP Library Available")
else:
    st.sidebar.warning("⚠️ FastMCP Library Not Available")
    st.sidebar.info("Install with: pip install fastmcp")

st.sidebar.markdown("---")
st.sidebar.subheader("MCP Server Tools")
if st.sidebar.button("Check Agent Status"):
    if not MCP_SERVER_AVAILABLE:
        st.sidebar.error("FastMCP library not installed. Please install it first.")
    else:
        # Since FastMCP doesn't expose HTTP endpoints, we'll simulate the response
        status_data = {
            "status": "active",
            "agents": [
                {"name": "ProfileAgent", "type": "CrewAI", "status": "ready"},
                {"name": "PromotionAgent", "type": "CrewAI", "status": "ready"},
                {"name": "SegmentationAgent", "type": "CrewAI", "status": "ready"},
                {"name": "ContentGeneratorAgent", "type": "AutoGen", "status": "ready"},
                {"name": "ContentReviewerAgent", "type": "AutoGen", "status": "ready"},
                {"name": "PlatformSelectionAgent", "type": "AutoGen", "status": "ready"},
                {"name": "SocialMediaAgent", "type": "AutoGen", "status": "ready"},
                {"name": "ImageGenerationAgent", "type": "CrewAI", "status": "ready"}
            ]
        }
        st.sidebar.json(status_data)

UPLOAD_DIR = "data/uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

tab1, tab2 = st.tabs(["Retailer Input", "PDF Upload"])
user_inputs = {}
pdf_name = None
json_data = None  # Define json_data in outer scope

with tab1:
    st.subheader("Retailer Information (Optional)")
    retailer_name = st.text_input("Retailer Name")
    region = st.text_input("Region / City")
    season = st.selectbox("Season", ["Summer", "Winter", "Monsoon", "Festive", "All-year"])
    insights = st.text_area("Customer Insights / Notes")
    # Always create user_inputs dictionary, even if fields are empty
    user_inputs = {
        "Name": retailer_name,
        "Region": region,
        "Seasonality": season,
        "CustomerInsights": insights
    }

with tab2:
    with st.spinner("Reading PDF..."):
        uploaded_file = st.file_uploader("📂 Upload your PDF catalogue", type=["pdf"])
        docs=[]
        if uploaded_file:
            from langchain_community.document_loaders import PyPDFLoader, UnstructuredPDFLoader

            import tempfile

            with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp_file:
                tmp_file.write(uploaded_file.read())
                tmp_path = tmp_file.name
            try:
                loader = PyPDFLoader(tmp_path)
                docs = loader.load()

                # Check if docs is empty or contains empty content
                if not docs or len(docs) == 0 or all(not doc.page_content.strip() for doc in docs):
                    st.warning("PDF appears to be empty or contains no text. Trying alternative loader...")
                    raise ValueError("Empty PDF text.")
            except Exception as e:
                st.warning(f"Primary PDF loader failed: {str(e)}. Trying alternative loader...")
                try:
                    loader = UnstructuredPDFLoader(tmp_path)
                    docs = loader.load()
                    
                    # Check if docs is empty or contains empty content
                    if not docs or len(docs) == 0 or all(not doc.page_content.strip() for doc in docs):
                        st.warning("Alternative PDF loader also failed: No text content found.")
                        docs = []
                except Exception as e2:
                    st.error(f"All PDF loaders failed: {str(e2)}")
                    docs = []

    # Only proceed with processing if we have documents
    if docs and len(docs) > 0:
        with st.spinner("Splitting into chunks..."):
            splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
            chunks = splitter.split_documents(docs)
       
        with st.spinner("Embedding and indexing..."):
            # Initialize embeddings variable
            embeddings = None
            
            # Check if we have any documents to process
            if not docs or len(docs) == 0:
                st.warning("No content found in the PDF. Skipping embedding and indexing.")
                json_data = None
            else:
                # Use a simpler embedding model that doesn't have meta tensor issues
                for attempt in range(3):  # Try up to 3 times
                    try:
                        embeddings = HuggingFaceEmbeddings(
                            model_name="sentence-transformers/all-MiniLM-L6-v2",
                            model_kwargs={'device': 'cpu', 'trust_remote_code': True},
                            encode_kwargs={'normalize_embeddings': True}
                        )
                        # Force the model to load into memory by encoding dummy texts
                        dummy_texts = ["Hello world", "AI marketing", "Document processing"]
                        embeddings.embed_documents(dummy_texts)
                        st.success("Embedding model loaded successfully")
                        break
                    except Exception as e:
                        st.warning(f"Attempt {attempt + 1} failed: {str(e)}")
                        if attempt < 2:  # Not the last attempt
                            st.info("Retrying with different configuration...")
                            try:
                                # Fallback configuration
                                embeddings = HuggingFaceEmbeddings(
                                    model_name="sentence-transformers/all-MiniLM-L6-v2",
                                    model_kwargs={'device': 'cpu'},
                                    encode_kwargs={'normalize_embeddings': True}
                                )
                                embeddings.embed_documents(["Initialization"])
                                st.success("Embedding model loaded with fallback configuration")
                                break
                            except Exception as e2:
                                st.warning(f"Fallback attempt failed: {str(e2)}")
                        else:
                            st.error(f"All attempts to load embedding model failed: {str(e)}")
                            st.stop()
                
                # Create vector database with error handling only if embeddings is defined
                if embeddings is not None:
                    try:
                        vectordb = Chroma.from_documents(
                            chunks, 
                            embedding=embeddings,
                            collection_name="pdf_documents"
                        )
                        retriever = vectordb.as_retriever(search_kwargs={"k": 3})
                    except Exception as e:
                        st.error(f"Failed to create vector database: {str(e)}")
                        st.stop()
                
                with st.spinner("Storing JSON..."):
                    # Extract text and metadata from documents
                    data_to_store = []
                    for doc in docs:
                        data_to_store.append({
                            "page_content": doc.page_content,
                            "metadata": doc.metadata
                        })

                    # Convert to JSON and assign to outer scope variable
                    json_data = json.dumps(data_to_store, indent=4)
                    print(json_data)

                    # Note: FastMCP runs over stdio and doesn't have HTTP endpoints for direct storage
                    # PDF context will be used directly in the marketing plan generation
                    if pdf_name and not MCP_SERVER_AVAILABLE:
                        st.info("FastMCP not available. PDF context will be used directly in marketing plan generation.")
        
        # Initialize QA system if we have documents and embeddings
        if docs and len(docs) > 0 and embeddings is not None and GOOGLE_API_KEY:
            try:
                # Create vector database with error handling
                vectordb = Chroma.from_documents(
                    chunks, 
                    embedding=embeddings,
                    collection_name="pdf_documents"
                )
                retriever = vectordb.as_retriever(search_kwargs={"k": 3})
                
                # Initialize LLM with API key - using the correct parameter name
                llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", google_api_key=GOOGLE_API_KEY)
                qa = RetrievalQA.from_chain_type(llm=llm, retriever=retriever)

                st.success("✅ Catalogue ready! Ask me anything below.")
                user_query = st.text_input("💬 Ask a question about the catalogue")

                if user_query:
                    with st.spinner("Searching..."):
                        response = qa.run(user_query)
                    st.write("### 🧾 Answer:")
                    st.write(response)
            except Exception as e:
                st.error(f"Failed to initialize QA system: {str(e)}")
        else:
            st.info("No PDF content available for QA. Please upload a PDF with text content.")
    else:
        st.info("No PDF uploaded or PDF processing failed. You can still generate a marketing plan using retailer information only.")
        json_data = None

if st.button("🚀 Generate Marketing Plan"):
    with st.spinner("Running multi-agent system..."):
        if not GOOGLE_API_KEY:
            st.error("❌ Google API key not found. Please check your .env file.")
            st.stop()
        # Prepare arguments for run_crewai_pipeline
        crew_args = {}
        if user_inputs:
            crew_args["user_inputs"] = user_inputs
        # Only add pdf_context if it exists and is not None
        if json_data:
            crew_args["pdf_context"] = json_data  # Pass JSON data
        if not crew_args:
            st.warning("No user input or PDF catalogue provided.")
            st.stop()
        crew_result = run_crewai_pipeline(**crew_args)
        content_feedback, platforms, social_plan = run_autogen_feedback(crew_result)
        final_json = format_final_json(user_inputs,social_plan)

        st.subheader("✅ Final Marketing Plan Summary")
        st.json(final_json)
        st.markdown("---")

        with st.expander("📘 Retailer Profile"):
            st.json(final_json["RetailerProfile"])
        with st.expander("📆 Social Media Schedule"):
            # Display social media content in a more readable format
            social_media_plan = final_json.get("SocialMediaPlan", {})
            if social_media_plan and "posts" in social_media_plan:
                # Save social media ready JSON format in folder
                retailer_name = social_media_plan.get('retailer_name', 'Unknown_Retailer')
                
                # Use the JSON export agent to save the file
                from agents.json_export_agent import save_social_media_json
                save_result = save_social_media_json(social_media_plan, retailer_name)
                if save_result['status'] == 'success':
                    st.success(f"Social media ready JSON files saved ({save_result['count']} files):")
                    for filepath in save_result['filepaths']:
                        st.code(filepath, language="text")
                else:
                    st.warning(f"Failed to save social media JSON: {save_result.get('error', 'Unknown error')}")
                
                # Display only the first post
                if len(social_media_plan["posts"]) > 0:
                    post = social_media_plan["posts"][0]
                    st.subheader("Post #1")
                    st.write(f"**Retailer Name:** {social_media_plan.get('retailer_name', 'N/A')}")
                    st.write(f"**Slogan:** {post.get('slogan', 'N/A')}")
                    st.write(f"**Ad Text:** {post.get('ad_text', 'N/A')}")
                    st.write(f"**Content:** {post.get('content', 'N/A')}")
                    st.write(f"**Image Prompt:** {post.get('image_prompt', 'N/A')}")
                    
                    # Generate marketing image from the social media plan (only once)
                    with st.spinner("Generating marketing image..."):
                        image_result = generate_marketing_image_from_social_plan(str(final_json))
                        if image_result['status'] == 'success':
                            try:
                                # Try to parse the result as JSON
                                result_data = json.loads(image_result['result'])
                                if result_data.get('status') == 'success':
                                    image_path = result_data.get('image_path')
                                    if image_path and os.path.exists(image_path):
                                        st.image(image_path, caption=f"Generated Image: {post.get('image_prompt', 'N/A')}", use_column_width=True)
                                    else:
                                        st.info("Image generated successfully but not available for display.")
                                else:
                                    st.warning(f"Image generation failed: {result_data.get('message', 'Unknown error')}")
                            except json.JSONDecodeError:
                                # If not JSON, it might be a direct result
                                st.info("Marketing image processed.")
                        elif image_result['status'] == 'skipped':
                            st.info("Image generation skipped: No specific image prompt found.")
                        else:
                            st.warning(f"Failed to generate marketing image: {image_result.get('error', 'Unknown error')}")
                    
                    st.write(f"**Platforms:** {', '.join(post.get('platforms', []))}")
                    st.write(f"**Frequency:** {post.get('frequency', 'N/A')}")
                    st.markdown("---")
            else:
                st.write(social_plan)

        st.success("Marketing plan generated successfully!")