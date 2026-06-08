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

def load_medicine_data():
    """Load medicine data"""
    medicine_map = {}
    with open('medicine_ori.csv', 'r') as f:
        reader = csv.reader(f)
        for row in reader:
            if len(row) >= 5:
                mcode = row[0]
                abbrev = row[4]
                full_name = row[7] if len(row) > 7 else ''
                medicine_map[mcode] = {
                    'abbrev': abbrev,
                    'full_name': full_name
                }
    return medicine_map

def load_medlist_data():
    """Load filtered medlist data"""
    medlist_by_rco = defaultdict(list)
    with open('medlist_filtered.csv', 'r') as f:
        reader = csv.reader(f)
        for row in reader:
            if len(row) >= 11:
                rco = row[1]
                mcode = row[6]
                grade = row[7]  # Column 7 is grade
                medicine_abbrev = row[10]  # Column 10 is medicine abbreviation
                medlist_by_rco[rco].append({
                    'mcode': mcode,
                    'grade': grade,
                    'abbrev': medicine_abbrev
                })
    return medlist_by_rco

def generate_complete_example():
    """Generate complete book example with medicines"""
    # Load all data
    symptoms_data = parse_single_line_csv('symptoms_ori.csv')
    medicine_map = load_medicine_data()
    medlist_by_rco = load_medlist_data()
    
    # Group symptoms by chapter (first 100 records only)
    chapters = defaultdict(list)
    for row in symptoms_data[:100]:
        if len(row) >= 39:
            rco = row[2]
            chapter = row[38]
            symptom_name = row[19]
            rubric_full = row[22]
            
            chapters[chapter].append({
                'rco': rco,
                'symptom': symptom_name,
                'rubric': rubric_full,
                'medicines': medlist_by_rco.get(rco, [])
            })
    
    # Generate HTML output
    html_output = """<!DOCTYPE html>
<html>
<head>
    <title>Kent Repertory - Complete Example</title>
    <style>
        body { font-family: 'Times New Roman', serif; max-width: 900px; margin: 0 auto; padding: 20px; background: #f5f5f5; }
        .container { background: white; padding: 30px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }
        h1 { text-align: center; color: #333; border-bottom: 2px solid #667eea; padding-bottom: 10px; }
        .chapter { font-size: 20px; font-weight: bold; margin-top: 25px; margin-bottom: 12px; text-transform: uppercase; color: #667eea; }
        .rubric { font-size: 14px; margin: 8px 0; padding: 8px 15px; background: #f9f9f9; border-left: 3px solid #667eea; }
        .rco { font-size: 11px; color: #999; font-weight: normal; }
        .medicines { font-size: 13px; color: #333; padding-left: 20px; margin-top: 5px; }
        .medicine-item { display: inline-block; margin-right: 15px; }
        .grade { color: #667eea; font-weight: bold; }
    </style>
</head>
<body>
    <div class="container">
        <h1>KENT REPERTORY - COMPLETE EXAMPLE</h1>
        <p style="text-align: center; color: #666; margin-bottom: 20px;">First 100 symptoms with associated medicines</p>
"""
    
    # Show first 3 chapters with complete data
    chapter_count = 0
    for chapter in sorted(chapters.keys()):
        if chapter_count >= 3:
            break
        if not chapter:
            continue
            
        html_output += f'<div class="chapter">{chapter}</div>\n'
        
        # Show all rubrics in this chapter (from first 100)
        for item in chapters[chapter]:
            medicines_html = ''
            if item['medicines']:
                for med in item['medicines'][:20]:  # Show first 20 medicines
                    medicines_html += f'<span class="medicine-item"><span class="grade">{med["grade"]}</span> {med["abbrev"]}.</span>'
                if len(item['medicines']) > 20:
                    medicines_html += f'<span class="medicine-item">... and {len(item["medicines"]) - 20} more</span>'
            else:
                medicines_html = '<em>No medicines found</em>'
            
            html_output += f'<div class="rubric">\n'
            html_output += f'    <span class="rco">({item["rco"]})</span> {item["rubric"]}\n'
            html_output += f'    <div class="medicines">{medicines_html}</div>\n'
            html_output += f'</div>\n'
        
        chapter_count += 1
    
    html_output += """
    </div>
</body>
</html>
"""
    
    with open('complete_example.html', 'w') as f:
        f.write(html_output)
    
    print("Complete example generated: complete_example.html")
    print(f"Total chapters in first 100 records: {len(chapters)}")
    print(f"Chapters in sample: 3")
    
    # Print sample to console
    print("\n" + "="*80)
    print("COMPLETE EXAMPLE (Console Preview):")
    print("="*80)
    
    chapter_count = 0
    for chapter in sorted(chapters.keys()):
        if chapter_count >= 3:
            break
        if not chapter:
            continue
            
        print(f"\n{chapter.upper()}")
        print("-" * 80)
        
        for item in chapters[chapter]:
            medicines_str = ''
            if item['medicines']:
                med_list = [f'{med["grade"]}{med["abbrev"]}.' for med in item['medicines'][:15]]
                medicines_str = ' '.join(med_list)
                if len(item['medicines']) > 15:
                    medicines_str += f' ... and {len(item["medicines"]) - 15} more'
            else:
                medicines_str = '[No medicines]'
            
            print(f"  ({item['rco']}) {item['rubric']}")
            print(f"      {medicines_str}")
        
        chapter_count += 1

if __name__ == "__main__":
    generate_complete_example()
