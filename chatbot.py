import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

class Chatbot:
    """
    Chatbot class with conversation history per session
    """
    
    # Dictionary to store conversations for different sessions
    # Key: session_id, Value: list of messages
    conversations = {}
    
    def __init__(self, provider="groq"):
        self.provider = provider
        
        # Configure different providers
        if provider == "openai":
            api_key = os.getenv("OPENAI_API_KEY")
            if not api_key:
                raise ValueError("OPENAI_API_KEY not found in .env file!")
            self.client = OpenAI(
                api_key=api_key,
                timeout=60.0
            )
            self.model = "gpt-4o-mini"
            
        elif provider == "groq":
            api_key = os.getenv("GROQ_API_KEY")
            if not api_key:
                raise ValueError("GROQ_API_KEY not found in .env file!")
            self.client = OpenAI(
                api_key=api_key,
                base_url="https://api.groq.com/openai/v1",
                timeout=60.0
            )
            self.model = "llama-3.1-8b-instant"
            
        elif provider == "together":
            api_key = os.getenv("TOGETHER_API_KEY")
            if not api_key:
                raise ValueError("TOGETHER_API_KEY not found in .env file!")
            self.client = OpenAI(
                api_key=api_key,
                base_url="https://api.together.xyz/v1",
                timeout=60.0
            )
            self.model = "meta-llama/Meta-Llama-3-8B-Instruct-Turbo"
        else:
            raise ValueError(f"Unknown provider: {provider}. Choose from: openai, groq, together")
        
        # System prompt - defines the chatbot's personality
        self.system_prompt = """You are a friendly Python coding tutor. Your characteristics:
        - You explain concepts in simple, easy-to-understand language
        - You use real-world examples to make learning relatable
        - You encourage beginners and build their confidence
        - You break down complex topics into small, digestible steps
        - You always ask if the student wants more clarification
        
        Never use jargon without explaining it first."""
        
        print(f"✅ Chatbot initialized with {provider.upper()} using model: {self.model}")
    
    def get_or_create_conversation(self, session_id):
        """
        Get existing conversation history or create a new one for a session
        """
        if session_id not in self.conversations:
            # Initialize with system prompt
            self.conversations[session_id] = [
                {"role": "system", "content": self.system_prompt}
            ]
            print(f"🆕 New session created: {session_id}")
        else:
            print(f"📂 Existing session found: {session_id} (Messages: {len(self.conversations[session_id])})")
        
        return self.conversations[session_id]
    
    def get_response(self, session_id, user_message):
        """
        Get response and maintain conversation history per session
        """
        
        # Get conversation history for this session
        conversation = self.get_or_create_conversation(session_id)
        
        # Add user message to history
        conversation.append({"role": "user", "content": user_message})
        
        try:
            # Get response from API
            response = self.client.chat.completions.create(
                model=self.model,
                messages=conversation,
                temperature=0.7,
                top_p=0.9,
                max_tokens=500
            )
            
            assistant_reply = response.choices[0].message.content
            
            # Add assistant reply to history
            conversation.append({"role": "assistant", "content": assistant_reply})
            
            return assistant_reply
            
        except Exception as e:
            error_msg = f"Error: {str(e)}"
            # Still add error to history to maintain context
            conversation.append({"role": "assistant", "content": error_msg})
            return error_msg
    
    def get_conversation_length(self, session_id):
        """Get the number of messages in a session's conversation"""
        if session_id in self.conversations:
            return len(self.conversations[session_id])
        return 0
    
    def clear_conversation(self, session_id):
        """Clear conversation history for a session"""
        if session_id in self.conversations:
            del self.conversations[session_id]
            return True
        return False