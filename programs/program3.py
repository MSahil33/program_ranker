import pandas as pd

def analyze_student_grades(csv_file):
    """Analyze student grades with basic functionality"""
    try:
        # Read CSV file
        df = pd.read_csv(csv_file)
        
        # Check for missing data
        missing_data = df.isnull().sum()
        if missing_data.sum() > 0:
            print("Warning: Missing data detected")
            print(missing_data)
            df = df.dropna()
        
        # Basic subject analysis
        if 'subject' in df.columns and 'grade' in df.columns:
            subject_stats = df.groupby('subject')['grade'].agg(['mean', 'count'])
            print("Subject Statistics:")
            print(subject_stats)
        
        # Overall statistics
        if 'grade' in df.columns:
            overall_avg = df['grade'].mean()
            total_students = df['student_id'].nunique()
            print(f"\nOverall Statistics:")
            print(f"Total students: {total_students}")
            print(f"Average grade: {overall_avg:.2f}")
        
        # Simple grade distribution
        if 'grade' in df.columns:
            grade_bins = [0, 60, 70, 80, 90, 100]
            grade_labels = ['F', 'D', 'C', 'B', 'A']
            df['grade_category'] = pd.cut(df['grade'], bins=grade_bins, labels=grade_labels)
            distribution = df['grade_category'].value_counts().sort_index()
            print(f"\nGrade Distribution:")
            print(distribution)
        
        # Export basic results
        output_file = 'basic_analysis.csv'
        df.to_csv(output_file, index=False)
        print(f"\nBasic analysis exported to {output_file}")
        
    except FileNotFoundError:
        print("Error: CSV file not found")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    analyze_student_grades('student_grades.csv')