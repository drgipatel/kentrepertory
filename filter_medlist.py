import csv
import re

def parse_single_line_csv(filepath):
    """Parse a CSV file that's all on one line by splitting on record pattern"""
    with open(filepath, 'r') as f:
        content = f.read().strip()
    
    pattern = r'(?="https://qrickit\.com/api/qr\?d=\d+)'
    records = re.split(pattern, content)
    records = [r for r in records if r.strip()]
    
    parsed_data = []
    for i, record in enumerate(records):
        try:
            if not record.startswith('"'):
                record = '"' + record
            reader = csv.reader([record])
            row = next(reader)
            parsed_data.append(row)
        except Exception as e:
            print(f"Error parsing record {i}: {e}")
            continue
    
    return parsed_data

def extract_first_100_rco():
    """Extract RCO values from first 100 symptoms records"""
    data = parse_single_line_csv('symptoms_ori.csv')
    
    # Get first 100 RCO values
    rco_values = []
    for i, row in enumerate(data[:100]):
        if len(row) >= 3:
            rco = row[2]
            rco_values.append(rco)
    
    print(f"Extracted {len(rco_values)} RCO values from first 100 symptoms")
    print(f"First 10 RCO values: {rco_values[:10]}")
    
    return rco_values

def filter_medlist_by_rco(rco_values):
    """Filter medlist_ori.csv to only include records with matching RCO values"""
    rco_set = set(rco_values)
    filtered_records = []
    
    with open('medlist_ori.csv', 'r') as f:
        reader = csv.reader(f)
        rows = list(reader)
    
    print(f"Total medlist records: {len(rows)}")
    
    for row in rows:
        if len(row) >= 2:
            rco = row[1]  # Column 1 is RCO
            if rco in rco_set:
                filtered_records.append(row)
    
    print(f"Filtered to {len(filtered_records)} records matching first 100 RCO values")
    
    # Save filtered records
    with open('medlist_filtered.csv', 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerows(filtered_records)
    
    print("Saved filtered records to medlist_filtered.csv")
    
    return filtered_records

if __name__ == "__main__":
    rco_values = extract_first_100_rco()
    filtered_medlist = filter_medlist_by_rco(rco_values)
