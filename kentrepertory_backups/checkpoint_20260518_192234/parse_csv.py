import csv
import re

def parse_single_line_csv(filepath):
    """Parse a CSV file that's all on one line by splitting on record pattern"""
    with open(filepath, 'r') as f:
        content = f.read().strip()
    
    # Split by the pattern where each record starts (QR URL)
    # Records start with "https://qrickit.com/api/qr?d=
    pattern = r'(?="https://qrickit\.com/api/qr\?d=\d+)'
    records = re.split(pattern, content)
    
    # Remove empty strings and filter
    records = [r for r in records if r.strip()]
    
    parsed_data = []
    for i, record in enumerate(records):
        try:
            # Parse each record as CSV
            # Add opening quote if needed
            if not record.startswith('"'):
                record = '"' + record
            reader = csv.reader([record])
            row = next(reader)
            parsed_data.append(row)
        except Exception as e:
            print(f"Error parsing record {i}: {e}")
            continue
    
    return parsed_data

# Parse the symptoms file
data = parse_single_line_csv('symptoms_ori.csv')
print(f"Total records parsed: {len(data)}")

if data:
    print(f"\nColumns per record: {len(data[0])}")
    print("\nFirst record:")
    for i, col in enumerate(data[0]):
        print(f"  {i}: {col}")
    
    print("\nSecond record:")
    for i, col in enumerate(data[1]):
        print(f"  {i}: {col}")
