# Multi-Agent Event Planner

An intelligent event planning system powered by AI agents that collaborate to handle venue coordination, logistics management, and marketing strategies. Built with CrewAI and features a web interface with real-time agent collaboration monitoring.

![Multi-Agent System](https://img.shields.io/badge/AI-Multi--Agent-blue)
![Python](https://img.shields.io/badge/Python-3.8%2B-green)
![CrewAI](https://img.shields.io/badge/CrewAI-Latest-orange)
![Tavily](https://img.shields.io/badge/Tavily-Search-yellow)

## 🌟 Features

- **Three Specialized AI Agents Working in Harmony**:
  - **Venue Coordinator**: Searches and recommends perfect venues based on requirements
  - **Logistics Manager**: Handles catering, equipment, and operational details
  - **Marketing & Communications Agent**: Creates promotional strategies and engagement plans

- **Real-Time Agent Collaboration**: Watch agents work together with live log streaming
- **Interactive Human Input**: Agents can request feedback and clarifications during planning
- **Multi-Output Generation**:
  - Structured venue details (JSON)
  - Marketing strategy report (Markdown)
  - Comprehensive event plan
- **Modern Gradient UI**: Beautiful, responsive interface with visual feedback
- **Web Search Integration**: Agents use Tavily API to find real venue and vendor information

## 📋 Prerequisites

- Python 3.8 or higher
- OpenRouter API key (for AI models)
- Tavily API key (for web search)
- Modern web browser

## 🚀 Installation

### 1. Clone the Repository

```bash
git clone <your-repo-url>
cd multi-agent-event-planner
```

### 2. Install Dependencies

```bash
pip install crewai langchain-openai tavily-python beautifulsoup4 requests
```

### 3. Set Up API Keys

**Get your API keys:**
- **OpenRouter**: [openrouter.ai](https://openrouter.ai/) (for AI models)
- **Tavily**: [tavily.com](https://tavily.com/) (for web search)

**Set environment variables:**

On Linux/Mac:
```bash
export OPENAI_API_KEY="your-openrouter-api-key-here"
export TAVILY_API_KEY="your-tavily-api-key-here"
```

On Windows:
```cmd
set OPENAI_API_KEY=your-openrouter-api-key-here
set TAVILY_API_KEY=your-tavily-api-key-here
```

Or edit the API keys directly in `backend.py`:
```python
os.environ["OPENAI_API_KEY"] = "your_openrouter_api_key_here"
os.environ["TAVILY_API_KEY"] = "your_tavily_api_key_here"
```

## 📁 Project Structure

```
multi-agent-event-planner/
├── backend.py              # Python backend with CrewAI agents
├── frontend.html           # Web interface with gradient design
├── venue_details.json      # Generated venue information
├── marketing_report.md     # Generated marketing strategy
├── requirement.txt         # iInstall required lib from here
├── README.md              # This file
└── .env                   # Environment variables (create)
```

## 💻 Usage

### Step 1: Start the Backend Server

```bash
python backend.py
```

You should see:
```
============================================================
Event Planner Backend running on http://127.0.0.1:8000/
============================================================
Required environment variables:
  - OPENAI_API_KEY (OpenRouter API key)
  - TAVILY_API_KEY (Tavily API key)
============================================================
```

### Step 2: Open the Frontend

Simply open `frontend.html` in your web browser, or serve it locally:

```bash
# Using Python's built-in server
python -m http.server 8080
```

Then navigate to: `http://localhost:8080/frontend.html`

### Step 3: Plan Your Event

1. **Fill in Event Details**:
   - Event Topic (e.g., "Tech Innovation Conference")
   - Event Description
   - City location
   - Tentative date
   - Expected participants
   - Budget
   - Venue type

2. **Click "Start Planning"**

3. **Watch Agents Collaborate**: Monitor the agent activity log in real-time

4. **Provide Input if Requested**: Agents may ask for clarifications or preferences

5. **Review Results**: View venue details, marketing strategy, and complete event plan

## 🎯 How It Works

### Agent Workflow

```
User Input → Venue Coordinator → Logistics Manager → Marketing Agent → Complete Event Plan
                    ↓                    ↓                    ↓
              (Search venues)     (Plan catering)     (Create strategy)
                    ↓                    ↓                    ↓
              Tavily Search        Tavily Search       Marketing Report
```

### Agent Responsibilities

1. **Venue Coordinator**:
   - Searches for venues matching criteria
   - Evaluates capacity and amenities
   - Checks availability and pricing
   - Outputs structured JSON with venue details

2. **Logistics Manager**:
   - Plans catering for participant count
   - Arranges necessary equipment
   - Coordinates setup and breakdown
   - Ensures budget compliance

3. **Marketing & Communications Agent**:
   - Develops promotional strategies
   - Identifies target audience channels
   - Creates engagement tactics
   - Generates comprehensive marketing report

### Technical Architecture

- **Backend**: Python HTTP server with CrewAI orchestration
- **Real-Time Streaming**: Server-Sent Events (SSE) for live updates
- **AI Models**: Amazon Nova 2 Lite (via OpenRouter)
- **Web Search**: Tavily API for real-world information
- **Frontend**: Vanilla JavaScript with modern CSS gradients
- **Human-in-the-Loop**: Interactive feedback mechanism

## 🔧 Configuration

### Change AI Model

Edit `backend.py`:

```python
llm = LLM(
    model="openrouter/amazon/nova-2-lite-v1:free",  # Change model here
    api_key=os.getenv("OPENAI_API_KEY"),
    base_url="https://openrouter.ai/api/v1"
)
```

**Available models on OpenRouter:**
- `openrouter/amazon/nova-2-lite-v1:free` (Free, fast)
- `openrouter/anthropic/claude-3-opus` (Most capable)
- `openrouter/openai/gpt-4` (Balanced performance)
- `openrouter/meta-llama/llama-3-70b` (Open source)

### Customize Agent Behavior

Modify agent roles, goals, and backstories in `backend.py`:

```python
venue_coordinator = Agent(
    role="Venue Coordinator",
    goal="Your custom goal here",
    backstory="Your custom backstory here",
    tools=[search_tool, scrape_tool],
    llm=llm
)
```

### Enable/Disable Human Input

Toggle human feedback in tasks:

```python
venue_task = Task(
    description="...",
    human_input=True,  # Set to False to disable
    agent=venue_coordinator
)
```

### Adjust Search Tool Settings

Modify Tavily search parameters:

```python
response = requests.post(
    "https://api.tavily.com/search",
    json={
        "api_key": api_key,
        "query": query,
        "max_results": 5,  # Adjust number of results
        "include_answer": True  # Get AI summary
    }
)
```

## 🐛 Troubleshooting

### Issue: "Could not connect to backend"

**Solution**: Ensure the backend is running on `http://127.0.0.1:8000`

```bash
python backend.py
```

### Issue: "TAVILY_API_KEY not set"

**Solution**: Verify your API key is configured

```bash
echo $TAVILY_API_KEY  # Unix/Mac
echo %TAVILY_API_KEY%  # Windows
```

### Issue: "No module named 'crewai'"

**Solution**: Install all dependencies

```bash
pip install crewai langchain-openai tavily-python beautifulsoup4 requests
```

### Issue: "Search failed" or "Scraping error"

**Solution**: Check your internet connection and API key validity. Tavily free tier has rate limits.

### Issue: Agents not generating files

**Solution**: Ensure the backend has write permissions in the directory. Files are created in the same folder as `backend.py`.

## 📊 API Endpoints

### POST `/generate`

Start event planning process

**Request:**
```json
{
  "event_topic": "Tech Innovation Conference",
  "event_description": "A gathering of tech innovators...",
  "event_city": "San Francisco",
  "tentative_date": "2024-12-15",
  "expected_participants": 500,
  "budget": 20000,
  "venue_type": "Conference Hall"
}
```

**Response:**
```json
{
  "session_id": "1234567890123"
}
```

### GET `/stream/{session_id}`

Connect to real-time event stream (Server-Sent Events)

**Response Stream:**
```
data: {"type": "log", "content": "Agent working..."}
data: {"type": "human_input_request", "prompt": "Question?", "request_id": "123"}
data: {"type": "done", "result": {...}}
```

### POST `/human_input`

Submit human feedback to agents

**Request:**
```json
{
  "session_id": "1234567890123",
  "response": "User's response here"
}
```

## 🎨 Output Examples

### Venue Details (JSON)
```json
{
  "name": "Moscone Center West",
  "address": "800 Howard St, San Francisco, CA 94103",
  "capacity": 3000,
  "booking_status": "Available for specified date"
}
```

### Marketing Report (Markdown)
```markdown
# Marketing Strategy for Tech Innovation Conference

## Target Audience
- Tech professionals aged 25-45
- Startup founders and CTOs
- Venture capitalists

## Promotional Channels
1. LinkedIn targeted ads
2. Tech community partnerships
3. Email campaigns to tech mailing lists

## Engagement Tactics
- Early bird discounts
- Referral incentives
- Speaker announcements
```

## 📝 Example Use Cases

- **Corporate Events**: Team building activities, company celebrations
- **Conferences**: Tech summits, academic conferences, industry expos
- **Weddings**: Venue finding, catering coordination (customize agents)
- **Product Launches**: Venue, media outreach, logistics
- **Workshops**: Small venue finding, equipment planning

## 🎯 Learning Outcomes

This project demonstrates:
- ✅ Multi-agent collaboration and task delegation
- ✅ Real-time streaming architectures with SSE
- ✅ Human-in-the-loop AI systems
- ✅ Tool integration (web search, scraping)
- ✅ Structured output generation (JSON, Markdown)
- ✅ Async task execution
- ✅ Full-stack development (backend + frontend)


## 🙏 Acknowledgments

- [CrewAI](https://www.crewai.io/) - Multi-agent AI framework
- [LangChain](https://www.langchain.com/) - LLM integration tools
- [OpenRouter](https://openrouter.ai/) - Unified AI model API
- [Tavily](https://tavily.com/) - AI-optimized search API
- [DeepLearning.AI](https://www.deeplearning.ai/) - Multi Agent Systems using CrewAI

---

**Project 2/5 from the Multi-Agent Systems learning journey**
