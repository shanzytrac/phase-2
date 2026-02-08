# Data Model: AI Chat Agent & Integration

## Overview
This document defines the data structures and relationships for the AI Chat Agent & Integration feature.

## Entities

### Conversation
Represents a continuous interaction thread between a user and the AI agent, containing metadata and message history.

**Fields**:
- `id` (String/UUID): Unique identifier for the conversation
- `user_id` (Integer): Reference to the user who owns this conversation
- `created_at` (DateTime): Timestamp when the conversation was initiated
- `updated_at` (DateTime): Timestamp when the conversation was last updated

**Relationships**:
- One-to-many with Message (one conversation has many messages)
- Many-to-one with User (many conversations belong to one user)

### Message
Represents individual exchanges within a conversation, including content, timestamp, and sender role.

**Fields**:
- `id` (Integer): Unique identifier for the message
- `conversation_id` (String/UUID): Reference to the conversation this message belongs to
- `role` (String): Sender role ("user" or "assistant")
- `content` (Text): The actual message content
- `timestamp` (DateTime): When the message was sent

**Relationships**:
- Many-to-one with Conversation (many messages belong to one conversation)

### Task
Represents user-defined todo items with properties like title, description, completion status, and ownership.

**Fields**:
- `id` (Integer): Unique identifier for the task
- `title` (String): Brief title of the task (max 255 characters)
- `description` (Text): Detailed description of the task (optional)
- `completed` (Boolean): Whether the task is completed (default: false)
- `owner_id` (Integer): Reference to the user who owns this task
- `created_at` (DateTime): Timestamp when the task was created
- `updated_at` (DateTime): Timestamp when the task was last updated

**Relationships**:
- Many-to-one with User (many tasks belong to one user)

### User
Represents system users with authentication and authorization details.

**Fields**:
- `id` (Integer): Unique identifier for the user
- `email` (String): User's email address (unique, max 255 characters)
- `hashed_password` (String): Hashed password for authentication (max 255 characters)
- `is_active` (Boolean): Whether the account is active (default: true)
- `created_at` (DateTime): Timestamp when the user account was created
- `updated_at` (DateTime): Timestamp when the user account was last updated

**Relationships**:
- One-to-many with Conversation (one user has many conversations)
- One-to-many with Task (one user has many tasks)

## Validation Rules

### Conversation Validation
- Must have a valid user_id
- ID must be a valid UUID format
- Cannot have more than 1000 messages (to prevent excessive memory usage)

### Message Validation
- Content must not exceed 5000 characters
- Role must be either "user" or "assistant"
- Must belong to a valid conversation

### Task Validation
- Title must be between 1 and 255 characters
- Description must not exceed 500 characters
- Owner_id must reference a valid user

### User Validation
- Email must be a valid email format and unique
- Password must meet minimum security requirements (handled during authentication)

## State Transitions

### Task State Transitions
- `incomplete` → `completed`: When user marks task as done
- `completed` → `incomplete`: When user unmarks task as done

### Message State Transitions
- `created` → `sent`: When message is successfully processed by the system
- `sent` → `read`: When user views the message (if read receipts are implemented)

## Indexes

### Conversation Table
- Index on `user_id` for efficient user-based queries
- Index on `id` for primary key lookups

### Message Table
- Index on `conversation_id` for efficient conversation-based queries
- Index on `timestamp` for chronological ordering
- Composite index on `(conversation_id, timestamp)` for efficient retrieval of conversation history

### Task Table
- Index on `owner_id` for efficient user-based queries
- Index on `completed` for filtering completed/incomplete tasks
- Index on `id` for primary key lookups