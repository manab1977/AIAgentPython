from contextlib import asynccontextmanager
from typing import Optional
from agno.agent import Agent
from agno.models.google import Gemini
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from utils import get_embedding_model, ingest_stories, get_method_to_search_inqdrant


load_dotenv()
import os
work_dir = os.getcwd()
stories_dir = os.path.join(work_dir, 'stories')
list_of_stories= os.listdir(stories_dir)

stories=[]
for story in list_of_stories:
    full_path = os.path.join(stories_dir, story)
    with open(full_path, 'r', encoding='utf-8') as f:
        stories.append(f.read())

COLLECTION_NAME= "testing"

class UserMessage(BaseModel):
    message: str = Field(min_length=5)
    conversation_id: Optional[str] = Field(None, description="Conversation ID is optional")

@asynccontextmanager
async def lifespan(app:FastAPI):
    get_embedding_model()
    ingest_stories(stories = stories, collection_name= COLLECTION_NAME)
    yield

app = FastAPI(lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],            # List of allowed origins
    allow_credentials=True,
    allow_methods=["*"],              # Allow all HTTP methods
    allow_headers=["*"],              # Allow all headers
)

@app.post("/conversation")
def have_conversations(userMessage: UserMessage):
    if not userMessage.conversation_id:
        import uuid
        userMessage.conversation_id = str(uuid.uuid4())

    #OPEN_API_KEY=os.getenv('OPEN_API_KEY')
    #chat_model = OpenAIChat(id="gpt-4o", api_key=OPEN_API_KEY)

    API_KEY = os.getenv("GEMINI_API_KEY")
    chat_model = Gemini(id='gemini-2.5-flash', api_key=API_KEY)
    agent= Agent(model=chat_model, telemetry=False, debug_mode=True,
                 show_tool_calls=True, instructions="You are a helpfull agent",markdown=True,
                 session_id= userMessage.conversation_id,
                 tools=[get_method_to_search_inqdrant(COLLECTION_NAME)]
                 )
    response= agent.run(userMessage.message)
    #print(response.content)
    return {"response": response.content, "conversation_id": userMessage.conversation_id}



if __name__=="__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)