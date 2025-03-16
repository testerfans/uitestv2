import os
import logging
from datetime import datetime
from Utils.config_loader import ConfigLoader

class LoggingUtils:
    @staticmethod
    def setup_global_logging(log_dir: str = "Log", system_name: str = None) -> logging.Logger:
        """Configure global logging with timestamp and system-specific output"""
        if system_name is None:
            system_name = ConfigLoader.load_config().get("测试系统", {}).get("系统名称", "default")
        system_log_dir = os.path.join(log_dir, system_name)
        os.makedirs(system_log_dir, exist_ok=True)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        log_file = os.path.join(system_log_dir, f"automation_{timestamp}.log")
        
        # Clear any existing handlers to avoid duplicate logging
        logging.getLogger().handlers = []
        
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(threadName)s - %(levelname)s - %(message)s',
            handlers=[
                logging.StreamHandler(),
                logging.FileHandler(log_file, encoding='utf-8')
            ]
        )
        return logging.getLogger(__name__)

    @staticmethod
    def setup_thread_logging(thread_id: int, system_name: str = "default") -> logging.Logger:
        """Setup thread-specific logging with system-specific subdirectories"""
        logger = logging.getLogger(f"Thread_{thread_id}_{system_name}")
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        thread_log_dir = os.path.join("Log", system_name, "threads")
        os.makedirs(thread_log_dir, exist_ok=True)
        
        log_file = os.path.join(thread_log_dir, f"thread_{thread_id}_{timestamp}.log")
        fh = logging.FileHandler(log_file, encoding='utf-8')
        formatter = logging.Formatter(
            '%(asctime)s - %(threadName)s - %(levelname)s - %(message)s'
        )
        fh.setFormatter(formatter)
        
        logger.handlers = []
        logger.addHandler(fh)
        logger.setLevel(logging.INFO)
        return logger