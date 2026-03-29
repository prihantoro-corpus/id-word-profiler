<<<<<<< HEAD
import sys
import re

def extract_nya(input_file, output_file):
    # Compile regex to match words ending with 'nya'
    pattern = re.compile(r'\b\w+nya\b', re.IGNORECASE)

    with open(input_file, 'r', encoding='utf-8') as f:
        text = f.read()

    # Find all matches
    matches = pattern.findall(text)

    # Remove duplicates and sort
    matches = sorted(set(matches))

    # Write to output file
    with open(output_file, 'w', encoding='utf-8') as f:
        for word in matches:
            f.write(word + '\n')

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python3 extract_nya.py <input_file> <output_file>")
        sys.exit(1)

    input_file = sys.argv[1]
    output_file = sys.argv[2]

    extract_nya(input_file, output_file)
    print(f"Extracted words ending with 'nya' written to {output_file}")
=======
import sys
import re

def extract_nya(input_file, output_file):
    # Compile regex to match words ending with 'nya'
    pattern = re.compile(r'\b\w+nya\b', re.IGNORECASE)

    with open(input_file, 'r', encoding='utf-8') as f:
        text = f.read()

    # Find all matches
    matches = pattern.findall(text)

    # Remove duplicates and sort
    matches = sorted(set(matches))

    # Write to output file
    with open(output_file, 'w', encoding='utf-8') as f:
        for word in matches:
            f.write(word + '\n')

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python3 extract_nya.py <input_file> <output_file>")
        sys.exit(1)

    input_file = sys.argv[1]
    output_file = sys.argv[2]

    extract_nya(input_file, output_file)
    print(f"Extracted words ending with 'nya' written to {output_file}")
>>>>>>> fe6f643 (Initial commit: Indonesian Word Profiler with wordlists)
