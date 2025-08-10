import csv
import os

def basic_grade_processor(filename):
    """Basic grade processing with minimal functionality"""
    if not os.path.exists(filename):
        print(f"Error: File {filename} does not exist")
        return
    
    try:
        with open(filename, 'r') as file:
            reader = csv.reader(file)
            header = next(reader)
            print(f"File headers: {header}")
            
            # Basic data reading
            data = []
            for row in reader:
                if len(row) >= 4:
                    data.append({
                        'student_id': row[0],
                        'name': row[1], 
                        'subject': row[2],
                        'grade': float(row[3])
                    })
            
            print(f"Total records read: {len(data)}")
            
            # Simple subject count
            subjects = set(row['subject'] for row in data)
            print(f"Subjects found: {list(subjects)}")
            
            # Basic grade info
            if data:
                grades = [row['grade'] for row in data]
                print(f"Grade range: {min(grades)} - {max(grades)}")
                print(f"Average grade: {sum(grades) / len(grades):.2f}")
            
            # Export basic results
            output_file = 'basic_output.csv'
            with open(output_file, 'w', newline='') as outfile:
                writer = csv.writer(outfile)
                writer.writerow(['student_id', 'name', 'subject', 'grade', 'status'])
                
                for row in data:
                    status = 'Pass' if row['grade'] >= 60 else 'Fail'
                    writer.writerow([row['student_id'], row['name'], row['subject'], row['grade'], status])
            
            print(f"Basic results exported to {output_file}")
            
    except Exception as e:
        print(f"Error processing file: {e}")

if __name__ == "__main__":
    basic_grade_processor('student_grades.csv')