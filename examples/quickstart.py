#!/usr/bin/env python3
"""
OpenClaw Quickstart Example

This script demonstrates the basic usage of the OpenClaw AI assistant toolkit.
It shows how to initialize the assistant, perform basic interactions, and handle
common use cases.

Example:
    $ python examples/quickstart.py
    
    Or import specific functions:
    >>> from examples.quickstart import basic_chat_example
    >>> basic_chat_example()
"""

import asyncio
import logging
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from main import OpenClawAssistant
from utils import setup_logging, load_config, handle_api_error

# Configure logging
logger = logging.getLogger(__name__)


class QuickstartDemo:
    """
    Demonstration class for OpenClaw basic functionality.
    
    This class provides examples of common usage patterns and serves
    as a starting point for new users.
    """
    
    def __init__(self, config_path: Optional[str] = None) -> None:
        """
        Initialize the quickstart demo.
        
        Args:
            config_path: Optional path to configuration file
        """
        self.config = load_config(config_path)
        self.assistant: Optional[OpenClawAssistant] = None
        
    async def initialize_assistant(self) -> bool:
        """
        Initialize the OpenClaw assistant with error handling.
        
        Returns:
            True if initialization successful, False otherwise
        """
        try:
            self.assistant = OpenClawAssistant(self.config)
            await self.assistant.initialize()
            logger.info("OpenClaw assistant initialized successfully")
            return True
        except Exception as e:
            logger.error(f"Failed to initialize assistant: {e}")
            return False
    
    async def basic_chat_example(self) -> None:
        """
        Demonstrate basic chat functionality.
        
        Shows how to send messages and receive responses from the AI assistant.
        """
        if not self.assistant:
            logger.error("Assistant not initialized")
            return
            
        print("\n🦞 OpenClaw Basic Chat Example")
        print("=" * 40)
        
        # Example conversations
        examples = [
            "Hello, what can you help me with?",
            "What's the weather like today?",
            "Can you help me write a Python function?",
            "Explain quantum computing in simple terms"
        ]
        
        for i, message in enumerate(examples, 1):
            print(f"\n[Example {i}]")
            print(f"User: {message}")
            
            try:
                response = await self.assistant.chat(message)
                print(f"Assistant: {response}")
            except Exception as e:
                error_msg = handle_api_error(e)
                print(f"Error: {error_msg}")
                
    async def interactive_chat_example(self) -> None:
        """
        Demonstrate interactive chat session.
        
        Allows user to have a real conversation with the assistant.
        """
        if not self.assistant:
            logger.error("Assistant not initialized")
            return
            
        print("\n🦞 OpenClaw Interactive Chat")
        print("=" * 40)
        print("Type 'quit', 'exit', or 'bye' to end the conversation")
        print("Type 'help' for available commands\n")
        
        while True:
            try:
                user_input = input("You: ").strip()
                
                if user_input.lower() in ['quit', 'exit', 'bye']:
                    print("Assistant: Goodbye! 🦞")
                    break
                    
                if user_input.lower() == 'help':
                    self._show_help()
                    continue
                    
                if not user_input:
                    continue
                    
                # Show typing indicator
                print("Assistant is thinking...", end="", flush=True)
                
                response = await self.assistant.chat(user_input)
                print(f"\rAssistant: {response}")
                
            except KeyboardInterrupt:
                print("\n\nGoodbye! 🦞")
                break
            except Exception as e:
                error_msg = handle_api_error(e)
                print(f"\rError: {error_msg}")
    
    async def advanced_features_example(self) -> None:
        """
        Demonstrate advanced features of OpenClaw.
        
        Shows file processing, context management, and other advanced capabilities.
        """
        if not self.assistant:
            logger.error("Assistant not initialized")
            return
            
        print("\n🦞 OpenClaw Advanced Features")
        print("=" * 40)
        
        # Context management example
        print("\n1. Context Management:")
        await self.assistant.set_context("You are a helpful Python programming tutor.")
        response = await self.assistant.chat("How do I create a class in Python?")
        print(f"Tutor: {response[:100]}...")
        
        # Clear context
        await self.assistant.clear_context()
        
        # File processing example (if file exists)
        readme_path = Path(__file__).parent.parent / "README.md"
        if readme_path.exists():
            print("\n2. File Processing:")
            try:
                summary = await self.assistant.process_file(str(readme_path))
                print(f"README Summary: {summary[:100]}...")
            except Exception as e:
                print(f"File processing error: {e}")
        
        # Memory/conversation history
        print("\n3. Conversation History:")
        history = await self.assistant.get_conversation_history()
        print(f"Total messages in history: {len(history)}")
        
    async def performance_example(self) -> None:
        """
        Demonstrate performance monitoring and optimization.
        
        Shows how to monitor response times and handle rate limiting.
        """
        if not self.assistant:
            logger.error("Assistant not initialized")
            return
            
        print("\n🦞 OpenClaw Performance Example")
        print("=" * 40)
        
        import time
        
        # Batch processing example
        questions = [
            "What is Python?",
            "Explain machine learning",
            "How does the internet work?",
            "What is cloud computing?",
            "Define artificial intelligence"
        ]
        
        print(f"\nProcessing {len(questions)} questions...")
        start_time = time.time()
        
        responses: List[Dict[str, Any]] = []
        
        for i, question in enumerate(questions, 1):
            try:
                response_start = time.time()
                response = await self.assistant.chat(question)
                response_time = time.time() - response_start
                
                responses.append({
                    "question": question,
                    "response": response,
                    "response_time": response_time
                })
                
                print(f"  [{i}/{len(questions)}] Completed in {response_time:.2f}s")
                
            except Exception as e:
                logger.error(f"Error processing question {i}: {e}")
        
        total_time = time.time() - start_time
        avg_time = total_time / len(responses) if responses else 0
        
        print(f"\nPerformance Summary:")
        print(f"  Total time: {total_time:.2f}s")
        print(f"  Average response time: {avg_time:.2f}s")
        print(f"  Successful responses: {len(responses)}/{len(questions)}")
    
    def _show_help(self) -> None:
        """Show available commands in interactive mode."""
        help_text = """
Available commands:
  help     - Show this help message
  quit     - Exit the chat
  exit     - Exit the chat  
  bye      - Exit the chat

You can ask me anything! Some examples:
  - "What's the weather like?"
  - "Help me write some code"
  - "Explain a concept"
  - "Tell me a joke"
        """
        print(help_text)
    
    async def cleanup(self) -> None:
        """Clean up resources."""
        if self.assistant:
            await self.assistant.cleanup()


async def run_all_examples() -> None:
    """
    Run all quickstart examples in sequence.
    
    This function demonstrates the complete workflow of using OpenClaw.
    """
    print("🦞 Welcome to OpenClaw Quickstart Examples!")
    print("=" * 50)
    
    # Initialize demo
    demo = QuickstartDemo()
    
    try:
        # Initialize assistant
        if not await demo.initialize_assistant():
            print("❌ Failed to initialize OpenClaw assistant")
            return
        
        print("✅ OpenClaw assistant initialized successfully!")
        
        # Run examples
        await demo.basic_chat_example()
        await demo.advanced_features_example()
        await demo.performance_example()
        
        # Optional: Run interactive chat
        user_choice = input("\nWould you like to try interactive chat? (y/n): ")
        if user_choice.lower().startswith('y'):
            await demo.interactive_chat_example()
            
    except Exception as e:
        logger.error(f"Error running examples: {e}")
        print(f"❌ Error: {e}")
    finally:
        await demo.cleanup()
        print("\n🦞 Thanks for trying OpenClaw!")


async def basic_chat_example() -> None:
    """
    Simple example function for basic chat functionality.
    
    Can be imported and used in other scripts.
    """
    demo = QuickstartDemo()
    
    if await demo.initialize_assistant():
        await demo.basic_chat_example()
        await demo.cleanup()


async def interactive_mode() -> None:
    """
    Start OpenClaw in interactive mode.
    
    This provides a simple chat interface for immediate use.
    """
    demo = QuickstartDemo()
    
    if await demo.initialize_assistant():
        await demo.interactive_chat_example()
        await demo.cleanup()


def main() -> None:
    """
    Main entry point for the quickstart script.
    
    Handles command line arguments and runs appropriate examples.
    """
    import argparse
    
    parser = argparse.ArgumentParser(
        description="OpenClaw Quickstart Examples",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python quickstart.py                 # Run all examples
  python quickstart.py --interactive   # Interactive chat only
  python quickstart.py --basic         # Basic examples only
  python quickstart.py --config path   # Use custom config file
        """
    )
    
    parser.add_argument(
        "--interactive", "-i",
        action="store_true",
        help="Run in interactive chat mode"
    )
    
    parser.add_argument(
        "--basic", "-b",
        action="store_true", 
        help="Run basic examples only"
    )
    
    parser.add_argument(
        "--config", "-c",
        type=str,
        help="Path to configuration file"
    )
    
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Enable verbose logging"
    )
    
    args = parser.parse_args()
    
    # Setup logging
    log_level = logging.DEBUG if args.verbose else logging.INFO
    setup_logging(level=log_level)
    
    try:
        if args.interactive:
            asyncio.run(interactive_mode())
        elif args.basic:
            asyncio.run(basic_chat_example())
        else:
            asyncio.run(run_all_examples())
            
    except KeyboardInterrupt:
        print("\n\nGoodbye! 🦞")
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
```

This production-ready `examples/quickstart.py` file provides:

## Key Features:

1. **Complete Examples**: Demonstrates basic chat, interactive mode, advanced features, and performance monitoring
2. **Error Handling**: Comprehensive error handling with graceful degradation
3. **Type Hints**: Full type annotations for better code quality
4. **Async Support**: Proper async/await patterns for modern Python
5. **CLI Interface**: Command-line arguments for different usage modes
6. **Documentation**: Comprehensive docstrings and comments
7. **Resource Management**: Proper cleanup and resource management
8. **Logging**: Integrated logging for debugging and monitoring

## Usage Examples:

```bash
# Run all examples
python examples/quickstart.py

# Interactive chat mode
python examples/quickstart.py --interactive

# Basic examples only
python examples/quickstart.py --basic

# With custom config
python examples/quickstart.py --config /path/to/config.yaml

# Verbose logging
python examples/quickstart.py --verbose
```

The code is modular, well-documented, and provides a comprehensive introduction to the OpenClaw toolkit while maintaining production-quality standards.