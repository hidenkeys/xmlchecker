#!/usr/bin/env python3
import subprocess
import sys
import os

def install_pyinstaller():
    """Install PyInstaller if not already installed"""
    try:
        import PyInstaller
        print("✅ PyInstaller already installed")
    except ImportError:
        print("📦 Installing PyInstaller...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])
        print("✅ PyInstaller installed successfully")

def build_executable():
    """Build the executable"""
    print("🔨 Building executable...")
    
    # PyInstaller command
    cmd = [
        "pyinstaller",
        "--onefile",  # Single executable file
        "--windowed",  # No console window (for GUI apps)
        "--name", "XMLPatternChecker",  # Name of the executable
        "--add-data", "*.xml:.",  # Include all XML files
        "xml_checker_web.py"
    ]
    
    try:
        subprocess.check_call(cmd)
        print("✅ Executable built successfully!")
        print("📁 Find your executable in the 'dist' folder")
        print("💡 The executable will be named 'XMLPatternChecker' (or 'XMLPatternChecker.exe' on Windows)")
    except subprocess.CalledProcessError as e:
        print(f"❌ Build failed: {e}")
        return False
    
    return True

def create_launcher_script():
    """Create a simple launcher script"""
    launcher_content = '''#!/usr/bin/env python3
import webbrowser
import time
import subprocess
import sys
import os

def main():
    print("🚀 Starting XML Pattern Checker...")
    
    # Start the web server
    try:
        process = subprocess.Popen([sys.executable, "xml_checker_web.py"])
        
        # Wait a moment for server to start
        time.sleep(2)
        
        # Open browser
        webbrowser.open("http://localhost:8000")
        
        print("🌐 Web interface opened in your browser")
        print("Press Ctrl+C to stop the server")
        
        # Wait for the process
        process.wait()
        
    except KeyboardInterrupt:
        print("\\n👋 Shutting down...")
        process.terminate()
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    main()
'''
    
    with open('launch_xml_checker.py', 'w') as f:
        f.write(launcher_content)
    
    print("✅ Created launcher script: launch_xml_checker.py")

if __name__ == "__main__":
    print("🔧 XML Pattern Checker - Executable Builder")
    print("=" * 50)
    
    # Install PyInstaller
    install_pyinstaller()
    
    # Create launcher
    create_launcher_script()
    
    # Build executable
    if build_executable():
        print("\\n🎉 Build completed successfully!")
        print("\\n📋 How to use:")
        print("1. Find 'XMLPatternChecker' in the 'dist' folder")
        print("2. Copy your XML template files to the same folder as the executable")
        print("3. Double-click the executable to run")
        print("4. Or run: ./launch_xml_checker.py for development")
    else:
        print("\\n❌ Build failed. Try running manually:")
        print("pip install pyinstaller")
        print("pyinstaller --onefile --name XMLPatternChecker xml_checker_web.py")