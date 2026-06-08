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
            print(f"Error parsing record {i}: {e}")
            continue
    
    return parsed_data

def generate_sample_book():
    """Generate sample book output from symptoms data"""
    data = parse_single_line_csv('symptoms_ori.csv')
    
    # Group by chapter
    chapters = defaultdict(list)
    for row in data:
        if len(row) >= 39:
            rco = row[2]
            chapter = row[38]
            symptom_name = row[19]
            rubric_full = row[22]
            
            chapters[chapter].append({
                'rco': rco,
                'symptom': symptom_name,
                'rubric': rubric_full
            })
    
    # Generate HTML output
    html_output = """<!DOCTYPE html>
<html>
<head>
    <title>Kent Repertory - Sample</title>
    <style>
        body { font-family: 'Times New Roman', serif; max-width: 800px; margin: 0 auto; padding: 20px; }
        .chapter { font-size: 24px; font-weight: bold; margin-top: 30px; margin-bottom: 15px; text-transform: uppercase; }
        .rubric { font-size: 14px; margin: 8px 0; padding-left: 20px; }
        .rco { font-size: 10px; color: #666; }
        .medicines { font-size: 12px; color: #333; padding-left: 40px; font-style: italic; }
    </style>
</head>
<body>
    <h1 style="text-align: center;">KENT REPERTORY - SAMPLE OUTPUT</h1>
"""
    
    # Show first 3 chapters with sample data
    chapter_count = 0
    for chapter in sorted(chapters.keys()):
        if chapter_count >= 3:
            break
        if not chapter:
            continue
            
        html_output += f'<div class="chapter">{chapter}</div>\n'
        
        # Show first 5 rubrics per chapter
        rubric_count = 0
        for item in chapters[chapter]:
            if rubric_count >= 5:
                break
            
            html_output += f'<div class="rubric">\n'
            html_output += f'    <span class="rco">({item["rco"]})</span> {item["rubric"]}\n'
            html_output += f'    <div class="medicines">[Medicines will appear here from medlist_ori]</div>\n'
            html_output += f'</div>\n'
            rubric_count += 1
        
        chapter_count += 1
    
    html_output += """
</body>
</html>
"""
    
    with open('sample_book_output.html', 'w') as f:
        f.write(html_output)
    
    print("Sample book output generated: sample_book_output.html")
    print(f"Total chapters found: {len(chapters)}")
    print(f"Chapters in sample: 3")
    
    # Print sample to console
    print("\n" + "="*80)
    print("SAMPLE OUTPUT (Console Preview):")
    print("="*80)
    
    chapter_count = 0
    for chapter in sorted(chapters.keys()):
        if chapter_count >= 3:
            break
        if not chapter:
            continue
            
        print(f"\n{chapter.upper()}")
        print("-" * 80)
        
        rubric_count = 0
        for item in chapters[chapter]:
            if rubric_count >= 5:
                break
            print(f"  ({item['rco']}) {item['rubric']}")
            print(f"      [Medicines: am-c., anac., ant-c., ...]")
            rubric_count += 1
        
        chapter_count += 1

if __name__ == "__main__":
    generate_sample_book()
