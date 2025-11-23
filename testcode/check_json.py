import json
import os

def check_json_files():
    data_folder = "data"
    files = ['topics.json', 'flashcards.json', 'lessons.json', 'students.json', 'sessions.json']
    
    for file in files:
        path = os.path.join(data_folder, file)
        print(f"\n--- Checking {file} ---")
        
        if not os.path.exists(path):
            print(f"❌ File does not exist: {path}")
            continue
            
        # Check file size
        file_size = os.path.getsize(path)
        print(f"File size: {file_size} bytes")
        
        if file_size == 0:
            print(f"❌ File is empty: {file}")
            continue
            
        # Try to read and parse JSON
        try:
            with open(path, 'r') as f:
                content = f.read()
                print(f"First 100 chars: {content[:100]}...")
                
            with open(path, 'r') as f:
                data = json.load(f)
                print(f"✅ Valid JSON - Type: {type(data)}")
                if isinstance(data, dict):
                    print(f"   Keys: {list(data.keys())}")
                elif isinstance(data, list):
                    print(f"   List length: {len(data)}")
                    
        except json.JSONDecodeError as e:
            print(f"❌ Invalid JSON: {e}")
        except Exception as e:
            print(f"❌ Error reading file: {e}")

if __name__ == "__main__":
    check_json_files()