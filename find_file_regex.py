import re
import os

# Get the directory where this script is located
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
RESPONSES_DIR = os.path.join(SCRIPT_DIR, "data", "responses")

def findFile(pattern):
    """Search for a JSON file matching the pattern in data/responses/"""
    found = None

    if not os.path.exists(RESPONSES_DIR):
        return None

    for filename in os.listdir(RESPONSES_DIR):
        result = re.match(r"^" + pattern + r"\.json", filename)
        if result:
            found = os.path.join(RESPONSES_DIR, filename)
    return found

if __name__ == '__main__':
    import sys
    if len(sys.argv) > 1:
        print(findFile(sys.argv[1]))
