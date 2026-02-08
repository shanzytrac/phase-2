"""
MCP Tools for Database Operations
These tools follow the Model Context Protocol pattern for database operations
"""
from typing import Dict, Any, List, Optional
from sqlalchemy.orm import Session
from src.models import TaskCreate, TaskUpdate
from src import services


class MCPTaskTools:
    """
    MCP-compliant tools for task management operations
    """
    
    @staticmethod
    def create_task_tool(db: Session, user_id: int, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        MCP Tool: Create a new task
        Expected params: {'title': str, 'description': str, 'completed': bool}
        """
        title = params.get('title')
        description = params.get('description', '')
        completed = params.get('completed', False)
        
        if not title:
            return {
                "success": False,
                "error": "Title is required for creating a task"
            }
        
        try:
            task_data = TaskCreate(title=title, description=description, completed=completed)
            task = services.create_task(db=db, task=task_data, owner_id=user_id)
            return {
                "success": True,
                "result": {
                    "id": task.id,
                    "title": task.title,
                    "description": task.description,
                    "completed": task.completed
                }
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }

    @staticmethod
    def get_tasks_tool(db: Session, user_id: int, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        MCP Tool: Get all tasks for a user
        Optional params: {'skip': int, 'limit': int}
        """
        if params is None:
            params = {}
        
        skip = params.get('skip', 0)
        limit = params.get('limit', 100)
        
        try:
            tasks = services.get_tasks(db=db, owner_id=user_id, skip=skip, limit=limit)
            result = [
                {
                    "id": task.id,
                    "title": task.title,
                    "description": task.description,
                    "completed": task.completed
                }
                for task in tasks
            ]
            return {
                "success": True,
                "result": result
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }

    @staticmethod
    def get_task_tool(db: Session, user_id: int, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        MCP Tool: Get a specific task by ID
        Expected params: {'task_id': int}
        """
        task_id = params.get('task_id')
        
        if not task_id:
            return {
                "success": False,
                "error": "task_id is required"
            }
        
        try:
            task = services.get_task(db=db, task_id=task_id)
            
            if not task or task.owner_id != user_id:
                return {
                    "success": False,
                    "error": "Task not found or unauthorized"
                }
            
            return {
                "success": True,
                "result": {
                    "id": task.id,
                    "title": task.title,
                    "description": task.description,
                    "completed": task.completed
                }
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }

    @staticmethod
    def update_task_tool(db: Session, user_id: int, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        MCP Tool: Update a task
        Expected params: {'task_id': int, 'title': str, 'description': str, 'completed': bool}
        """
        task_id = params.get('task_id')
        
        if not task_id:
            return {
                "success": False,
                "error": "task_id is required"
            }
        
        # Check if task exists and belongs to user
        task = services.get_task(db=db, task_id=task_id)
        if not task or task.owner_id != user_id:
            return {
                "success": False,
                "error": "Task not found or unauthorized"
            }
        
        try:
            # Prepare update data
            update_data = {}
            if 'title' in params:
                update_data['title'] = params['title']
            if 'description' in params:
                update_data['description'] = params['description']
            if 'completed' in params:
                update_data['completed'] = params['completed']
            
            task_update = TaskUpdate(**update_data)
            updated_task = services.update_task(db=db, task_id=task_id, task_update=task_update)
            
            if updated_task:
                return {
                    "success": True,
                    "result": {
                        "id": updated_task.id,
                        "title": updated_task.title,
                        "description": updated_task.description,
                        "completed": updated_task.completed
                    }
                }
            else:
                return {
                    "success": False,
                    "error": "Failed to update task"
                }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }

    @staticmethod
    def delete_task_tool(db: Session, user_id: int, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        MCP Tool: Delete a task
        Expected params: {'task_id': int}
        """
        task_id = params.get('task_id')
        
        if not task_id:
            return {
                "success": False,
                "error": "task_id is required"
            }
        
        # Check if task exists and belongs to user
        task = services.get_task(db=db, task_id=task_id)
        if not task or task.owner_id != user_id:
            return {
                "success": False,
                "error": "Task not found or unauthorized"
            }
        
        try:
            success = services.delete_task(db=db, task_id=task_id)
            if success:
                return {
                    "success": True,
                    "result": {"message": f"Task {task_id} deleted successfully"}
                }
            else:
                return {
                    "success": False,
                    "error": "Failed to delete task"
                }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }


class MCPConversationTools:
    """
    MCP-compliant tools for conversation operations
    """
    
    @staticmethod
    def create_conversation_tool(db: Session, user_id: int, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        MCP Tool: Create a new conversation
        Expected params: {'conversation_id': str}
        """
        conversation_id = params.get('conversation_id')
        
        if not conversation_id:
            import uuid
            conversation_id = str(uuid.uuid4())
        
        try:
            conversation = services.create_conversation(db, conversation_id, user_id)
            return {
                "success": True,
                "result": {
                    "id": conversation.id,
                    "user_id": conversation.user_id
                }
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }

    @staticmethod
    def get_conversation_tool(db: Session, user_id: int, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        MCP Tool: Get a specific conversation
        Expected params: {'conversation_id': str}
        """
        conversation_id = params.get('conversation_id')
        
        if not conversation_id:
            return {
                "success": False,
                "error": "conversation_id is required"
            }
        
        try:
            conversation = services.get_conversation(db, conversation_id)
            
            if not conversation or conversation.user_id != user_id:
                return {
                    "success": False,
                    "error": "Conversation not found or unauthorized"
                }
            
            return {
                "success": True,
                "result": {
                    "id": conversation.id,
                    "user_id": conversation.user_id
                }
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }

    @staticmethod
    def get_messages_tool(db: Session, user_id: int, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        MCP Tool: Get messages for a conversation
        Expected params: {'conversation_id': str}
        """
        conversation_id = params.get('conversation_id')
        
        if not conversation_id:
            return {
                "success": False,
                "error": "conversation_id is required"
            }
        
        # Verify conversation belongs to user
        conversation = services.get_conversation(db, conversation_id)
        if not conversation or conversation.user_id != user_id:
            return {
                "success": False,
                "error": "Conversation not found or unauthorized"
            }
        
        try:
            messages = services.get_messages_for_conversation(db, conversation_id)
            result = [
                {
                    "id": msg.id,
                    "role": msg.role,
                    "content": msg.content,
                    "timestamp": msg.timestamp.isoformat()
                }
                for msg in messages
            ]
            return {
                "success": True,
                "result": result
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }

    @staticmethod
    def add_message_tool(db: Session, user_id: int, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        MCP Tool: Add a message to a conversation
        Expected params: {'conversation_id': str, 'role': str, 'content': str}
        """
        conversation_id = params.get('conversation_id')
        role = params.get('role')
        content = params.get('content')
        
        if not all([conversation_id, role, content]):
            return {
                "success": False,
                "error": "conversation_id, role, and content are required"
            }
        
        # Verify conversation belongs to user
        conversation = services.get_conversation(db, conversation_id)
        if not conversation or conversation.user_id != user_id:
            return {
                "success": False,
                "error": "Conversation not found or unauthorized"
            }
        
        from src.models import MessageCreate
        
        try:
            message_data = MessageCreate(
                conversation_id=conversation_id,
                role=role,
                content=content
            )
            message = services.create_message(db, message_data)
            return {
                "success": True,
                "result": {
                    "id": message.id,
                    "conversation_id": message.conversation_id,
                    "role": message.role,
                    "content": message.content,
                    "timestamp": message.timestamp.isoformat()
                }
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }