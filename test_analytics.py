from spark_analytics import TelemedicineAnalytics

def main():
    print("Starting Telemedicine Analytics...")
    
    # Initialize analytics engine
    analytics = TelemedicineAnalytics()
    
    try:
        # 1. Analisis Symptom Trends
        print("\n=== SYMPTOM TRENDS ===")
        symptom_trends = analytics.analyze_symptom_trends()
        print(symptom_trends.head(10))
        
        # 2. Analisis Diagnosis Distribution
        print("\n=== DIAGNOSIS DISTRIBUTION ===")
        diagnosis_dist = analytics.analyze_diagnosis_distribution()
        print(diagnosis_dist.head(10))
        
        # 3. Analisis Severity by Diagnosis
        print("\n=== SEVERITY BY DIAGNOSIS ===")
        severity = analytics.analyze_severity_by_diagnosis()
        print(severity.head(10))
        
        # 4. Analisis Image Metadata
        print("\n=== IMAGE METADATA ANALYSIS ===")
        image_analysis = analytics.analyze_image_metadata()
        print("By Type and Findings:")
        print(image_analysis['by_type_findings'].head(10))
        print("\nAverage File Size:")
        print(image_analysis['avg_file_size'])
        
        # 5. Symptom-Diagnosis Correlation
        print("\n=== SYMPTOM-DIAGNOSIS CORRELATION ===")
        correlation = analytics.symptom_diagnosis_correlation()
        print(correlation.head(15))
        
    finally:
        # Tutup koneksi
        analytics.close()
        print("\nAnalytics completed!")

if __name__ == "__main__":
    main()