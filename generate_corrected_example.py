import csv
import re
from collections import defaultdict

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
            continue
    
    return parsed_data

def load_medlist_data():
    """Load filtered medlist data"""
    medlist_by_rco = defaultdict(list)
    with open('medlist_filtered.csv', 'r') as f:
        reader = csv.reader(f)
        for row in reader:
            if len(row) >= 11:
                rco = row[1]
                grade = row[7]  # Column 7 is grade
                medicine_abbrev = row[10]  # Column 10 is medicine abbreviation
                medlist_by_rco[rco].append({
                    'grade': grade,
                    'abbrev': medicine_abbrev
                })
    return medlist_by_rco

def generate_corrected_example():
    """Generate corrected book example matching user's format"""
    symptoms_data = parse_single_line_csv('symptoms_ori.csv')
    medlist_by_rco = load_medlist_data()
    
    # Group by chapter
    chapters = defaultdict(list)
    for row in symptoms_data[:100]:
        if len(row) >= 39:
            rco = row[2]
            chapter = row[38]
            rubric_full = row[22]
            
            chapters[chapter].append({
                'rco': rco,
                'rubric': rubric_full,
                'medicines': medlist_by_rco.get(rco, [])
            })
    
    # Generate text output matching user's format
    output_lines = []
    
    # Show first 2 chapters
    chapter_count = 0
    for chapter in sorted(chapters.keys()):
        if chapter_count >= 2:
            break
        if not chapter:
            continue
        
        for item in chapters[chapter]:
            # Format medicines as comma-separated with periods
            medicines_str = ''
            if item['medicines']:
                med_list = [f'{med["abbrev"]}.' for med in item['medicines']]
                medicines_str = ', '.join(med_list)
            
            # Format: CHAPTER : RUBRIC : KP-X. RCO
            # or CHAPTER : RUBRIC : KP-X. RCO\nmedicines
            
            # Extract KP code from rubric
            kp_match = re.search(r'KP-\d+', item['rubric'])
            kp_code = kp_match.group(0) if kp_match else ''
            
            # Remove KP code from rubric for cleaner display
            rubric_clean = re.sub(r'\s*:\s*KP-\d+', '', item['rubric'])
            
            line = f'{chapter} : {rubric_clean} : {kp_code}. {item["rco"]}'
            output_lines.append(line)
            
            if medicines_str:
                output_lines.append(medicines_str)
        
        chapter_count += 1
    
    # Save to file
    with open('corrected_example.txt', 'w') as f:
        f.write('\n'.join(output_lines))
    
    print("Corrected example generated: corrected_example.txt")
    print("\n" + "="*80)
    print("CORRECTED EXAMPLE (Console Preview):")
    print("="*80)
    print('\n'.join(output_lines[:30]))  # Show first 30 lines

if __name__ == "__main__":
    generate_corrected_example()
