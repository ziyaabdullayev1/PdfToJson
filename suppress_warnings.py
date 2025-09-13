"""
Suppress common PyTorch and DocStrange warnings in production
"""

import warnings
import os
import logging

def suppress_common_warnings():
    """Suppress non-critical warnings for cleaner output"""
    
    # Suppress PyTorch warnings
    warnings.filterwarnings("ignore", category=UserWarning, module="torch")
    
    # Suppress specific warnings
    warnings.filterwarnings("ignore", message=".*Error checking compiler version.*")
    warnings.filterwarnings("ignore", message=".*TORCH_CUDA_ARCH_LIST.*")
    warnings.filterwarnings("ignore", message=".*Could not load the custom kernel.*")
    warnings.filterwarnings("ignore", message=".*DLL load failed.*")
    
    # Set environment variables to reduce warnings
    os.environ['TORCH_CUDA_ARCH_LIST'] = '7.5;8.0;8.6;8.9;9.0'  # Common GPU architectures
    
    # Reduce logging verbosity
    logging.getLogger('torch').setLevel(logging.ERROR)
    logging.getLogger('transformers').setLevel(logging.ERROR)
    
    print("✅ Warnings suppressed for cleaner output")

# Auto-suppress when imported
suppress_common_warnings()

