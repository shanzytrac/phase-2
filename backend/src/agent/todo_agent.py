"""
AI Agent for Todo Management
This agent uses OpenAI's API to process natural language requests and
invokes MCP tools for database operations.
"""
from typing import Dict, Any, List
import os
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
from langchain.agents import AgentExecutor, create_openai_functions_agent
from langchain.tools import tool
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from sqlalchemy.orm import Session

from src.mcp_tools import MCPTaskTools, MCPConversationTools
from auth import decode_access_token


class TodoAgent:
    def __init__(self):
        # Initialize the LLM
        self.llm = ChatOpenAI(
            model="gpt-3.5-turbo", 
            temperature=0,
            api_key=os.getenv("OPENAI_API_KEY")
        )
    
    def process_request(self, message: str, db: Session, token: str, chat_history: List[Dict[str, str]] = None) -> str:
        """
        Process a natural language request using the agent.
        Args:
            message: The user's natural language request
            db: Database session
            token: JWT token for user identification
            chat_history: Previous conversation history
        Returns:
            The agent's response as a string
        """
        # Decode the token to get user ID
        user_id = decode_access_token(token)
        
        # Define tools that the agent can use with proper database access
        tools = [
            self._create_task_tool(db, user_id),
            self._get_tasks_tool(db, user_id),
            self._get_task_tool(db, user_id),
            self._update_task_tool(db, user_id),
            self._delete_task_tool(db, user_id),
            self._get_messages_tool(db, user_id),
            self._add_message_tool(db, user_id)
        ]
        
        # Create the agent with the tools
        agent = create_openai_functions_agent(self.llm, tools, self._create_prompt())
        agent_executor = AgentExecutor(agent=agent, tools=tools, verbose=True)
        
        # Format chat history for the LLM
        formatted_history = []
        if chat_history:
            for msg in chat_history:
                if msg["role"] == "user":
                    formatted_history.append(HumanMessage(content=msg["message"]))
                elif msg["role"] == "assistant":
                    formatted_history.append(SystemMessage(content=msg["message"]))
        
        # Prepare inputs for the agent executor
        inputs = {
            "input": message,
            "chat_history": formatted_history
        }
        
        # Execute the agent
        response = agent_executor.invoke(inputs)
        return response["output"]
    
    def _create_prompt(self):
        """Create the prompt for the agent"""
        system_message = """
        You are an AI assistant that helps users manage their tasks.
        You can create, read, update, and delete tasks.
        Always respond in a friendly and helpful way.
        Use the available tools to perform database operations.
        """
        
        return ChatPromptTemplate.from_messages([
            ("system", system_message),
            MessagesPlaceholder(variable_name="chat_history", optional=True),
            ("human", "{input}"),
            MessagesPlaceholder(variable_name="agent_scratchpad")
        ])
    
    def _create_task_tool(self, db: Session, user_id: int):
        """Create a tool for creating tasks"""
        @tool("create-task")
        def create_task_impl(title: str, description: str = "", completed: bool = False) -> Dict[str, Any]:
            """
            Create a new task with the given title, description, and completion status.
            Args:
                title: The title of the task (required)
                description: The description of the task (optional)
                completed: Whether the task is completed (optional, defaults to False)
            """
            params = {"title": title, "description": description, "completed": completed}
            return MCPTaskTools.create_task_tool(db, user_id, params)
        
        return create_task_impl
    
    def _get_tasks_tool(self, db: Session, user_id: int):
        """Create a tool for getting tasks"""
        @tool("get-tasks")
        def get_tasks_impl(skip: int = 0, limit: int = 100) -> Dict[str, Any]:
            """
            Get all tasks for the current user.
            Args:
                skip: Number of tasks to skip (for pagination)
                limit: Maximum number of tasks to return (for pagination)
            """
            params = {"skip": skip, "limit": limit}
            return MCPTaskTools.get_tasks_tool(db, user_id, params)
        
        return get_tasks_impl
    
    def _get_task_tool(self, db: Session, user_id: int):
        """Create a tool for getting a specific task"""
        @tool("get-task")
        def get_task_impl(task_id: int) -> Dict[str, Any]:
            """
            Get a specific task by its ID.
            Args:
                task_id: The ID of the task to retrieve
            """
            params = {"task_id": task_id}
            return MCPTaskTools.get_task_tool(db, user_id, params)
        
        return get_task_impl
    
    def _update_task_tool(self, db: Session, user_id: int):
        """Create a tool for updating tasks"""
        @tool("update-task")
        def update_task_impl(task_id: int, title: str = None, description: str = None, completed: bool = None) -> Dict[str, Any]:
            """
            Update an existing task.
            Args:
                task_id: The ID of the task to update
                title: New title for the task (optional)
                description: New description for the task (optional)
                completed: New completion status for the task (optional)
            """
            params = {"task_id": task_id}
            if title is not None:
                params["title"] = title
            if description is not None:
                params["description"] = description
            if completed is not None:
                params["completed"] = completed
            return MCPTaskTools.update_task_tool(db, user_id, params)
        
        return update_task_impl
    
    def _delete_task_tool(self, db: Session, user_id: int):
        """Create a tool for deleting tasks"""
        @tool("delete-task")
        def delete_task_impl(task_id: int) -> Dict[str, Any]:
            """
            Delete a task by its ID.
            Args:
                task_id: The ID of the task to delete
            """
            params = {"task_id": task_id}
            return MCPTaskTools.delete_task_tool(db, user_id, params)
        
        return delete_task_impl
    
    def _get_messages_tool(self, db: Session, user_id: int):
        """Create a tool for getting messages"""
        @tool("get-messages")
        def get_messages_impl(conversation_id: str) -> Dict[str, Any]:
            """
            Get all messages in a conversation.
            Args:
                conversation_id: The ID of the conversation
            """
            params = {"conversation_id": conversation_id}
            return MCPConversationTools.get_messages_tool(db, user_id, params)
        
        return get_messages_impl
    
    def _add_message_tool(self, db: Session, user_id: int):
        """Create a tool for adding messages"""
        @tool("add-message")
        def add_message_impl(conversation_id: str, role: str, content: str) -> Dict[str, Any]:
            """
            Add a message to a conversation.
            Args:
                conversation_id: The ID of the conversation
                role: The role of the message sender ('user' or 'assistant')
                content: The content of the message
            """
            params = {"conversation_id": conversation_id, "role": role, "content": content}
            return MCPConversationTools.add_message_tool(db, user_id, params)
        
        return add_message_impl