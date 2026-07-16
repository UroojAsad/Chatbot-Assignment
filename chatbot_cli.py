import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

class Chatbot:
    def __init__(self, provider="openai"):
        self.provider = provider
        
        # Debug: Print what keys are available
        print("=" * 50)
        print("Available API Keys:")
        print("=" * 50)
        openai_key = os.getenv("OPENAI_API_KEY")
        groq_key = os.getenv("GROQ_API_KEY")
        together_key = os.getenv("TOGETHER_API_KEY")
        
        print(f"OPENAI: {'✅ Found' if openai_key else '❌ Missing'}")
        print(f"GROQ: {'✅ Found' if groq_key else '❌ Missing'}")
        print(f"TOGETHER: {'✅ Found' if together_key else '❌ Missing'}")
        print("=" * 50)
        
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
            
            print(f"Using GROQ key: {api_key[:15]}...")
            
            self.client = OpenAI(
                api_key=api_key,
                base_url="https://api.groq.com/openai/v1",
                timeout=60.0
            )
            # ✅ TRY THESE MODELS IN ORDER:
            # self.model = "llama-3.3-70b-versatile"  # Option 1: Latest 70B
            self.model = "llama-3.1-8b-instant"      # Option 2: Fast 8B
            # self.model = "mixtral-8x7b-32768"       # Option 3: Mixtral
            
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
            raise ValueError(f"Unknown provider: {provider}")
        
        # Define system prompt
        self.system_prompt = """You are a friendly Python coding tutor. Your characteristics:
        - You explain concepts in simple, easy-to-understand language
        - You use real-world examples to make learning relatable
        - You encourage beginners and build their confidence
        - You break down complex topics into small, digestible steps
        - You always ask if the student wants more clarification
        
        Never use jargon without explaining it first."""
        
        self.conversation = [
            {"role": "system", "content": self.system_prompt}
        ]
        
        print(f"✅ Chatbot initialized with {provider.upper()} using model: {self.model}")
    
    def get_response(self, user_message):
        """Get response from the AI and maintain conversation history"""
        
        self.conversation.append({"role": "user", "content": user_message})
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=self.conversation,
                temperature=0.7,
                top_p=0.9,
                max_tokens=500
            )
            
            assistant_reply = response.choices[0].message.content
            self.conversation.append({"role": "assistant", "content": assistant_reply})
            
            return assistant_reply
            
        except Exception as e:
            return f"Error: {str(e)}"
    
    def show_conversation(self):
        """Display the full conversation history"""
        print("\n" + "="*50)
        print("FULL CONVERSATION HISTORY:")
        print("="*50)
        for msg in self.conversation:
            role = msg["role"].upper()
            content = msg["content"][:100] + "..." if len(msg["content"]) > 100 else msg["content"]
            print(f"{role}: {content}")
        print("="*50 + "\n")


def main():
    """Run the terminal chatbot"""
    
    print("\n" + "="*50)
    print("🤖 PYTHON CODING TUTOR CHATBOT")
    print("="*50 + "\n")
    
    print("Choose provider:")
    print("1. OpenAI")
    print("2. Groq")
    print("3. Together AI")
    
    choice = input("\nEnter 1, 2, or 3: ").strip()
    
    provider_map = {
        "1": "openai",
        "2": "groq",
        "3": "together"
    }
    
    provider = provider_map.get(choice, "openai")
    
    try:
        bot = Chatbot(provider)
        
        print(f"\n🤖 Chatbot ({provider.upper()}): Hello! I'm your Python coding tutor.")
        print("Type your questions about Python programming.")
        print("Type 'quit' to exit")
        print("Type 'history' to see conversation\n")
        
        while True:
            user_input = input("You: ").strip()
            
            if user_input.lower() == 'quit':
                print("\n🤖 Chatbot: Goodbye! Keep learning Python! 🐍")
                break
            
            if user_input.lower() == 'history':
                bot.show_conversation()
                continue
            
            if not user_input:
                print("🤖 Chatbot: Please type a question.")
                continue
            
            print("🤖 Chatbot: ", end="")
            response = bot.get_response(user_input)
            print(response)
            
    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("\n💡 Make sure:")
        print("1. Your .env file exists in the same folder as main.py")
        print("2. The API key is correct and not expired")
        print("3. You have internet connection")


if __name__ == "__main__":
    main()