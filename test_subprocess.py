#!/usr/bin/env python3
import subprocess
import sys

def test_subprocess():
    """Test subprocess functionality"""
    
    # Test 1: Simple command
    result = subprocess.run(['echo', 'Hello, World!'], capture_output=True, text=True)
    print(f"Test 1 - Echo command:")
    print(f"  stdout: {result.stdout.strip()}")
    print(f"  return code: {result.returncode}")
    print()
    
    # Test 2: Command with pipe
    result = subprocess.run('echo "Testing pipes" | wc -w', shell=True, capture_output=True, text=True)
    print(f"Test 2 - Piped command:")
    print(f"  word count: {result.stdout.strip()}")
    print(f"  return code: {result.returncode}")
    print()
    
    # Test 3: Python subprocess
    result = subprocess.run([sys.executable, '-c', 'print("Python subprocess works!")'], 
                          capture_output=True, text=True)
    print(f"Test 3 - Python subprocess:")
    print(f"  output: {result.stdout.strip()}")
    print(f"  return code: {result.returncode}")
    print()
    
    # Test 4: Error handling
    result = subprocess.run(['ls', '/nonexistent'], capture_output=True, text=True)
    print(f"Test 4 - Error handling:")
    print(f"  stderr: {result.stderr.strip()}")
    print(f"  return code: {result.returncode}")
    
    return True

if __name__ == "__main__":
    print("Running subprocess tests...\n")
    test_subprocess()
    print("\nAll tests completed!")