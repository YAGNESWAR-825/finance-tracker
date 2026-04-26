"""
Automated build script for Personal Finance Tracker
Builds installable executables for Windows, macOS, and Linux
"""
import os
import sys
import subprocess
import shutil
import platform

APP_NAME = "PersonalFinanceTracker"
VERSION = "1.0.0"

def print_header(message):
    """Print a formatted header"""
    print("\n" + "="*60)
    print(f"  {message}")
    print("="*60 + "\n")

def check_dependencies():
    """Check if required tools are installed"""
    print_header("Checking Dependencies")
    
    required = ['pyinstaller']
    missing = []
    
    for package in required:
        try:
            __import__(package)
            print(f"✅ {package} found")
        except ImportError:
            missing.append(package)
            print(f"❌ {package} not found")
    
    if missing:
        print(f"\n⚠️  Installing missing dependencies: {', '.join(missing)}")
        subprocess.check_call([sys.executable, '-m', 'pip', 'install'] + missing)
        print("✅ All dependencies installed!")
    else:
        print("✅ All dependencies satisfied!")

def clean_build():
    """Clean previous build artifacts"""
    print_header("Cleaning Previous Builds")
    
    dirs_to_clean = ['build', 'dist', '__pycache__']
    for dir_name in dirs_to_clean:
        if os.path.exists(dir_name):
            shutil.rmtree(dir_name)
            print(f"🗑️  Removed {dir_name}/")
    
    # Clean .pyc files
    for root, dirs, files in os.walk('.'):
        for file in files:
            if file.endswith('.pyc'):
                os.remove(os.path.join(root, file))
    
    print("✅ Build environment cleaned!")

def build_executable():
    """Build the executable using PyInstaller"""
    print_header(f"Building Executable for {platform.system()}")
    
    # Basic PyInstaller command
    cmd = [
        'pyinstaller',
        '--name', APP_NAME,
        '--onefile',
        '--windowed',  # No console window
        '--clean',
        '--noconfirm',
    ]
    
    # Add icon if exists
    if platform.system() == 'Windows':
        if os.path.exists('icon.ico'):
            cmd.extend(['--icon', 'icon.ico'])
    elif platform.system() == 'Darwin':  # macOS
        if os.path.exists('icon.icns'):
            cmd.extend(['--icon', 'icon.icns'])
    
    # Add main script
    cmd.append('main_app.py')
    
    print(f"Running: {' '.join(cmd)}")
    
    try:
        subprocess.check_call(cmd)
        print("✅ Build successful!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Build failed: {e}")
        return False

def create_installer_windows():
    """Create Windows installer using Inno Setup"""
    print_header("Creating Windows Installer")
    
    # Check if Inno Setup is installed
    inno_setup_path = r"C:\Program Files (x86)\Inno Setup 6\ISCC.exe"
    
    if not os.path.exists(inno_setup_path):
        print("⚠️  Inno Setup not found. Skipping installer creation.")
        print("   Download from: https://jrsoftware.org/isinfo.php")
        return
    
    # Create Inno Setup script
    iss_script = f"""
[Setup]
AppName={APP_NAME}
AppVersion={VERSION}
DefaultDirName={{pf}}\\{APP_NAME}
DefaultGroupName={APP_NAME}
OutputDir=dist
OutputBaseFilename={APP_NAME}-{VERSION}-Setup
Compression=lzma
SolidCompression=yes

[Files]
Source: "dist\\{APP_NAME}.exe"; DestDir: "{{app}}"; Flags: ignoreversion

[Icons]
Name: "{{group}}\\{APP_NAME}"; Filename: "{{app}}\\{APP_NAME}.exe"
Name: "{{commondesktop}}\\{APP_NAME}"; Filename: "{{app}}\\{APP_NAME}.exe"

[Run]
Filename: "{{app}}\\{APP_NAME}.exe"; Description: "Launch {APP_NAME}"; Flags: postinstall nowait skipifsilent
"""
    
    with open('installer.iss', 'w') as f:
        f.write(iss_script)
    
    try:
        subprocess.check_call([inno_setup_path, 'installer.iss'])
        print("✅ Windows installer created!")
    except subprocess.CalledProcessError:
        print("❌ Failed to create installer")

def create_dmg_macos():
    """Create macOS DMG installer"""
    print_header("Creating macOS DMG")
    
    if platform.system() != 'Darwin':
        print("⚠️  Not on macOS, skipping DMG creation")
        return
    
    # Create DMG using hdiutil
    dmg_name = f"dist/{APP_NAME}-{VERSION}.dmg"
    app_path = f"dist/{APP_NAME}.app"
    
    if not os.path.exists(app_path):
        print(f"❌ {app_path} not found")
        return
    
    cmd = [
        'hdiutil', 'create',
        '-volname', APP_NAME,
        '-srcfolder', app_path,
        '-ov', '-format', 'UDZO',
        dmg_name
    ]
    
    try:
        subprocess.check_call(cmd)
        print(f"✅ DMG created: {dmg_name}")
    except subprocess.CalledProcessError:
        print("❌ Failed to create DMG")

def create_appimage_linux():
    """Create Linux AppImage"""
    print_header("Creating Linux AppImage")
    
    if platform.system() != 'Linux':
        print("⚠️  Not on Linux, skipping AppImage creation")
        return
    
    print("ℹ️  AppImage creation requires appimagetool")
    print("   Follow: https://appimage.org/")

def print_results():
    """Print build results"""
    print_header("Build Complete!")
    
    print("📦 Output files:")
    
    if os.path.exists('dist'):
        for item in os.listdir('dist'):
            size = os.path.getsize(os.path.join('dist', item))
            size_mb = size / (1024 * 1024)
            print(f"   📄 {item} ({size_mb:.2f} MB)")
    
    print("\n🎉 Your application is ready to distribute!")
    print(f"\n📁 Find your installer in the 'dist' folder")

def main():
    """Main build process"""
    print_header(f"Building {APP_NAME} v{VERSION}")
    print(f"Platform: {platform.system()}")
    print(f"Python: {sys.version}")
    
    # Step 1: Check dependencies
    check_dependencies()
    
    # Step 2: Clean previous builds
    clean_build()
    
    # Step 3: Build executable
    if not build_executable():
        print("\n❌ Build failed!")
        sys.exit(1)
    
    # Step 4: Create platform-specific installer
    if platform.system() == 'Windows':
        create_installer_windows()
    elif platform.system() == 'Darwin':
        create_dmg_macos()
    elif platform.system() == 'Linux':
        create_appimage_linux()
    
    # Step 5: Print results
    print_results()

if __name__ == '__main__':
    main()