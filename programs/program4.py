import pandas as pd
import numpy as np
from pathlib import Path

def comprehensive_grade_analysis(csv_file):
    """Comprehensive analysis with all required functionalities"""
    try:
        # Read and validate data
        df = pd.read_csv(csv_file)
        
        # Data validation
        required_columns = ['student_id', 'name', 'subject', 'grade']
        missing_columns = [col for col in required_columns if col not in df.columns]
        if missing_columns:
            print(f"Error: Missing required columns: {missing_columns}")
            return
        
        # Handle missing data gracefully
        df_clean = df.dropna(subset=['grade'])
        if len(df_clean) < len(df):
            print(f"Warning: {len(df) - len(df_clean)} rows with missing grades were removed")
        
        # Validate grade values
        invalid_grades = df_clean[(df_clean['grade'] < 0) | (df_clean['grade'] > 100)]
        if not invalid_grades.empty:
            print(f"Warning: {len(invalid_grades)} rows have invalid grades (outside 0-100 range)")
            df_clean = df_clean[(df_clean['grade'] >= 0) & (df_clean['grade'] <= 100)]
        
        # 1. Calculate average grade for each subject
        subject_averages = df_clean.groupby('subject')['grade'].mean().round(2)
        print("1. Average grades by subject:")
        print(subject_averages)
        
        # 2. Find student with highest grade in each subject
        top_students = df_clean.loc[df_clean.groupby('subject')['grade'].idxmax()]
        print("\n2. Students with highest grades by subject:")
        print(top_students[['name', 'subject', 'grade']])
        
        # 3. Generate comprehensive summary report
        total_students = df_clean['student_id'].nunique()
        overall_avg = df_clean['grade'].mean()
        total_records = len(df_clean)
        num_subjects = df_clean['subject'].nunique()
        
        print(f"\n3. Summary Report:")
        print(f"   Total students: {total_students}")
        print(f"   Total records: {total_records}")
        print(f"   Number of subjects: {num_subjects}")
        print(f"   Overall average grade: {overall_avg:.2f}")
        
        # Grade distribution
        grade_bins = [0, 60, 70, 80, 90, 100]
        grade_labels = ['F (0-59)', 'D (60-69)', 'C (70-79)', 'B (80-89)', 'A (90-100)']
        df_clean['grade_category'] = pd.cut(df_clean['grade'], bins=grade_bins, labels=grade_labels)
        
        grade_dist = df_clean['grade_category'].value_counts().sort_index()
        print(f"   Grade distribution:")
        for category, count in grade_dist.items():
            percentage = (count / total_records) * 100
            print(f"     {category}: {count} ({percentage:.1f}%)")
        
        # 4. Export enhanced dataset with calculated fields
        df_clean['grade_percentage'] = df_clean['grade']
        df_clean['performance_category'] = df_clean['grade'].apply(
            lambda x: 'Excellent' if x >= 90 else 'Good' if x >= 80 else 'Average' if x >= 70 else 'Below Average' if x >= 60 else 'Poor'
        )
        df_clean['subject_rank'] = df_clean.groupby('subject')['grade'].rank(ascending=False, method='min')
        
        # Add percentile information
        df_clean['grade_percentile'] = df_clean.groupby('subject')['grade'].rank(pct=True) * 100
        
        output_file = 'comprehensive_analysis.csv'
        df_clean.to_csv(output_file, index=False)
        print(f"\n4. Enhanced dataset exported to {output_file}")
        
        # 5. Additional insights
        print(f"\n5. Additional Insights:")
        print(f"   Subject with highest average: {subject_averages.idxmax()} ({subject_averages.max():.2f})")
        print(f"   Subject with lowest average: {subject_averages.idxmin()} ({subject_averages.min():.2f})")
        print(f"   Grade range: {df_clean['grade'].min():.0f} - {df_clean['grade'].max():.0f}")
        print(f"   Standard deviation: {df_clean['grade'].std():.2f}")
        
    except FileNotFoundError:
        print("Error: CSV file not found. Please check the file path.")
    except pd.errors.EmptyDataError:
        print("Error: The CSV file is empty.")
    except Exception as e:
        print(f"Unexpected error: {e}")

if __name__ == "__main__":
    comprehensive_grade_analysis('student_grades.csv')
