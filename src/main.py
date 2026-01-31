"""
OpenClaw Main Module - Personal AI Assistant Core

This module provides the main functionality for the OpenClaw AI assistant toolkit.
Inspired by the lobster way of being adaptable and resilient across any OS and platform.
"""

import asyncio
import logging
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Union
import json
import argparse
from datetime import datetime
import signal
import os

from .utils import (
    setup_logging,
    load_config,
    validate_environment,
    get_platform_info,
    ClawError,
    ConfigManager,
    PluginManager
)

__version__ = "1.0.0"
__author__ = "OpenClaw Team"


class OpenClawAssistant:
    """
    Main OpenClaw AI Assistant class.
    
    Provides a flexible, cross-platform AI assistant that can be extended
    with plugins and customized for different use cases.
    """
    
    def __init__(
        self,
        config_path: Optional[Union[str, Path]] = None,
        log_level: str = "INFO",
        enable_plugins: bool = True
    ) -> None:
        """
        Initialize the OpenClaw assistant.
        
        Args:
            config_path: Path to configuration file
            log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
            enable_plugins: Whether to enable plugin system
        """
        self.config_path = Path(config_path) if config_path else None
        self.log_level = log_level
        self.enable_plugins = enable_plugins
        self.logger = logging.getLogger(__name__)
        
        # Core components
        self.config_manager: Optional[ConfigManager] = None
        self.plugin_manager: Optional[PluginManager] = None
        self.is_running = False
        self._shutdown_event = asyncio.Event()
        
        # Session data
        self.session_id = self._generate_session_id()
        self.start_time = datetime.now()
        self.command_history: List[Dict[str, Any]] = []
        
    def _generate_session_id(self) -> str:
        """Generate unique session identifier."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        return f"openclaw_session_{timestamp}_{os.getpid()}"
    
    async def initialize(self) -> None:
        """
        Initialize the assistant with configuration and plugins.
        
        Raises:
            ClawError: If initialization fails
        """
        try:
            # Setup logging
            setup_logging(level=self.log_level)
            self.logger.info(f"🦞 OpenClaw Assistant v{__version__} starting...")
            
            # Validate environment
            platform_info = validate_environment()
            self.logger.info(f"Platform: {platform_info['system']} {platform_info['version']}")
            
            # Load configuration
            self.config_manager = ConfigManager(self.config_path)
            await self.config_manager.load()
            self.logger.info("Configuration loaded successfully")
            
            # Initialize plugin system
            if self.enable_plugins:
                self.plugin_manager = PluginManager(self.config_manager.get_config())
                await self.plugin_manager.load_plugins()
                self.logger.info(f"Loaded {len(self.plugin_manager.plugins)} plugins")
            
            # Setup signal handlers for graceful shutdown
            self._setup_signal_handlers()
            
            self.logger.info("🦞 OpenClaw Assistant initialized successfully!")
            
        except Exception as e:
            raise ClawError(f"Failed to initialize OpenClaw Assistant: {e}") from e
    
    def _setup_signal_handlers(self) -> None:
        """Setup signal handlers for graceful shutdown."""
        def signal_handler(signum: int, frame: Any) -> None:
            self.logger.info(f"Received signal {signum}, initiating shutdown...")
            asyncio.create_task(self.shutdown())
        
        if sys.platform != "win32":
            signal.signal(signal.SIGTERM, signal_handler)
            signal.signal(signal.SIGINT, signal_handler)
    
    async def process_command(
        self,
        command: str,
        context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Process a user command through the assistant.
        
        Args:
            command: The command to process
            context: Optional context for the command
            
        Returns:
            Dictionary containing the response and metadata
            
        Raises:
            ClawError: If command processing fails
        """
        if not self.is_running:
            raise ClawError("Assistant is not running. Call start() first.")
        
        command_id = len(self.command_history) + 1
        timestamp = datetime.now()
        
        try:
            self.logger.debug(f"Processing command {command_id}: {command}")
            
            # Create command context
            cmd_context = {
                "command_id": command_id,
                "timestamp": timestamp.isoformat(),
                "session_id": self.session_id,
                "user_context": context or {},
                "platform": get_platform_info()
            }
            
            # Process through plugins if available
            response = await self._process_through_plugins(command, cmd_context)
            
            # If no plugin handled it, use default processing
            if not response:
                response = await self._default_command_processor(command, cmd_context)
            
            # Record command in history
            command_record = {
                "command_id": command_id,
                "command": command,
                "timestamp": timestamp.isoformat(),
                "response": response,
                "context": cmd_context
            }
            self.command_history.append(command_record)
            
            self.logger.debug(f"Command {command_id} processed successfully")
            return response
            
        except Exception as e:
            error_response = {
                "success": False,
                "error": str(e),
                "command_id": command_id,
                "timestamp": timestamp.isoformat()
            }
            self.logger.error(f"Error processing command {command_id}: {e}")
            return error_response
    
    async def _process_through_plugins(
        self,
        command: str,
        context: Dict[str, Any]
    ) -> Optional[Dict[str, Any]]:
        """Process command through available plugins."""
        if not self.plugin_manager:
            return None
        
        try:
            return await self.plugin_manager.process_command(command, context)
        except Exception as e:
            self.logger.warning(f"Plugin processing failed: {e}")
            return None
    
    async def _default_command_processor(
        self,
        command: str,
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Default command processor when no plugins handle the command."""
        command_lower = command.lower().strip()
        
        # Built-in commands
        if command_lower in ["help", "?"]:
            return await self._handle_help_command(context)
        elif command_lower == "status":
            return await self._handle_status_command(context)
        elif command_lower == "history":
            return await self._handle_history_command(context)
        elif command_lower in ["quit", "exit", "bye"]:
            return await self._handle_quit_command(context)
        else:
            return {
                "success": True,
                "response": f"🦞 I received your command: '{command}'. The lobster is thinking...",
                "suggestions": [
                    "Try 'help' to see available commands",
                    "Use 'status' to check system status",
                    "Type 'history' to see recent commands"
                ],
                "command_id": context["command_id"],
                "timestamp": context["timestamp"]
            }
    
    async def _handle_help_command(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Handle help command."""
        help_text = """
🦞 OpenClaw Assistant - Available Commands:

Built-in Commands:
  help, ?     - Show this help message
  status      - Show system status
  history     - Show command history
  quit, exit  - Shutdown the assistant

The lobster way: Adaptable, resilient, and ready for any platform! 🦞
        """
        
        if self.plugin_manager:
            plugin_help = await self.plugin_manager.get_help()
            if plugin_help:
                help_text += f"\n\nPlugin Commands:\n{plugin_help}"
        
        return {
            "success": True,
            "response": help_text.strip(),
            "command_id": context["command_id"],
            "timestamp": context["timestamp"]
        }
    
    async def _handle_status_command(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Handle status command."""
        uptime = datetime.now() - self.start_time
        
        status_info = {
            "version": __version__,
            "session_id": self.session_id,
            "uptime": str(uptime),
            "commands_processed": len(self.command_history),
            "plugins_loaded": len(self.plugin_manager.plugins) if self.plugin_manager else 0,
            "platform": get_platform_info(),
            "status": "running" if self.is_running else "stopped"
        }
        
        return {
            "success": True,
            "response": "🦞 OpenClaw Assistant Status",
            "data": status_info,
            "command_id": context["command_id"],
            "timestamp": context["timestamp"]
        }
    
    async def _handle_history_command(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Handle history command."""
        recent_commands = self.command_history[-10:]  # Last 10 commands
        
        return {
            "success": True,
            "response": f"🦞 Recent command history ({len(recent_commands)} of {len(self.command_history)} total)",
            "data": recent_commands,
            "command_id": context["command_id"],
            "timestamp": context["timestamp"]
        }
    
    async def _handle_quit_command(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Handle quit command."""
        asyncio.create_task(self.shutdown())
        
        return {
            "success": True,
            "response": "🦞 The lobster is saying goodbye! Shutting down...",
            "command_id": context["command_id"],
            "timestamp": context["timestamp"]
        }
    
    async def start(self) -> None:
        """Start the assistant."""
        if self.is_running:
            self.logger.warning("Assistant is already running")
            return
        
        try:
            await self.initialize()
            self.is_running = True
            self.logger.info("🦞 OpenClaw Assistant is now running!")
            
        except Exception as e:
            self.logger.error(f"Failed to start assistant: {e}")
            raise
    
    async def shutdown(self) -> None:
        """Gracefully shutdown the assistant."""
        if not self.is_running:
            return
        
        self.logger.info("🦞 Shutting down OpenClaw Assistant...")
        self.is_running = False
        
        try:
            # Shutdown plugins
            if self.plugin_manager:
                await self.plugin_manager.shutdown()
            
            # Save session data if configured
            if self.config_manager:
                await self.config_manager.save_session_data({
                    "session_id": self.session_id,
                    "start_time": self.start_time.isoformat(),
                    "end_time": datetime.now().isoformat(),
                    "commands_processed": len(self.command_history)
                })
            
            self._shutdown_event.set()
            self.logger.info("🦞 OpenClaw Assistant shutdown complete!")
            
        except Exception as e:
            self.logger.error(f"Error during shutdown: {e}")
    
    async def run_interactive(self) -> None:
        """Run the assistant in interactive mode."""
        await self.start()
        
        print("🦞 OpenClaw Assistant - Interactive Mode")
        print("Type 'help' for commands or 'quit' to exit")
        print("-" * 50)
        
        try:
            while self.is_running:
                try:
                    # Get user input
                    user_input = input("🦞 > ").strip()
                    
                    if not user_input:
                        continue
                    
                    # Process command
                    response = await self.process_command(user_input)
                    
                    # Display response
                    if response.get("success"):
                        print(response.get("response", ""))
                        if "data" in response:
                            print(json.dumps(response["data"], indent=2))
                        if "suggestions" in response:
                            print("\nSuggestions:")
                            for suggestion in response["suggestions"]:
                                print(f"  • {suggestion}")
                    else:
                        print(f"❌ Error: {response.get('error', 'Unknown error')}")
                    
                    print()  # Empty line for readability
                    
                except KeyboardInterrupt:
                    print("\n🦞 Received interrupt signal...")
                    break
                except EOFError:
                    print("\n🦞 End of input received...")
                    break
                except Exception as e:
                    print(f"❌ Unexpected error: {e}")
                    self.logger.error(f"Interactive mode error: {e}")
        
        finally:
            await self.shutdown()


async def main() -> int:
    """
    Main entry point for the OpenClaw assistant.
    
    Returns:
        Exit code (0 for success, 1 for error)
    """
    parser = argparse.ArgumentParser(
        description="🦞 OpenClaw - Your personal AI assistant",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python -m src.main                    # Interactive mode
  python -m src.main --config my.json   # Use custom config
  python -m src.main --log-level DEBUG  # Debug logging
        """
    )
    
    parser.add_argument(
        "--config",
        type=str,
        help="Path to configuration file"
    )
    
    parser.add_argument(
        "--log-level",
        choices=["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"],
        default="INFO",
        help="Set logging level (default: INFO)"
    )
    
    parser.add_argument(
        "--no-plugins",
        action="store_true",
        help="Disable plugin system"
    )
    
    parser.add_argument(
        "--version",
        action="version",
        version=f"OpenClaw v{__version__}"
    )
    
    args = parser.parse_args()
    
    try:
        # Create assistant instance
        assistant = OpenClawAssistant(
            config_path=args.config,
            log_level=args.log_level,
            enable_plugins=not args.no_plugins
        )
        
        # Run in interactive mode
        await assistant.run_interactive()
        
        return 0
        
    except KeyboardInterrupt:
        print("\n🦞 Goodbye!")
        return 0
    except Exception as e:
        print(f"❌ Fatal error: {e}")
        logging.error(f"Fatal error in main: {e}")
        return 1


if __name__ == "__main