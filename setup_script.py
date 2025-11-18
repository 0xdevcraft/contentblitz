# setup.py - ContentBlitz Setup Script
"""
Automated setup script for ContentBlitz
Handles installation, configuration, and initial setup
"""

import os
import sys
import subprocess
import platform
from pathlib import Path

class ContentBlitzSetup:
    def __init__(self):
        self.project_root = Path(__file__).parent
        self.venv_path = self.project_root / "venv"
        self.env_file = self.project_root / ".env"
        
    def print_header(self, text):
        """Print formatted header"""
        print("\n" + "="*60)
        print(f"  {text}")
        print("="*60 + "\n")
    
    def print_step(self, step, text):
        """Print step information"""
        print(f"[Step {step}] {text}")
    
    def check_python_version(self):
        """Check if Python version is compatible"""
        self.print_step(1, "Checking Python version...")
        
        version = sys.version_info
        if version.major < 3 or (version.major == 3 and version.minor < 9):
            print("❌ Python 3.9 or higher is required!")
            print(f"   Current version: {version.major}.{version.minor}.{version.micro}")
            sys.exit(1)
        
        print(f"✅ Python {version.major}.{version.minor}.{version.micro} detected")
    
    def create_virtual_environment(self):
        """Create virtual environment"""
        self.print_step(2, "Creating virtual environment...")
        
        if self.venv_path.exists():
            print("⚠️  Virtual environment already exists. Skipping...")
            return
        
        try:
            subprocess.run([sys.executable, "-m", "venv", str(self.venv_path)], check=True)
            print("✅ Virtual environment created")
        except subprocess.CalledProcessError as e:
            print(f"❌ Failed to create virtual environment: {e}")
            sys.exit(1)
    
    def get_pip_command(self):
        """Get pip command based on OS"""
        if platform.system() == "Windows":
            return str(self.venv_path / "Scripts" / "pip")
        else:
            return str(self.venv_path / "bin" / "pip")
    
    def install_dependencies(self):
        """Install Python dependencies"""
        self.print_step(3, "Installing dependencies...")
        
        pip_cmd = self.get_pip_command()
        requirements_file = self.project_root / "requirements.txt"
        
        if not requirements_file.exists():
            print("❌ requirements.txt not found!")
            sys.exit(1)
        
        try:
            # Upgrade pip first
            subprocess.run([pip_cmd, "install", "--upgrade", "pip"], check=True)
            
            # Install requirements
            subprocess.run([pip_cmd, "install", "-r", str(requirements_file)], check=True)
            print("✅ All dependencies installed")
        except subprocess.CalledProcessError as e:
            print(f"❌ Failed to install dependencies: {e}")
            sys.exit(1)
    
    def setup_environment(self):
        """Setup environment variables"""
        self.print_step(4, "Setting up environment variables...")
        
        env_example = self.project_root / ".env.example"
        
        if self.env_file.exists():
            print("⚠️  .env file already exists. Skipping...")
            return
        
        if not env_example.exists():
            print("❌ .env.example not found!")
            sys.exit(1)
        
        # Copy .env.example to .env
        with open(env_example, 'r') as f:
            env_content = f.read()
        
        with open(self.env_file, 'w') as f:
            f.write(env_content)
        
        print("✅ .env file created")
        print("\n⚠️  IMPORTANT: Edit .env file and add your API keys!")
        print("   Required: OPENAI_API_KEY")
        print("   Optional: SERP_API_KEY (for web search)")
    
    def get_api_keys(self):
        """Interactively get API keys"""
        self.print_step(5, "Configuring API keys...")
        
        print("\nLet's configure your API keys:")
        print("(Press Enter to skip optional keys)\n")
        
        # OpenAI API Key (required)
        openai_key = input("Enter your OpenAI API key (required): ").strip()
        while not openai_key:
            print("❌ OpenAI API key is required!")
            openai_key = input("Enter your OpenAI API key: ").strip()
        
        # SERP API Key (optional)
        serp_key = input("Enter your SERP API key (optional, press Enter to skip): ").strip()
        
        # Update .env file
        with open(self.env_file, 'r') as f:
            env_content = f.read()
        
        env_content = env_content.replace('your_openai_api_key_here', openai_key)
        
        if serp_key:
            env_content = env_content.replace('your_serpapi_key_here', serp_key)
        
        with open(self.env_file, 'w') as f:
            f.write(env_content)
        
        print("✅ API keys configured")
    
    def create_directories(self):
        """Create necessary directories"""
        self.print_step(6, "Creating project directories...")
        
        directories = [
            "chromadb_data",
            "logs",
            "exports",
            "tests"
        ]
        
        for dir_name in directories:
            dir_path = self.project_root / dir_name
            dir_path.mkdir(exist_ok=True)
        
        print("✅ Project directories created")
    
    def test_installation(self):
        """Test if installation works"""
        self.print_step(7, "Testing installation...")
        
        try:
            # Try importing key modules
            sys.path.insert(0, str(self.project_root))
            
            import openai
            import fastapi
            import chromadb
            
            print("✅ All modules imported successfully")
            return True
        except ImportError as e:
            print(f"❌ Import error: {e}")
            return False
    
    def print_next_steps(self):
        """Print next steps for user"""
        self.print_header("Setup Complete! 🎉")
        
        print("Next steps:\n")
        print("1. Activate virtual environment:")
        if platform.system() == "Windows":
            print("   venv\\Scripts\\activate")
        else:
            print("   source venv/bin/activate")
        
        print("\n2. Verify your .env file has correct API keys:")
        print("   cat .env  # or open in editor")
        
        print("\n3. Start the server:")
        print("   python main.py")
        
        print("\n4. Access the API:")
        print("   http://localhost:8000")
        print("   http://localhost:8000/docs  (API documentation)")
        
        print("\n5. Test with a sample request:")
        print("   curl -X POST http://localhost:8000/api/generate \\")
        print("        -H 'Content-Type: application/json' \\")
        print("        -d '{\"query\": \"Write a blog about AI\"}'")
        
        print("\n📚 Documentation: README.md")
        print("🐛 Issues: https://github.com/yourusername/contentblitz/issues")
        print("\nHappy content creating! 🚀\n")
    
    def run(self):
        """Run complete setup process"""
        self.print_header("ContentBlitz Setup Wizard")
        
        try:
            self.check_python_version()
            self.create_virtual_environment()
            self.install_dependencies()
            self.setup_environment()
            
            # Ask if user wants to configure API keys interactively
            configure = input("\nWould you like to configure API keys now? (y/n): ").lower()
            if configure == 'y':
                self.get_api_keys()
            else:
                print("\n⚠️  Remember to edit .env file and add your API keys before running!")
            
            self.create_directories()
            self.test_installation()
            self.print_next_steps()
            
        except KeyboardInterrupt:
            print("\n\n❌ Setup cancelled by user")
            sys.exit(1)
        except Exception as e:
            print(f"\n❌ Setup failed: {e}")
            sys.exit(1)

def main():
    """Main entry point"""
    setup = ContentBlitzSetup()
    setup.run()

if __name__ == "__main__":
    main()
