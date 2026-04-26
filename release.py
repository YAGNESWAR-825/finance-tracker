"""
Automated GitHub Release Script
Builds and publishes your app to GitHub
"""
import os
import subprocess
import sys
from datetime import datetime

VERSION = "1.0.0"
APP_NAME = "PersonalFinanceTracker"

def check_git():
    """Check if git is initialized"""
    if not os.path.exists('.git'):
        print("📁 Initializing Git repository...")
        subprocess.run(['git', 'init'])
        subprocess.run(['git', 'branch', '-M', 'main'])
        print("✅ Git initialized!")
        return False
    return True

def build_app():
    """Build the application"""
    print("\n🔨 Building application...")
    
    cmd = [
        'pyinstaller',
        '--name', APP_NAME,
        '--onefile',
        '--windowed',
        '--clean',
        'main_app.py'
    ]
    
    try:
        subprocess.run(cmd, check=True)
        print("✅ Build successful!")
        return True
    except subprocess.CalledProcessError:
        print("❌ Build failed!")
        return False

def create_release_notes():
    """Create release notes"""
    notes = f"""# Personal Finance Tracker v{VERSION}

## 🎉 Features

- ✅ Track income and expenses
- ✅ Set monthly budgets
- ✅ Budget alerts and notifications
- ✅ Visual charts and analytics
- ✅ Recurring expenses
- ✅ Category management
- ✅ Export to CSV
- ✅ Generate reports

## 📥 Installation

1. Download `{APP_NAME}.exe`
2. Run the installer
3. Launch from Start Menu

## 💻 System Requirements

- Windows 10/11
- 4GB RAM
- 100MB free space

## 🐛 Bug Fixes

- Initial release

## 📝 Notes

This is a standalone application - no Python required!
"""
    
    with open('RELEASE_NOTES.md', 'w') as f:
        f.write(notes)
    
    return notes

def commit_and_push():
    """Commit and push to GitHub"""
    print("\n📤 Pushing to GitHub...")
    
    subprocess.run(['git', 'add', '.'])
    subprocess.run(['git', 'commit', '-m', f'Release v{VERSION}'])
    
    # Check if remote exists
    result = subprocess.run(['git', 'remote'], capture_output=True, text=True)
    
    if 'origin' not in result.stdout:
        print("\n⚠️  No remote repository configured!")
        print("\nTo add remote:")
        print("git remote add origin https://github.com/yourusername/finance-tracker.git")
        return False
    
    try:
        subprocess.run(['git', 'push', 'origin', 'main'], check=True)
        print("✅ Pushed to GitHub!")
        return True
    except subprocess.CalledProcessError:
        print("❌ Push failed! Make sure you have permissions.")
        return False

def create_github_release():
    """Create GitHub release"""
    print("\n🏷️  Creating GitHub release...")
    
    # Check if gh CLI is installed
    try:
        subprocess.run(['gh', '--version'], capture_output=True, check=True)
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("❌ GitHub CLI not installed!")
        print("\nInstall from: https://cli.github.com/")
        print("\nManual steps:")
        print("1. Go to your GitHub repo")
        print("2. Click 'Releases' → 'Create new release'")
        print(f"3. Tag: v{VERSION}")
        print(f"4. Upload: dist/{APP_NAME}.exe")
        return False
    
    notes = create_release_notes()
    
    exe_path = f'dist/{APP_NAME}.exe'
    if not os.path.exists(exe_path):
        print(f"❌ Executable not found: {exe_path}")
        return False
    
    cmd = [
        'gh', 'release', 'create',
        f'v{VERSION}',
        exe_path,
        '--title', f'v{VERSION}',
        '--notes', notes
    ]
    
    try:
        subprocess.run(cmd, check=True)
        print("\n✅ GitHub release created!")
        print(f"\n🎉 Your app is now available for download!")
        print(f"\n📥 Download link:")
        
        # Get repo info
        result = subprocess.run(['gh', 'repo', 'view', '--json', 'url'], 
                              capture_output=True, text=True)
        if result.returncode == 0:
            import json
            repo_url = json.loads(result.stdout)['url']
            print(f"{repo_url}/releases/download/v{VERSION}/{APP_NAME}.exe")
        
        return True
    except subprocess.CalledProcessError:
        print("❌ Failed to create release!")
        return False

def main():
    """Main release process"""
    print("="*60)
    print(f"  📦 Release Process for {APP_NAME} v{VERSION}")
    print("="*60)
    
    # Step 1: Build
    if not build_app():
        sys.exit(1)
    
    # Step 2: Check Git
    check_git()
    
    # Step 3: Commit and push
    if not commit_and_push():
        print("\n⚠️  Continue anyway? (y/n)")
        if input().lower() != 'y':
            sys.exit(1)
    
    # Step 4: Create release
    create_github_release()
    
    print("\n" + "="*60)
    print("  🎉 Release process complete!")
    print("="*60)
    print("\nNext steps:")
    print("1. Test the download link")
    print("2. Share on social media")
    print("3. Add to your portfolio")
    print("4. Gather user feedback")

if __name__ == '__main__':
    main()