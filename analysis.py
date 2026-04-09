import mysql.connector
import pandas as pd
from sklearn.cluster import KMeans
import numpy as np

# Database configuration
db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': '',
    'database': 'class_monitor_db'
}

def analyze_student_behavior():
    try:
        conn = mysql.connector.connect(**db_config)
        
        # Query to get student focus score and total violations
        query = """
        SELECT 
            s.reg_no, 
            s.name, 
            s.focus_score, 
            COUNT(v.id) as violation_count 
        FROM students s
        LEFT JOIN violations v ON s.reg_no = v.student_reg_no
        GROUP BY s.reg_no, s.name, s.focus_score
        """
        
        df = pd.read_sql(query, conn)
        conn.close()

        if df.empty or len(df) < 3: # Need some data to cluster effectively
            print("Not enough data to perform clustering. Need at least 3 students.")
            return

        print("Analyzing behavior patterns...")
        # Features for clustering: Focus Score (inverse proxy for risk) and Violation Count
        features = df[['focus_score', 'violation_count']]
        
        # K-Means clustering (Let's assume 3 clusters: Low Risk, Medium Risk, High Risk)
        # However, we only use 3 clusters if there are at least 3 samples
        k = min(3, len(df)) 
        kmeans = KMeans(n_clusters=k, random_state=42, n_init=10)
        df['cluster'] = kmeans.fit_predict(features)
        
        # To map cluster numbers to meaningful labels, we look at the cluster centers.
        # Higher violation_count & lower focus_score means higher risk.
        centers = kmeans.cluster_centers_
        # Sort clusters by x-axis (focus_score). A lower focus_score is higher risk.
        # x is focus_score, y is violation_count
        
        # Calculate a combined "risk" metric for the cluster center
        # Risk = center.violation_count - center.focus_score
        cluster_risk = {}
        for i, center in enumerate(centers):
            # focus_score is [0], violation_count is [1]
            cluster_risk[i] = center[1] - center[0]
            
        # Sort cluster indices by risk
        sorted_clusters = sorted(cluster_risk, key=cluster_risk.get)
        
        risk_labels = ['Low Risk', 'Medium Risk', 'High Risk']
        # If less than 3 clusters, just take a subset of labels
        risk_labels = risk_labels[:k]
        
        cluster_to_label = {cluster_id: risk_labels[idx] for idx, cluster_id in enumerate(sorted_clusters)}
        
        df['risk_profile'] = df['cluster'].map(cluster_to_label)
        
        print("\nStudent Behavior Analysis Results:")
        print(df[['reg_no', 'name', 'focus_score', 'violation_count', 'risk_profile']])
        
        # Optionally, save this to a json to be served by Flask
        df[['reg_no', 'risk_profile']].to_json('risk_analysis.json', orient='records')
        print("Analysis saved to risk_analysis.json")
        
    except Exception as e:
        print(f"Error during analysis: {e}")

if __name__ == "__main__":
    analyze_student_behavior()
