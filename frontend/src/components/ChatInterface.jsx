
import React, { useState, useEffect, useRef } from 'react';
import { ChatContainer, MessageList, Message, MessageInput, Avatar } from '@chatscope/chat-ui-kit-react';
import '@chatscope/chat-ui-kit-styles/dist/default/styles.min.css';
import { chatApi } from '../services/chatApi';
import { authService } from '../services/authService';

const ChatInterface = () => {
  const [messages, setMessages] = useState([]);
  const [inputValue, setInputValue] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [currentConversationId, setCurrentConversationId] = useState(null);
  const messageListRef = useRef(null);

  // Function to initialize the conversation
  useEffect(() => {
    // Check if user is authenticated
    if (!authService.isAuthenticated()) {
      // If not authenticated, show a message prompting to log in
      setMessages([
        {
          id: 1,
          message: "Please log in to use the AI assistant. Visit the login page to get started.",
          sender: "assistant",
          timestamp: new Date()
        }
      ]);
      return;
    }

    // Check if there's a conversation ID in localStorage
    const savedConversationId = localStorage.getItem('currentConversationId');
    const savedMessages = localStorage.getItem('conversationMessages');

    if (savedConversationId) {
      setCurrentConversationId(savedConversationId);
      if (savedMessages) {
        setMessages(JSON.parse(savedMessages));
      } else {
        // If there's a conversation ID but no messages, fetch the history
        fetchConversationHistory(savedConversationId);
      }
    } else {
      // Start with a welcome message if no existing conversation
      setMessages([
        {
          id: 1,
          message: "Hello! I'm your AI assistant for managing your todos. How can I help you today?",
          sender: "assistant",
          timestamp: new Date()
        }
      ]);
    }
  }, []);

  // Function to fetch conversation history
  const fetchConversationHistory = async (conversationId) => {
    try {
      const response = await chatApi.getConversationHistory(conversationId);
      if (response.messages && response.messages.length > 0) {
        // Convert the API response to our internal format
        const formattedMessages = response.messages.map((msg, index) => ({
          id: index + 1,
          message: msg.message,
          sender: msg.role,
          timestamp: new Date()
        }));
        setMessages(formattedMessages);
      }
    } catch (error) {
      console.error('Error fetching conversation history:', error);
      // Start with a welcome message if history fetch fails
      setMessages([
        {
          id: 1,
          message: "Hello! I'm your AI assistant for managing your todos. How can I help you today?",
          sender: "assistant",
          timestamp: new Date()
        }
      ]);
    }
  };

  // Function to scroll to bottom of messages
  useEffect(() => {
    if (messageListRef.current) {
      messageListRef.current.scrollTop = messageListRef.current.scrollHeight;
    }
  }, [messages]);

  // Save messages to localStorage whenever they change
  useEffect(() => {
    localStorage.setItem('conversationMessages', JSON.stringify(messages));
  }, [messages]);

  // Save conversation ID to localStorage whenever it changes
  useEffect(() => {
    if (currentConversationId) {
      localStorage.setItem('currentConversationId', currentConversationId);
    }
  }, [currentConversationId]);

  // Function to handle sending messages
  const handleSend = async () => {
    if (!inputValue.trim()) return;

    // Check if user is authenticated
    if (!authService.isAuthenticated()) {
      setMessages(prev => [
        ...prev,
        {
          id: prev.length + 1,
          message: "Please log in to use the AI assistant. Visit the login page to get started.",
          sender: "assistant",
          timestamp: new Date()
        }
      ]);
      return;
    }

    // Add user message to the list
    const userMessage = {
      id: messages.length + 1,
      message: inputValue,
      sender: "user",
      timestamp: new Date()
    };

    setMessages(prev => [...prev, userMessage]);
    setInputValue('');
    setIsLoading(true);

    try {
      // Call the chat API service to get AI response
      const response = await chatApi.sendMessage(inputValue, currentConversationId);

      // Update the conversation ID if it's the first message
      if (!currentConversationId) {
        setCurrentConversationId(response.conversation_id);
      }

      const aiMessage = {
        id: messages.length + 2,
        message: response.response,
        sender: "assistant",
        timestamp: new Date()
      };
      setMessages(prev => [...prev, aiMessage]);
    } catch (error) {
      console.error('Error sending message:', error);
      const errorMessage = {
        id: messages.length + 2,
        message: "Sorry, I encountered an error connecting to the server. " + (error.response?.data?.detail || error.message || 'Please try again.'),
        sender: "assistant",
        timestamp: new Date()
      };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  // Function to handle Enter key press
  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  return (
    <div style={{ height: "500px", width: "100%", position: "relative" }}>
      <ChatContainer>
        <MessageList ref={messageListRef}>
          {messages.map((msg) => (
            <Message
              key={msg.id}
              model={{
                message: msg.message,
                sender: msg.sender,
                direction: msg.sender === 'user' ? 'outgoing' : 'incoming',
                position: 'normal'
              }}
            >
              <Avatar
                src={msg.sender === 'user' ? '' : 'https://cdn-icons-png.flaticon.com/512/4712/4712035.png'}
                name={msg.sender === 'user' ? 'You' : 'AI Assistant'}
                color={msg.sender === 'user' ? '#d3e4f7' : '#e3f2fd'}
              />
            </Message>
          ))}
          {isLoading && (
            <Message
              model={{
                message: "Thinking...",
                sender: "assistant",
                direction: 'incoming',
                position: 'normal'
              }}
            >
              <Avatar
                src="https://cdn-icons-png.flaticon.com/512/4712/4712035.png"
                name="AI Assistant"
                color="#e3f2fd"
              />
            </Message>
          )}
        </MessageList>
        <MessageInput
          placeholder="Type your message here..."
          value={inputValue}
          onChange={(val) => setInputValue(val)}
          onSend={handleSend}
          onKeyDown={handleKeyPress}
        />
      </ChatContainer>
    </div>
  );
};

export default ChatInterface;