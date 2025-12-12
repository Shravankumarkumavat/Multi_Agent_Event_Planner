import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from crewai import Agent, Task, Crew
from langchain_openai import ChatOpenAI as LLM
from crewai_tools import BaseTool
import os
import sys
import threading
import queue
import time
from pydantic import BaseModel, Field
from typing import Type
import requests

os.environ["OPENAI_API_KEY"] = "your_openrouter_api_key_here"
os.environ["TAVILY_API_KEY"] = "your_tavily_api_key_here"


# Initialize LLM using new CrewAI LLM wrapper
llm = LLM(
    model="openrouter/amazon/nova-2-lite-v1:free",
    api_key=os.getenv("OPENAI_API_KEY"),
    base_url="https://openrouter.ai/api/v1"
)

# Create custom Tavily search tool
class TavilySearchTool(BaseTool):
    name: str = "Tavily Search"
    description: str = "Search the web for information using Tavily API"
    
    def _run(self, query: str) -> str:
        """Search the web using Tavily API"""
        api_key = os.getenv("TAVILY_API_KEY")
        if not api_key:
            return "Error: TAVILY_API_KEY not set"
        
        try:
            response = requests.post(
                "https://api.tavily.com/search",
                json={
                    "api_key": api_key,
                    "query": query,
                    "max_results": 5,
                    "include_answer": True
                },
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                results = []
                
                if data.get('answer'):
                    results.append(f"Summary: {data['answer']}")
                
                for result in data.get('results', [])[:3]:
                    results.append(f"- {result['title']}: {result['content'][:200]}...")
                
                return "\n".join(results) if results else "No results found"
            else:
                return f"Search failed with status {response.status_code}"
        except Exception as e:
            return f"Search error: {str(e)}"

# Create simple scrape tool
class SimpleScrapeToolClass(BaseTool):
    name: str = "Web Scraper"
    description: str = "Scrape content from a webpage URL"
    
    def _run(self, url: str) -> str:
        """Scrape a webpage"""
        try:
            response = requests.get(url, timeout=10, headers={'User-Agent': 'Mozilla/5.0'})
            if response.status_code == 200:
                from bs4 import BeautifulSoup
                soup = BeautifulSoup(response.text, 'html.parser')
                text = soup.get_text(separator=' ', strip=True)
                return text[:2000]  # Return first 2000 chars
            return f"Failed to scrape: Status {response.status_code}"
        except Exception as e:
            return f"Scraping error: {str(e)}"

# Initialize tools
search_tool = TavilySearchTool()
scrape_tool = SimpleScrapeToolClass()

# Define Pydantic model for venue details
class VenueDetails(BaseModel):
    name: str = Field(..., description="Name of the venue")
    address: str = Field(..., description="Full address of the venue")
    capacity: int = Field(..., description="Maximum capacity of the venue")
    booking_status: str = Field(..., description="Current booking status")

# Agent 1: Venue Coordinator
venue_coordinator = Agent(
    role="Venue Coordinator",
    goal="Identify and book an appropriate venue based on event requirements",
    tools=[search_tool, scrape_tool],
    verbose=True,
    llm=llm,
    backstory=(
        "With a keen sense of space and understanding of event logistics, "
        "you excel at finding and securing the perfect venue that fits "
        "the event's theme, size, and budget constraints."
    )
)

# Agent 2: Logistics Manager
logistics_manager = Agent(
    role='Logistics Manager',
    goal="Manage all logistics for the event including catering and equipment",
    tools=[search_tool, scrape_tool],
    verbose=True,
    llm=llm,
    backstory=(
        "Organized and detail-oriented, you ensure that every logistical "
        "aspect of the event from catering to equipment setup is flawlessly "
        "executed to create a seamless experience."
    )
)

# Agent 3: Marketing and Communications Agent
marketing_communications_agent = Agent(
    role="Marketing and Communications Agent",
    goal="Effectively market the event and communicate with participants",
    tools=[search_tool, scrape_tool],
    verbose=True,
    llm=llm,
    backstory=(
        "Creative and communicative, you craft compelling messages and "
        "engage with potential attendees to maximize event exposure and participation."
    )
)


# Custom stdout/stderr wrapper for streaming
class StreamCapture:
    def __init__(self, log_queue):
        self.log_queue = log_queue
        self.buffer = ""
    
    def write(self, text):
        self.buffer += text
        if '\n' in text:
            lines = self.buffer.split('\n')
            for line in lines[:-1]:
                if line.strip():
                    self.log_queue.put({'type': 'log', 'content': line + '\n'})
            self.buffer = lines[-1]
    
    def flush(self):
        if self.buffer.strip():
            self.log_queue.put({'type': 'log', 'content': self.buffer + '\n'})
            self.buffer = ""


# Store active streams
active_streams = {}


class EventPlannerAPI(BaseHTTPRequestHandler):
    
    def do_GET(self):
        if self.path.startswith('/stream/'):
            # Extract session ID
            session_id = self.path.split('/')[-1]
            
            if session_id not in active_streams:
                self.send_response(404)
                self.end_headers()
                return
            
            # Setup SSE
            self.send_response(200)
            self.send_header('Content-Type', 'text/event-stream')
            self.send_header('Cache-Control', 'no-cache')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            
            stream_data = active_streams[session_id]
            log_queue = stream_data['queue']
            
            try:
                while True:
                    try:
                        # Get message with timeout
                        message = log_queue.get(timeout=1)
                        
                        if message['type'] == 'done':
                            # Send final result
                            data = f"data: {json.dumps(message)}\n\n"
                            self.wfile.write(data.encode())
                            break
                        
                        # Send message (log or human_input_request)
                        data = f"data: {json.dumps(message)}\n\n"
                        self.wfile.write(data.encode())
                        self.wfile.flush()
                        
                    except queue.Empty:
                        # Keep connection alive
                        self.wfile.write(b': keepalive\n\n')
                        self.wfile.flush()
                        
            except (BrokenPipeError, ConnectionResetError):
                pass
            finally:
                # Cleanup
                if session_id in active_streams:
                    del active_streams[session_id]
        else:
            self.send_response(404)
            self.end_headers()

    def do_POST(self):
        if self.path == '/generate':
            content_len = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_len).decode("utf-8")
            data = json.loads(post_data)
            
            event_details = {
                'event_topic': data.get('event_topic', ''),
                'event_description': data.get('event_description', ''),
                'event_city': data.get('event_city', ''),
                'tentative_date': data.get('tentative_date', ''),
                'expected_participants': int(data.get('expected_participants', 100)),
                'budget': int(data.get('budget', 10000)),
                'venue_type': data.get('venue_type', 'Conference Hall')
            }
            
            # Generate unique session ID
            session_id = str(int(time.time() * 1000))
            log_queue = queue.Queue()
            
            active_streams[session_id] = {
                'queue': log_queue,
                'result': {},
                'human_input_queue': queue.Queue()
            }
            
            # Start CrewAI in background thread
            def run_crew():
                old_stdout = sys.stdout
                old_stderr = sys.stderr
                
                stream_capture = StreamCapture(log_queue)
                sys.stdout = stream_capture
                sys.stderr = stream_capture
                
                try:
                    # Create tasks with human input
                    venue_task = Task(
                        description=(
                            f"Find a venue in {event_details['event_city']} "
                            f"that meets criteria for {event_details['event_topic']}. "
                            f"The venue should accommodate {event_details['expected_participants']} people "
                            f"and fit within a budget of {event_details['budget']} rupees."
                        ),
                        expected_output="All the details of a specifically chosen venue you found to accommodate the event.",
                        human_input=True,
                        output_pydantic=VenueDetails,
                        output_file="venue_details.json",
                        agent=venue_coordinator
                    )
                    
                    logistics_task = Task(
                        description=(
                            f"Coordinate catering and equipment for an event "
                            f"with {event_details['expected_participants']} participants "
                            f"on {event_details['tentative_date']}. "
                            f"Budget is ${event_details['budget']}."
                        ),
                        expected_output="Confirmation of all logistics arrangements including catering and equipment setup.",
                        human_input=True,
                        agent=logistics_manager
                    )
                    
                    marketing_task = Task(
                        description=(
                            f"Promote the {event_details['event_topic']} "
                            f"aiming to engage at least {event_details['expected_participants']} potential attendees. "
                            f"Event description: {event_details['event_description']}"
                        ),
                        expected_output="Report on marketing activities and attendee engagement formatted as markdown.",
                        output_file="marketing_report.md",
                        agent=marketing_communications_agent
                    )
                    
                    # Create crew
                    event_management_crew = Crew(
                        agents=[venue_coordinator, logistics_manager, marketing_communications_agent],
                        tasks=[venue_task, logistics_task, marketing_task],
                        verbose=True
                    )
                    
                    # Custom input function that requests from frontend
                    def custom_input(prompt):
                        request_id = str(int(time.time() * 1000))
                        # Send request to frontend
                        log_queue.put({
                            'type': 'human_input_request',
                            'request_id': request_id,
                            'prompt': str(prompt)
                        })
                        
                        # Wait for response with timeout
                        response_queue = active_streams[session_id]['human_input_queue']
                        try:
                            response = response_queue.get(timeout=300)  # 5 min timeout
                            return str(response)
                        except queue.Empty:
                            return "No response provided"
                    
                    # Monkey patch the input function
                    import builtins
                    original_input = builtins.input
                    builtins.input = custom_input
                    
                    print(f"Starting crew kickoff for session {session_id}...")
                    
                    # Run the crew
                    result = event_management_crew.kickoff(inputs=event_details)
                    
                    # Restore original input
                    builtins.input = original_input
                    
                    # Prepare results
                    results = {
                        'main_output': str(result),
                        'venue_details': None,
                        'marketing_report': None
                    }
                    
                    # Try to read generated files
                    try:
                        with open('venue_details.json', 'r') as f:
                            results['venue_details'] = json.load(f)
                    except:
                        pass
                    
                    try:
                        with open('marketing_report.md', 'r') as f:
                            results['marketing_report'] = f.read()
                    except:
                        pass
                    
                    active_streams[session_id]['result'] = results
                    
                except Exception as e:
                    import traceback
                    error_msg = traceback.format_exc()
                    active_streams[session_id]['result'] = {
                        'error': f"Error: {str(e)}",
                        'main_output': f"Error: {str(e)}\n\n{error_msg}"
                    }
                finally:
                    sys.stdout = old_stdout
                    sys.stderr = old_stderr
                    stream_capture.flush()
                    log_queue.put({'type': 'done', 'result': active_streams[session_id]['result']})
            
            thread = threading.Thread(target=run_crew)
            thread.daemon = True
            thread.start()
            
            # Return session ID
            self._send_json({"session_id": session_id})
            
        elif self.path == '/human_input':
            # Handle human input response
            content_len = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_len).decode("utf-8")
            data = json.loads(post_data)
            
            session_id = data.get('session_id')
            response = data.get('response', '')
            
            print(f"Received human input for session {session_id}: {response}")
            
            if session_id in active_streams:
                # Put response in queue
                active_streams[session_id]['human_input_queue'].put(response)
                # Also log it
                active_streams[session_id]['queue'].put({
                    'type': 'log',
                    'content': f"[Human Input Received]: {response}\n"
                })
                self._send_json({"status": "ok"})
            else:
                print(f"Session {session_id} not found in active_streams")
                self._send_json({"error": "Invalid session"}, 404)
        else:
            self._send_json({"error": "Invalid route"}, 404)

    def _send_json(self, data, status=200):
        response = json.dumps(data).encode('utf-8')
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(response)

    def do_OPTIONS(self):
        self.send_response(200, "ok")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()


print("=" * 60)
print("Event Planner Backend running on http://127.0.0.1:8000/")
print("=" * 60)
print("Required environment variables:")
print("  - OPENAI_API_KEY (OpenRouter API key)")
print("  - TAVILY_API_KEY (Tavily API key)")
print("=" * 60)
server = HTTPServer(("127.0.0.1", 8000), EventPlannerAPI)
server.serve_forever()