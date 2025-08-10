import pandas as pd
import numpy as np

def process_student_grades(csv_file):
    """Process student grades and provide analysis"""
    try:
        # Read CSV file
        df = pd.read_csv(csv_file)
        
        # Calculate average grade for each subject
        subject_avg = df.groupby('subject')['grade'].mean()
        print("Average grades by subject:")
        print(subject_avg)
        
        # Find highest grade student for each subject
        highest_students = df.loc[df.groupby('subject')['grade'].idxmax()]
        print("\nStudents with highest grades by subject:")
        print(highest_students[['name', 'subject', 'grade']])
        
        # Generate summary report
        total_students = len(df['student_id'].unique())
        overall_avg = df['grade'].mean()
        grade_distribution = df['grade'].value_counts().sort_index()
        
        print(f"\nSummary Report:")
        print(f"Total students: {total_students}")
        print(f"Overall average grade: {overall_avg:.2f}")
        print(f"Grade distribution:\n{grade_distribution}")
        
        # Export results
        df['grade_category'] = pd.cut(df['grade'], bins=[0, 60, 70, 80, 90, 100], 
                                    labels=['F', 'D', 'C', 'B', 'A'])
        df.to_csv('processed_grades.csv', index=False)
        print("\nResults exported to processed_grades.csv")
        
    except FileNotFoundError:
        print("Error: CSV file not found")
    except Exception as e:
        print(f"Error processing data: {e}")

if __name__ == "__main__":
    process_student_grades('student_grades.csv')