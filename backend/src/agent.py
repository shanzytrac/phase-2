"""
AI Agent for Todo Management
This agent uses OpenAI's API to process natural language requests and
invokes MCP tools for database operations.
"""
from typing import Dict, Any, List
import json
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
        
        # Define tools that the agent can use
        self.tools = [
            self._create_task_tool,
            self._get_tasks_tool,
            self._get_task_tool,
            self._update_task_tool,
            self._delete_task_tool,
            self._get_messages_tool,
            self._add_message_tool
        ]
        
        # Create the agent
        self.agent_executor = self._create_agent()
    
    def _create_agent(self):
        """Create the LangChain agent with tools and prompt"""
        # Define the system message
        system_message = """
        You are an AI assistant that helps users manage their tasks.
        You can create, read, update, and delete tasks.
        Always respond in a friendly and helpful way.
        Use the available tools to perform database operations.
        """
        
        # Create the prompt
        prompt = ChatPromptTemplate.from_messages([
            ("system", system_message),
            MessagesPlaceholder(variable_name="chat_history", optional=True),
            ("human", "{input}"),
            MessagesPlaceholder(variable_name="agent_scratchpad")
        ])
        
        # Create the agent
        agent = create_openai_functions_agent(self.llm, self.tools, prompt)
        agent_executor = AgentExecutor(agent=agent, tools=self.tools, verbose=True)
        
        return agent_executor
    
    @tool("create-task")
    def _create_task_tool(self, title: str, description: str = "", completed: bool = False) -> Dict[str, Any]:
        """
        Create a new task with the given title, description, and completion status.
        Args:
            title: The title of the task (required)
            description: The description of the task (optional)
            completed: Whether the task is completed (optional, defaults to False)
        """
        # This function will be called with db and token from the main processing function
        # For now, we'll return a placeholder that will be replaced in the actual call
        return {"error": "This tool requires db session and token. Use the main process method."}
    
    @tool("get-tasks")
    def _get_tasks_tool(self, skip: int = 0, limit: int = 100) -> Dict[str, Any]:
        """
        Get all tasks for the current user.
        Args:
            skip: Number of tasks to skip (for pagination)
            limit: Maximum number of tasks to return (for pagination)
        """
        return {"error": "This tool requires db session and token. Use the main process method."}
    
    @tool("get-task")
    def _get_task_tool(self, task_id: int) -> Dict[str, Any]:
        """
        Get a specific task by its ID.
        Args:
            task_id: The ID of the task to retrieve
        """
        return {"error": "This tool requires db session and token. Use the main process method."}
    
    @tool("update-task")
    def _update_task_tool(self, task_id: int, title: str = None, description: str = None, completed: bool = None) -> Dict[str, Any]:
        """
        Update an existing task.
        Args:
            task_id: The ID of the task to update
            title: New title for the task (optional)
            description: New description for the task (optional)
            completed: New completion status for the task (optional)
        """
        return {"error": "This tool requires db session and token. Use the main process method."}
    
    @tool("delete-task")
    def _delete_task_tool(self, task_id: int) -> Dict[str, Any]:
        """
        Delete a task by its ID.
        Args:
            task_id: The ID of the task to delete
        """
        return {"error": "This tool requires db session and token. Use the main process method."}
    
    @tool("get-messages")
    def _get_messages_tool(self, conversation_id: str) -> Dict[str, Any]:
        """
        Get all messages in a conversation.
        Args:
            conversation_id: The ID of the conversation
        """
        return {"error": "This tool requires db session and token. Use the main process method."}
    
    @tool("add-message")
    def _add_message_tool(self, conversation_id: str, role: str, content: str) -> Dict[str, Any]:
        """
        Add a message to a conversation.
        Args:
            conversation_id: The ID of the conversation
            role: The role of the message sender ('user' or 'assistant')
            content: The content of the message
        """
        return {"error": "This tool requires db session and token. Use the main process method."}
    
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
        
        # Prepare custom tool implementations that have access to db and token
        def create_task_custom(title: str, description: str = "", completed: bool = False):
            params = {"title": title, "description": description, "completed": completed}
            return MCPTaskTools.create_task_tool(db, user_id, params)
        
        def get_tasks_custom(skip: int = 0, limit: int = 100):
            params = {"skip": skip, "limit": limit}
            return MCPTaskTools.get_tasks_tool(db, user_id, params)
        
        def get_task_custom(task_id: int):
            params = {"task_id": task_id}
            return MCPTaskTools.get_task_tool(db, user_id, params)
        
        def update_task_custom(task_id: int, title: str = None, description: str = None, completed: bool = None):
            params = {"task_id": task_id}
            if title is not None:
                params["title"] = title
            if description is not None:
                params["description"] = description
            if completed is not None:
                params["completed"] = completed
            return MCPTaskTools.update_task_tool(db, user_id, params)
        
        def delete_task_custom(task_id: int):
            params = {"task_id": task_id}
            return MCPTaskTools.delete_task_tool(db, user_id, params)
        
        def get_messages_custom(conversation_id: str):
            params = {"conversation_id": conversation_id}
            return MCPConversationTools.get_messages_tool(db, user_id, params)
        
        def add_message_custom(conversation_id: str, role: str, content: str):
            params = {"conversation_id": conversation_id, "role": role, "content": content}
            return MCPConversationTools.add_message_tool(db, user_id, params)
        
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
        
        # Temporarily replace the tools with custom implementations
        original_tools = self.tools[:]
        
        # For simplicity in this implementation, we'll bypass the agent and directly process the request
        # In a real implementation, we would integrate with the agent properly
        return self._direct_process_request(message, create_task_custom, get_tasks_custom, 
                                          get_task_custom, update_task_custom, delete_task_custom,
                                          get_messages_custom, add_message_custom)
    
    def _direct_process_request(self, message: str, create_task_fn, get_tasks_fn, 
                               get_task_fn, update_task_fn, delete_task_fn,
                               get_messages_fn, add_message_fn) -> str:
        """
        Directly process the request without using the agent (for now).
        This is a simplified implementation that will be replaced with proper agent integration.
        """
        message_lower = message.lower()
        
        # Handle creating tasks
        if any(keyword in message_lower for keyword in ["add", "create", "new", "make"]):
            import re
            title_match = re.search(r'"([^"]*)"', message) or re.search(r"'([^']*)'", message)
            if title_match:
                title = title_match.group(1)
                description = None
                # Look for description after "with description" or similar
                desc_match = re.search(r'(?:with description|description:)\s*(.*)', message, re.IGNORECASE)
                if desc_match:
                    description = desc_match.group(1).strip()
                
                result = create_task_fn(title=title, description=description or "")
                if result["success"]:
                    return f"Created task: {result['result']['title']}"
                else:
                    return f"Error creating task: {result['error']}"
            else:
                return "I didn't understand the task you want to create. Please specify the task title in quotes."
        
        # Handle listing tasks
        elif any(keyword in message_lower for keyword in ["list", "show", "view", "all", "my"]):
            result = get_tasks_fn()
            if result["success"]:
                tasks = result["result"]
                if not tasks:
                    return "You have no tasks."
                task_list = "\n".join([f"- {task['id']}: {task['title']} ({'completed' if task['completed'] else 'pending'})" for task in tasks])
                return f"Your tasks:\n{task_list}"
            else:
                return f"Error retrieving tasks: {result['error']}"
        
        # Handle updating tasks
        elif any(keyword in message_lower for keyword in ["update", "change", "modify", "complete", "finish"]):
            import re
            # Look for task ID and what to update
            id_match = re.search(r'\bid\s*(\d+)\b', message) or re.search(r'#(\d+)', message)
            if id_match:
                task_id = int(id_match.group(1))
                
                # Check if it's about completing the task
                if any(comp_word in message_lower for comp_word in ["complete", "finish", "done"]):
                    result = update_task_fn(task_id=task_id, completed=True)
                    if result["success"]:
                        return f"Marked task '{result['result']['title']}' as completed."
                    else:
                        return f"Error updating task: {result['error']}"
                
                # Look for title update
                title_match = re.search(r'"([^"]*)"', message)
                if title_match:
                    title = title_match.group(1)
                    result = update_task_fn(task_id=task_id, title=title)
                    if result["success"]:
                        return f"Updated task {task_id} to: {result['result']['title']}"
                    else:
                        return f"Error updating task: {result['error']}"
                
                # Just update without specific field means toggle completion
                result = update_task_fn(task_id=task_id, completed=True)
                if result["success"]:
                    return f"Updated task {task_id}."
                else:
                    return f"Error updating task: {result['error']}"
            else:
                return "Please specify the task ID (e.g., 'update task 1' or 'task #1')."
        
        # Handle deleting tasks
        elif any(keyword in message_lower for keyword in ["delete", "remove", "cancel"]):
            import re
            id_match = re.search(r'\bid\s*(\d+)\b', message) or re.search(r'#(\d+)', message)
            if id_match:
                task_id = int(id_match.group(1))
                result = delete_task_fn(task_id=task_id)
                if result["success"]:
                    return f"Deleted task {task_id}."
                else:
                    return f"Error deleting task: {result['error']}"
            else:
                return "Please specify the task ID to delete (e.g., 'delete task 1' or 'delete #1')."
        
        # Default response
        else:
            return "I can help you manage your tasks. You can ask me to create, list, update, or delete tasks."