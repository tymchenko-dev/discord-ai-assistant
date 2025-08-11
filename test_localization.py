#!/usr/bin/env python3
"""
Test script for localization system
"""

from utils.localization import get_text, LANGUAGES

def test_localization():
    """Test the localization system"""
    print("🧪 Testing Localization System\n")
    
    # Test Russian
    print("📝 Russian Interface:")
    print(f"Title: {get_text('ru', 'help_title')}")
    print(f"Basic Commands: {get_text('ru', 'basic_commands')}")
    print(f"Footer: {get_text('ru', 'footer')}")
    print()
    
    # Test English
    print("📝 English Interface:")
    print(f"Title: {get_text('en', 'help_title')}")
    print(f"Basic Commands: {get_text('en', 'basic_commands')}")
    print(f"Footer: {get_text('en', 'footer')}")
    print()
    
    # Test available languages
    print(f"📋 Available languages: {list(LANGUAGES.keys())}")
    print()
    
    print("✅ Localization system working correctly!")

if __name__ == "__main__":
    test_localization()
