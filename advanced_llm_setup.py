"""
Advanced LLM Setup for DocStrange
Enables more powerful language models for better extraction accuracy
"""

import os
import subprocess
from pdf_extractor import PDFExtractor

class AdvancedLLMExtractor(PDFExtractor):
    """Enhanced PDF extractor with advanced LLM capabilities"""
    
    def __init__(self, use_gpu: bool = False, llm_backend: str = "built-in"):
        """
        Initialize with advanced LLM options
        
        Args:
            use_gpu (bool): Enable GPU acceleration
            llm_backend (str): LLM backend ('built-in', 'ollama', 'openai')
        """
        self.llm_backend = llm_backend
        
        if llm_backend == "ollama":
            self._setup_ollama()
            # Initialize with Ollama backend
            from docstrange import DocumentExtractor
            self.extractor = DocumentExtractor(
                gpu=use_gpu,
                llm_backend="ollama"
            )
        elif llm_backend == "openai":
            self._setup_openai()
            # Initialize with OpenAI backend
            from docstrange import DocumentExtractor
            self.extractor = DocumentExtractor(
                gpu=use_gpu,
                llm_backend="openai"
            )
        else:
            # Use built-in LLM (your current setup)
            super().__init__(use_gpu=use_gpu)
    
    def _setup_ollama(self):
        """Setup Ollama for local LLM processing"""
        print("🔧 Setting up Ollama for advanced LLM processing...")
        
        try:
            # Check if Ollama is installed
            result = subprocess.run(["ollama", "--version"], 
                                  capture_output=True, text=True)
            if result.returncode != 0:
                print("❌ Ollama not installed. Please install from: https://ollama.ai")
                return False
            
            # Pull recommended model
            print("📥 Downloading Llama 3.2 model...")
            subprocess.run(["ollama", "pull", "llama3.2"], check=True)
            
            # Start Ollama server
            print("🚀 Starting Ollama server...")
            subprocess.Popen(["ollama", "serve"])
            
            print("✅ Ollama setup complete!")
            return True
            
        except Exception as e:
            print(f"❌ Ollama setup failed: {e}")
            return False
    
    def _setup_openai(self):
        """Setup OpenAI API for cloud LLM processing"""
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            print("❌ OPENAI_API_KEY environment variable not set")
            print("   Set it with: export OPENAI_API_KEY='your-api-key'")
            return False
        
        print("✅ OpenAI API configured")
        return True
    
    def get_llm_info(self):
        """Get information about the current LLM setup"""
        if self.llm_backend == "ollama":
            return {
                "backend": "Ollama",
                "model": "Llama 3.2 (7B parameters)",
                "location": "Local",
                "privacy": "100% Private",
                "cost": "Free",
                "performance": "High accuracy"
            }
        elif self.llm_backend == "openai":
            return {
                "backend": "OpenAI",
                "model": "GPT-3.5/GPT-4",
                "location": "Cloud",
                "privacy": "Data sent to OpenAI",
                "cost": "Pay per API call",
                "performance": "Highest accuracy"
            }
        else:
            return {
                "backend": "Built-in",
                "model": "DocStrange Transformer",
                "location": "Local",
                "privacy": "100% Private", 
                "cost": "Free",
                "performance": "Good accuracy"
            }

# Usage examples
if __name__ == "__main__":
    # Current setup (built-in LLM)
    extractor_basic = AdvancedLLMExtractor(use_gpu=True)
    
    # Advanced setup with Ollama (more powerful)
    # extractor_ollama = AdvancedLLMExtractor(use_gpu=True, llm_backend="ollama")
    
    # Cloud setup with OpenAI (most powerful)
    # extractor_openai = AdvancedLLMExtractor(use_gpu=True, llm_backend="openai")
    
    print("LLM Configuration:", extractor_basic.get_llm_info())
