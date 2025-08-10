import csv
import statistics

def read_csv_data(filename):
    """Read student data from CSV file"""
    data = []
    try:
        with open(filename, 'r') as file:
            reader = csv.DictReader(file)
            for row in reader:
                data.append(row)
        return data
    except FileNotFoundError:
        print(f"Error: File {filename} not found")
        return []

def calculate_averages(data):
    """Calculate average grades by subject"""
    subjects = {}
    for row in data:
        subject = row['subject']
        grade = float(row['grade'])
        if subject not in subjects:
            subjects[subject] = []
        subjects[subject].append(grade)
    
    averages = {}
    for subject, grades in subjects.items():
        averages[subject] = statistics.mean(grades)
    
    return averages

def find_top_students(data):
    """Find students with highest grades by subject"""
    subjects = {}
    for row in data:
        subject = row['subject']
        grade = float(row['grade'])
        if subject not in subjects:
            subjects[subject] = {'name': row['name'], 'grade': grade}
        elif grade > subjects[subject]['grade']:
            subjects[subject] = {'name': row['name'], 'grade': grade}
    
    return subjects

def generate_summary(data):
    """Generate summary report"""
    total_students = len(set(row['student_id'] for row in data))
    grades = [float(row['grade']) for row in data]
    overall_avg = statistics.mean(grades)
    
    print(f"Summary Report:")
    print(f"Total students: {total_students}")
    print(f"Overall average grade: {overall_avg:.2f}")
    
    # Grade distribution
    grade_ranges = {'A (90-100)': 0, 'B (80-89)': 0, 'C (70-79)': 0, 'D (60-69)': 0, 'F (0-59)': 0}
    for grade in grades:
        if grade >= 90: grade_ranges['A (90-100)'] += 1
        elif grade >= 80: grade_ranges['B (80-89)'] += 1
        elif grade >= 70: grade_ranges['C (70-79)'] += 1
        elif grade >= 60: grade_ranges['D (60-69)'] += 1
        else: grade_ranges['F (0-59)'] += 1
    
    print("Grade distribution:")
    for range_name, count in grade_ranges.items():
        print(f"  {range_name}: {count}")

def export_results(data, filename):
    """Export results to CSV with additional fields"""
    try:
        with open(filename, 'w', newline='') as file:
            fieldnames = ['student_id', 'name', 'subject', 'grade', 'grade_letter', 'performance']
            writer = csv.DictWriter(file, fieldnames=fieldnames)
            writer.writeheader()
            
            for row in data:
                grade = float(row['grade'])
                # Determine grade letter
                if grade >= 90: grade_letter = 'A'
                elif grade >= 80: grade_letter = 'B'
                elif grade >= 70: grade_letter = 'C'
                elif grade >= 60: grade_letter = 'D'
                else: grade_letter = 'F'
                
                # Determine performance category
                if grade >= 90: performance = 'Excellent'
                elif grade >= 80: performance = 'Good'
                elif grade >= 70: performance = 'Average'
                elif grade >= 60: performance = 'Below Average'
                else: performance = 'Poor'
                
                writer.writerow({
                    'student_id': row['student_id'],
                    'name': row['name'],
                    'subject': row['subject'],
                    'grade': row['grade'],
                    'grade_letter': grade_letter,
                    'performance': performance
                })
        
        print(f"Results exported to {filename}")
        
    except Exception as e:
        print(f"Error exporting results: {e}")

def main():
    filename = 'student_grades.csv'
    data = read_csv_data(filename)
    
    if not data:
        return
    
    # Calculate averages
    averages = calculate_averages(data)
    print("Average grades by subject:")
    for subject, avg in averages.items():
        print(f"{subject}: {avg:.2f}")
    
    # Find top students
    top_students = find_top_students(data)
    print("\nTop students by subject:")
    for subject, student in top_students.items():
        print(f"{subject}: {student['name']} - {student['grade']}")
    
    # Generate summary
    generate_summary(data)
    
    # Export results
    export_results(data, 'enhanced_grades.csv')

if __name__ == "__main__":
    main()