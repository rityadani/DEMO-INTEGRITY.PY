import logging
import sys
from datetime import datetime

def setup_logger(name, level=logging.INFO):
    """Configure production-ready logging"""
    
    logger = logging.getLogger(name)
    logger.setLevel(level)
    
    # Remove existing handlers
    logger.handlers = []
    
    # Console handler with structured format
    handler = logging.StreamHandler(sys.stdout)
    handler.setLevel(level)
    
    # Production format: timestamp | level | message
    formatter = logging.Formatter(
        '%(asctime)s | %(levelname)-8s | %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    handler.setFormatter(formatter)
    
    logger.addHandler(handler)
    return logger

def log_decision(logger, state, action, reason, env):
    """Structured decision logging"""
    logger.info(
        f"DECISION | ENV={env} | STATE={state.get('status', 'unknown')} "
        f"CPU={state.get('cpu', 0)}% MEM={state.get('memory', 0)}% | "
        f"ACTION={action} | REASON={reason}"
    )

def log_learning(logger, state_key, action, old_q, new_q, reward):
    """Structured learning logging"""
    logger.info(
        f"LEARNING | STATE={state_key} | ACTION={action} | "
        f"REWARD={reward} | Q: {old_q:.3f} -> {new_q:.3f} | "
        f"DELTA={new_q - old_q:.3f}"
    )

def log_error(logger, context, error):
    """Structured error logging"""
    logger.error(f"ERROR | CONTEXT={context} | ERROR={str(error)}")

def log_integration(logger, source, target, status, details=""):
    """Structured integration logging"""
    logger.info(
        f"INTEGRATION | FROM={source} | TO={target} | "
        f"STATUS={status} | {details}"
    )
