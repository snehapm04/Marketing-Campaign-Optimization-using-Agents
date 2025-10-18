# AI Marketing Planner

An intelligent multi-agent system that generates comprehensive marketing campaigns using AI agents powered by CrewAI and AutoGen. The system analyzes retailer information and PDF catalogs to create targeted marketing strategies with social media content and visual assets.

## Features

- **Multi-Agent Architecture**: Utilizes specialized AI agents for different marketing tasks
- **PDF Catalog Analysis**: Processes product catalogs to extract marketing insights
- **Social Media Content Generation**: Creates platform-specific marketing posts
- **AI Image Generation**: Automatically generates marketing images from text prompts
- **Platform Recommendations**: Suggests optimal channels for campaign distribution
- **Automated Content Review**: Refines and optimizes marketing content
- **API-Ready JSON Export**: Generates platform-specific JSON files for direct posting
- **MCP Server Integration**: FastMCP server with A2A (Agent-to-Agent) protocol support

## Architecture

The system consists of three main agent types:

### CrewAI Agents
- **Profile Agent**: Builds retailer profiles using RAG context
- **Promotion Agent**: Selects promotions based on seasonality and region
- **Segmentation Agent**: Clusters customer groups for targeting

### AutoGen Agents
- **Content Generator Agent**: Creates ad slogans, copy, and visuals
- **Content Reviewer Agent**: Refines and evaluates content tone
- **Platform Selection Agent**: Recommends optimal marketing channels
- **Social Media Agent**: Generates detailed social media content plans
- **JSON Export Agent**: Saves social media posts in platform-ready format

### Image Generation Agent
- **Stable Diffusion Agent**: Creates marketing images using Stability AI API

### MCP Server (FastMCP)
- **Embed Chunks Tool**: Stores document chunks for retrieval
- **Query Chunks Tool**: Retrieves stored document chunks
- **Store PDF Context Tool**: Stores PDF context for marketing plan generation
- **Get PDF Context Tool**: Retrieves stored PDF context
- **Generate Marketing Plan Tool**: Orchestrates agents to create marketing plans (A2A protocol)
- **Generate Marketing Image Tool**: Creates images from social media plans (A2A protocol)
- **Get Agent Status Tool**: Monitors agent health and status (A2A protocol)

**Note**: FastMCP operates over stdio (standard input/output) rather than HTTP, enabling direct inter-process communication between agents.

## Prerequisites

- Python 3.8+
- Google Gemini API Key
- Stability AI API Key (for image generation)
- Required Python packages (see [requirements.txt](requirements.txt))

## Installation

1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd AAI
   ```

2. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Set up environment variables:
   Create a `.env` file in the project root with your API keys:
   ```env
   GEMINI_API_KEY=your_google_gemini_api_key
   STABILITY_API_KEY=your_stability_ai_api_key
   ```

## Usage

### Running the MCP Server
1. Start the MCP server:
   ```bash
   python -m mcp_server.server
   ```

2. The server will start and listen over stdio for incoming requests

### Running the Streamlit Application
1. Run the Streamlit application:
   ```bash
   streamlit run app.py
   ```

2. Access the application in your browser (typically at `http://localhost:8501`)

3. Provide retailer information or upload a PDF catalog

4. Click "Generate Marketing Plan" to create a comprehensive marketing strategy

### Using the MCP Client Example
1. Run the example client:
   ```bash
   python examples/mcp_client_example.py
   ```

2. This demonstrates how to interact with the MCP server programmatically

### Using Startup Scripts
For convenience, you can use the provided startup scripts:
- On Windows: `start_all.bat`
- On Linux/Mac: `start_all.sh`

### Testing MCP Connection
To troubleshoot MCP server connection issues:
```bash
python test_mcp_connection.py
```

## Project Structure

```
AAI/
├── agents/                 # AI agent implementations
│   ├── crewai_agents.py    # Profile, Promotion, and Segmentation agents
│   ├── autogen_agents.py   # Content generation and review agents
│   ├── profile_agent.py    # Profile agent implementation
│   ├── promotion_agent.py  # Promotion agent implementation
│   ├── segmentation_agent.py # Segmentation agent implementation
│   ├── content_generator_agent.py # Content generator implementation
│   ├── reviewer_agent.py   # Content reviewer implementation
│   ├── platform_agent.py   # Platform selection implementation
│   ├── social_media_agent.py # Social media content generator
│   ├── json_export_agent.py # JSON export functionality
│   └── image_generation_agent.py # AI image generation
├── mcp_server/             # FastMCP server implementation
│   ├── server.py           # MCP server with A2A protocol
│   └── __init__.py         # Package initialization
├── examples/               # Example clients and usage demos
│   ├── mcp_client_example.py # MCP client example
│   └── __init__.py         # Package initialization
├── utils/                  # Utility functions
│   └── json_formatter.py   # JSON formatting utilities
├── data/                   # Data storage
│   └── uploads/            # Uploaded PDF files
├── generated_images/       # AI-generated marketing images
├── social_media_posts/     # Exported social media JSON files
├── app.py                  # Main Streamlit application
├── requirements.txt        # Python dependencies
├── README.md               # Project documentation
├── start_all.bat           # Windows startup script
├── start_all.sh            # Linux/Mac startup script
├── test_mcp_connection.py  # MCP connection test script
└── .env                    # Environment variables (not included in repo)
```

## API Keys

The application requires the following API keys:

1. **Google Gemini API Key**: For powering the AI agents
2. **Stability AI API Key**: For AI image generation (optional, but recommended)

## Troubleshooting

### MCP Server Issues

FastMCP operates over stdio rather than HTTP, so traditional HTTP connectivity tests won't work. 

To verify the MCP server is working:

1. **Run the test script**:
   ```bash
   python test_mcp_connection.py
   ```

2. **Check FastMCP installation**:
   ```bash
   pip show fastmcp
   ```

3. **Verify server startup**:
   ```bash
   python -m mcp_server.server
   ```
   The server should start without errors and wait for input.

### PDF Processing Issues

If PDF processing fails:
1. Ensure the PDF contains text content (not just images)
2. Try uploading a different PDF file
3. Check the console for detailed error messages

## A2A (Agent-to-Agent) Protocol

The system implements the A2A protocol through the FastMCP server, enabling:

1. **Agent Orchestration**: The MCP server coordinates multiple agents to work together
2. **Tool Calling**: Agents can call tools provided by other agents through the MCP server
3. **State Management**: Shared state between agents through the MCP server's storage
4. **Health Monitoring**: Agent status monitoring through dedicated tools

Key A2A interactions:
- Marketing plan generation orchestrates CrewAI and AutoGen agents
- Image generation is requested by the social media agent through the MCP server
- PDF context is shared between agents through the MCP server's storage

**Note**: FastMCP uses stdio for communication, which provides a more direct and efficient way for agents to communicate compared to HTTP-based approaches.

## Output

The system generates:

1. **Marketing Plan Summary**: Comprehensive campaign strategy
2. **Social Media Content**: Platform-ready posts with scheduling information
3. **AI-Generated Images**: Visual assets for marketing campaigns
4. **JSON Exports**: Platform-specific API-ready files saved in `social_media_posts/` directory:
   - Facebook JSON format
   - Instagram JSON format
   - Twitter/X JSON format
   - LinkedIn JSON format
   - WhatsApp JSON format
   - Email JSON format
   - Original format JSON

## Contributing

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Create a Pull Request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Acknowledgments

- [CrewAI](https://github.com/joaomdmoura/crewAI) for the multi-agent framework
- [AutoGen](https://github.com/microsoft/autogen) for conversational AI agents
- [FastMCP](https://github.com/modelcontextprotocol/fastmcp) for the MCP server implementation
- [Stability AI](https://stability.ai/) for image generation capabilities
- [Google Gemini](https://ai.google.dev/) for language model capabilities