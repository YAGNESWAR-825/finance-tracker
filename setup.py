"""
Setup script for Personal Finance Tracker
Creates an installable executable for Windows, macOS, and Linux
"""
from setuptools import setup, find_packages
import sys

APP_NAME = "Personal Finance Tracker"
VERSION = "1.0.0"
DESCRIPTION = "A professional personal finance management application"
AUTHOR = "Your Name"
AUTHOR_EMAIL = "your.email@example.com"

# Requirements
REQUIREMENTS = [
    'PyQt5>=5.15.0',
    'matplotlib>=3.3.0',
    'bcrypt>=3.2.0',
]

# Setup configuration
setup(
    name=APP_NAME.replace(" ", "-").lower(),
    version=VERSION,
    description=DESCRIPTION,
    author=AUTHOR,
    author_email=AUTHOR_EMAIL,
    packages=find_packages(),
    install_requires=REQUIREMENTS,
    entry_points={
        'console_scripts': [
            'finance-tracker=main_app:main',
        ],
    },
    classifiers=[
        'Development Status :: 4 - Beta',
        'Intended Audience :: End Users/Desktop',
        'Topic :: Office/Business :: Financial',
        'Programming Language :: Python :: 3',
        'Programming Language :: Python :: 3.7',
        'Programming Language :: Python :: 3.8',
        'Programming Language :: Python :: 3.9',
        'Programming Language :: Python :: 3.10',
    ],
    python_requires='>=3.7',
)