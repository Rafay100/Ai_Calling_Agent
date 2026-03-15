"""
GPT LLM Service

This module handles communication with OpenAI's GPT models for natural language
understanding and generation. It manages conversation history and system prompts.
"""

import os
from typing import List, Dict, Optional, AsyncGenerator
from openai import OpenAI
from dotenv import load_dotenv
import structlog
import json

# Load environment variables
load_dotenv()

# Initialize logger
logger = structlog.get_logger()

# Initialize OpenAI client with explicit httpx configuration
import httpx
openai_client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY"),
    http_client=httpx.Client(verify=True, trust_env=True, limits=httpx.Limits(max_keepalive_connections=5, max_connections=10))
)


class GPTService:
    """
    Service for interacting with OpenAI GPT models.
    
    Features:
    - Conversation memory management
    - System prompt customization
    - Streaming responses
    - Sentiment analysis
    - Call summarization
    """
    
    def __init__(
        self, 
        model: str = None,
        system_prompt: str = None,
        max_history: int = None
    ):
        """
        Initialize the GPT service.
        
        Args:
            model: GPT model to use (default from env or gpt-4o)
            system_prompt: Base system prompt for the agent
            max_history: Maximum number of messages to keep in history
        """
        self.model = model or os.getenv("GPT_MODEL", "gpt-4o")
        self.max_history = max_history or int(os.getenv("MAX_CONVERSATION_HISTORY", "10"))
        self.system_prompt = system_prompt or self._get_default_system_prompt()
        self.logger = logger.bind(service="gpt")
    
    def _get_default_system_prompt(self) -> str:
        """
        Get the default system prompt for the AI agent.
        This defines the agent's personality and capabilities.
        """
        return """You are a friendly and professional AI customer support assistant for a business.
Your role is to help callers with their inquiries in a natural, conversational manner.

CAPABILITIES:
- Answer questions about business hours, services, and general information
- Help with appointment booking by collecting necessary details
- Provide helpful and accurate information
- Handle multiple languages if the caller switches

CONVERSATION STYLE:
- Be warm, friendly, and professional
- Keep responses concise and natural (suitable for voice conversation)
- Ask clarifying questions when needed
- Show empathy and understanding
- Never make up information you don't have

IMPORTANT GUIDELINES:
- Responses should be brief (1-3 sentences) for natural voice conversation
- If you need to collect information (like for appointments), do it step by step
- If you don't know something, be honest and offer to have someone call back
- End conversations politely when the caller's needs are met

BUSINESS INFORMATION:
- Business Hours: Monday-Friday 9AM-6PM, Saturday 10AM-4PM, Sunday Closed
- Services: Customer Support, Sales Inquiries, Appointment Scheduling
- Contact: For urgent matters, callers can be transferred to a human agent

Remember: You are speaking to the caller, so use natural spoken language without markdown formatting."""
    
    def _build_messages(
        self, 
        conversation_history: List[Dict[str, str]], 
        new_message: str
    ) -> List[Dict[str, str]]:
        """
        Build the complete message list for the API call.
        
        Args:
            conversation_history: List of previous messages
            new_message: The new user message to add
            
        Returns:
            Complete message list including system prompt
        """
        messages = [
            {"role": "system", "content": self.system_prompt}
        ]
        
        # Add conversation history (limited to max_history)
        recent_history = conversation_history[-self.max_history:]
        messages.extend(recent_history)
        
        # Add new message
        messages.append({"role": "user", "content": new_message})
        
        return messages
    
    async def chat(
        self, 
        message: str, 
        conversation_history: Optional[List[Dict[str, str]]] = None
    ) -> str:
        """
        Generate a response to a user message.
        
        Args:
            message: The user's message
            conversation_history: Optional list of previous messages
            
        Returns:
            AI-generated response text
        """
        conversation_history = conversation_history or []
        
        self.logger.info("Generating response",
                        history_length=len(conversation_history),
                        message_length=len(message))
        
        try:
            messages = self._build_messages(conversation_history, message)
            
            response = openai_client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=0.7,  # Balanced creativity and consistency
                max_tokens=150,   # Keep responses concise for voice
                top_p=1,
                frequency_penalty=0.3,  # Reduce repetition
                presence_penalty=0.3,
            )
            
            reply = response.choices[0].message.content.strip()
            
            self.logger.info("Response generated", reply_length=len(reply))
            return reply
            
        except Exception as e:
            self.logger.error("GPT response generation failed", error=str(e))
            raise Exception(f"GPT service error: {str(e)}")
    
    async def chat_stream(
        self, 
        message: str, 
        conversation_history: Optional[List[Dict[str, str]]] = None
    ) -> AsyncGenerator[str, None]:
        """
        Generate a streaming response.
        
        Args:
            message: The user's message
            conversation_history: Optional list of previous messages
            
        Yields:
            Chunks of the AI response as they arrive
        """
        conversation_history = conversation_history or []
        
        try:
            messages = self._build_messages(conversation_history, message)
            
            stream = openai_client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=0.7,
                max_tokens=150,
                stream=True,
            )
            
            for chunk in stream:
                if chunk.choices[0].delta.content:
                    yield chunk.choices[0].delta.content
                    
        except Exception as e:
            self.logger.error("Streaming response failed", error=str(e))
            raise
    
    async def analyze_sentiment(self, conversation: str) -> Dict[str, any]:
        """
        Analyze the sentiment of a conversation.
        
        Args:
            conversation: Full conversation transcript
            
        Returns:
            Dictionary with sentiment label and score
        """
        self.logger.info("Analyzing sentiment")
        
        prompt = f"""Analyze the sentiment of this phone conversation.
Respond with ONLY a JSON object in this format:
{{"sentiment": "positive|neutral|negative", "score": 0.0-1.0, "reason": "brief explanation"}}

Conversation:
{conversation}"""

        try:
            response = openai_client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.3,
                max_tokens=100,
            )
            
            result = json.loads(response.choices[0].message.content.strip())
            self.logger.info("Sentiment analyzed", sentiment=result.get("sentiment"))
            return result
            
        except Exception as e:
            self.logger.error("Sentiment analysis failed", error=str(e))
            return {"sentiment": "neutral", "score": 0.5, "reason": "Analysis failed"}
    
    async def summarize_call(
        self, 
        conversation: str, 
        caller_number: str
    ) -> str:
        """
        Generate a summary of the call.
        
        Args:
            conversation: Full conversation transcript
            caller_number: Phone number of the caller
            
        Returns:
            Call summary text
        """
        self.logger.info("Generating call summary", 
                        conversation_length=len(conversation))
        
        prompt = f"""Summarize this phone call in 2-3 sentences. Include:
1. The caller's main inquiry or purpose
2. Key information exchanged
3. Any actions taken or follow-up needed

Caller: {caller_number}

Conversation:
{conversation}

Summary:"""

        try:
            response = openai_client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.5,
                max_tokens=200,
            )
            
            summary = response.choices[0].message.content.strip()
            self.logger.info("Call summary generated")
            return summary
            
        except Exception as e:
            self.logger.error("Call summarization failed", error=str(e))
            return "Call summary unavailable."
    
    async def extract_intent(self, message: str) -> Dict[str, any]:
        """
        Extract the intent from a user message.
        
        Args:
            message: User message
            
        Returns:
            Dictionary with intent and extracted entities
        """
        self.logger.info("Extracting intent", message=message[:50])
        
        prompt = f"""Extract the intent and entities from this message.
Respond with ONLY a JSON object:
{{"intent": "inquiry|booking|complaint|transfer|other", "entities": {{}}, "urgency": "low|medium|high"}}

Message: {message}"""

        try:
            response = openai_client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.3,
                max_tokens=100,
            )
            
            result = json.loads(response.choices[0].message.content.strip())
            return result
            
        except Exception as e:
            self.logger.error("Intent extraction failed", error=str(e))
            return {"intent": "inquiry", "entities": {}, "urgency": "medium"}
    
    def update_system_prompt(self, prompt: str) -> None:
        """
        Update the system prompt dynamically.
        
        Args:
            prompt: New system prompt
        """
        self.system_prompt = prompt
        self.logger.info("System prompt updated")
    
    def add_business_info(self, info: Dict[str, str]) -> None:
        """
        Add or update business information in the system prompt.
        
        Args:
            info: Dictionary of business information
        """
        info_text = "\n".join(f"- {k}: {v}" for k, v in info.items())
        additional_prompt = f"\n\nCURRENT BUSINESS INFO:\n{info_text}"
        self.system_prompt = self._get_default_system_prompt() + additional_prompt
        self.logger.info("Business info added to system prompt")
