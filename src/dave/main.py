"""
Dave client service main application
Continuously sends requests to hal9000 with configurable intervals
"""
import asyncio
import signal
import sys
from datetime import datetime
from pathlib import Path

# Add the project root to Python path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.shared.config import get_config
from src.shared.telemetry import setup_dave_telemetry
from src.shared.logging_config import setup_logging, get_logger
from src.dave.client import Hal9000Client


class DaveApplication:
    """Main Dave client application"""
    
    def __init__(self):
        """Initialize Dave application"""
        self.config = get_config()
        self.dave_config = self.config.get_dave_config()
        self.request_interval = self.dave_config["request_interval"]
        self.target_service = self.dave_config["target_service_name"]
        
        # Setup telemetry and logging
        setup_logging("dave")
        self.telemetry = setup_dave_telemetry()
        self.logger = get_logger("dave", "dave.main")
        
        # Application state
        self.running = False
        self.request_count = 0
        self.success_count = 0
        self.error_count = 0
        self.start_time = None
    
    def _setup_signal_handlers(self):
        """Setup signal handlers for graceful shutdown"""
        def signal_handler(signum, frame):
            self.logger.info(f"Received signal {signum}, shutting down gracefully")
            self.running = False
        
        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)
    
    async def wait_for_hal9000(self, client: Hal9000Client, max_retries: int = 30) -> bool:
        """
        Wait for hal9000 service to become available
        
        Args:
            client: Hal9000Client instance
            max_retries: Maximum number of retry attempts
        
        Returns:
            True if hal9000 becomes available, False otherwise
        """
        self.logger.info(f"Waiting for {self.target_service} to become available...")
        
        for attempt in range(1, max_retries + 1):
            if not self.running:
                return False
            
            result = await client.health_check()
            
            if result["success"]:
                self.logger.info(f"✓ {self.target_service} is available")
                return True
            
            self.logger.info(f"Attempt {attempt}/{max_retries}: {self.target_service} not available, retrying in 2 seconds...")
            await asyncio.sleep(2)
        
        self.logger.warning(f"⚠ {self.target_service} not available after {max_retries} attempts, continuing anyway")
        return False
    
    async def send_request_batch(self, client: Hal9000Client) -> None:
        """Send a batch of requests to hal9000"""
        self.logger.info("Sending request batch to hal9000")
        
        # Send one random operation request
        result = await client.random_operation_request()
        
        self.request_count += 1
        
        if result["success"]:
            self.success_count += 1
            operation_data = result.get("data", {})
            operation_type = operation_data.get("operation_type", "unknown")
            execution_time = operation_data.get("execution_time_ms", 0)
            
            self.logger.info(f"✓ Request #{self.request_count} successful", 
                           operation_type=operation_type,
                           execution_time_ms=execution_time,
                           request_id=self.request_count)
            
            # Console feedback
            print(f"✓ [{datetime.now().strftime('%H:%M:%S')}] Request #{self.request_count}: {operation_type} ({execution_time:.1f}ms)")
            
        else:
            self.error_count += 1
            error_info = result.get("error", result.get("status_code", "unknown error"))
            
            self.logger.error(f"✗ Request #{self.request_count} failed", 
                            error=error_info,
                            request_id=self.request_count)
            
            # Console feedback
            print(f"✗ [{datetime.now().strftime('%H:%M:%S')}] Request #{self.request_count}: FAILED - {error_info}")
    
    async def run_continuous_requests(self, client: Hal9000Client) -> None:
        """Run continuous requests to hal9000"""
        self.logger.info(f"Starting continuous requests to {self.target_service}", 
                        interval=self.request_interval)
        
        print(f"🔄 Starting continuous requests to {self.target_service} (interval: {self.request_interval}s)")
        print("📊 Press Ctrl+C to stop and see statistics")
        
        while self.running:
            try:
                # Send request batch
                await self.send_request_batch(client)
                
                # Wait for next interval (but check running status periodically)
                wait_time = 0
                while wait_time < self.request_interval and self.running:
                    await asyncio.sleep(min(0.5, self.request_interval - wait_time))
                    wait_time += 0.5
                    
            except Exception as e:
                self.error_count += 1
                self.logger.error(f"Error during request batch: {str(e)}", error=str(e))
                print(f"✗ [{datetime.now().strftime('%H:%M:%S')}] Error: {str(e)}")
                
                # Brief pause before retrying
                await asyncio.sleep(1)
    
    def print_statistics(self) -> None:
        """Print final statistics"""
        if self.start_time:
            total_time = (datetime.now() - self.start_time).total_seconds()
            requests_per_minute = (self.request_count / total_time * 60) if total_time > 0 else 0
            success_rate = (self.success_count / self.request_count * 100) if self.request_count > 0 else 0
            
            print("\n" + "="*50)
            print("📊 DAVE CLIENT STATISTICS")
            print("="*50)
            print(f"Total runtime: {total_time:.1f} seconds")
            print(f"Total requests: {self.request_count}")
            print(f"Successful requests: {self.success_count}")
            print(f"Failed requests: {self.error_count}")
            print(f"Success rate: {success_rate:.1f}%")
            print(f"Requests per minute: {requests_per_minute:.1f}")
            print(f"Target service: {self.target_service}")
            print("="*50)
            
            self.logger.info("Dave client session statistics",
                           total_requests=self.request_count,
                           successful_requests=self.success_count,
                           failed_requests=self.error_count,
                           success_rate=success_rate,
                           runtime_seconds=total_time,
                           requests_per_minute=requests_per_minute)
    
    async def run(self) -> None:
        """Main application loop"""
        self.running = True
        self.start_time = datetime.now()
        self._setup_signal_handlers()
        
        self.logger.info("Dave client starting up", 
                        target_service=self.target_service,
                        request_interval=self.request_interval,
                        telemetry_exporter=self.config.get_exporter_type())
        
        print(f"🚀 Dave client starting up")
        print(f"🎯 Target service: {self.target_service}")
        print(f"📡 Telemetry exporter: {self.config.get_exporter_type()}")
        print(f"⏱️  Request interval: {self.request_interval} seconds")
        
        try:
            async with Hal9000Client() as client:
                # Wait for hal9000 to become available (but continue even if it doesn't)
                await self.wait_for_hal9000(client)
                
                # Start continuous requests
                await self.run_continuous_requests(client)
                
        except KeyboardInterrupt:
            self.logger.info("Received keyboard interrupt")
        except Exception as e:
            self.logger.error(f"Unexpected error: {str(e)}", error=str(e))
            print(f"💥 Unexpected error: {str(e)}")
        finally:
            self.running = False
            self.print_statistics()
            
            self.logger.info("Dave client shutting down")
            print("👋 Dave client shutting down")
            
            # Shutdown telemetry
            self.telemetry.shutdown()


def main():
    """Main entry point for Dave client"""
    try:
        app = DaveApplication()
        asyncio.run(app.run())
    except KeyboardInterrupt:
        print("\n👋 Goodbye!")
        sys.exit(0)
    except Exception as e:
        print(f"💥 Fatal error: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()
