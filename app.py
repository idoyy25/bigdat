from flask import Flask, render_template, jsonify
from pymongo import MongoClient
import pandas as pd
from collections import Counter, defaultdict

app = Flask(__name__)

# MongoDB connection
client = MongoClient('mongodb://localhost:27017/')
db = client['telemedicine_db']

class TelemedicineAnalytics:
    """Analytics menggunakan MongoDB + Pandas (tanpa Spark)"""
    
    def __init__(self):
        self.db = db
        print("✅ MongoDB connected successfully!")
    
    def analyze_symptom_trends(self):
        """Analisis tren gejala"""
        print("📊 Analyzing symptom trends...")
        
        # Ambil semua chat transcripts
        chats = list(self.db.chat_transcripts.find({}, {'_id': 0, 'symptoms': 1}))
        
        # Flatten symptoms array dan hitung frekuensi
        all_symptoms = []
        for chat in chats:
            if 'symptoms' in chat:
                all_symptoms.extend(chat['symptoms'])
        
        # Hitung frekuensi
        symptom_counts = Counter(all_symptoms)
        
        # Convert ke DataFrame
        df = pd.DataFrame([
            {'symptom': symptom, 'count': count}
            for symptom, count in symptom_counts.items()
        ]).sort_values('count', ascending=False).reset_index(drop=True)
        
        print(f"✅ Found {len(df)} unique symptoms")
        return df
    
    def analyze_diagnosis_distribution(self):
        """Distribusi diagnosis"""
        print("📊 Analyzing diagnosis distribution...")
        
        # Ambil semua diagnosis
        chats = list(self.db.chat_transcripts.find({}, {'_id': 0, 'diagnosis': 1}))
        
        # Convert ke DataFrame
        df = pd.DataFrame(chats)
        
        if df.empty:
            return pd.DataFrame(columns=['diagnosis', 'count'])
        
        # Hitung distribusi
        diagnosis_dist = df['diagnosis'].value_counts().reset_index()
        diagnosis_dist.columns = ['diagnosis', 'count']
        
        print(f"✅ Found {len(diagnosis_dist)} diagnosis types")
        return diagnosis_dist
    
    def analyze_severity_by_diagnosis(self):
        """Analisis severity berdasarkan diagnosis"""
        print("📊 Analyzing severity by diagnosis...")
        
        # Ambil data diagnosis dan severity
        chats = list(self.db.chat_transcripts.find(
            {}, 
            {'_id': 0, 'diagnosis': 1, 'severity': 1}
        ))
        
        df = pd.DataFrame(chats)
        
        if df.empty:
            return pd.DataFrame(columns=['diagnosis', 'severity', 'count'])
        
        # Group by diagnosis dan severity
        severity_analysis = df.groupby(['diagnosis', 'severity']).size().reset_index(name='count')
        severity_analysis = severity_analysis.sort_values(['diagnosis', 'count'], ascending=[True, False])
        
        print(f"✅ Severity analysis complete")
        return severity_analysis
    
    def analyze_image_metadata(self):
        """Analisis metadata gambar diagnostik"""
        print("📊 Analyzing image metadata...")
        
        # Ambil semua metadata gambar
        images = list(self.db.diagnostic_images.find({}, {'_id': 0}))
        
        if not images:
            return {
                'by_type_findings': pd.DataFrame(columns=['image_type', 'findings', 'count']),
                'avg_file_size': pd.DataFrame(columns=['image_type', 'avg_size_mb', 'total_images'])
            }
        
        df = pd.DataFrame(images)
        
        # Analisis per tipe dan findings
        by_type_findings = df.groupby(['image_type', 'findings']).size().reset_index(name='count')
        by_type_findings = by_type_findings.sort_values(['image_type', 'count'], ascending=[True, False])
        
        # Average file size per type
        avg_file_size = df.groupby('image_type').agg({
            'file_size_mb': 'mean',
            'image_id': 'count'
        }).reset_index()
        avg_file_size.columns = ['image_type', 'avg_size_mb', 'total_images']
        avg_file_size = avg_file_size.sort_values('total_images', ascending=False)
        avg_file_size['avg_size_mb'] = avg_file_size['avg_size_mb'].round(2)
        
        print(f"✅ Image metadata analysis complete")
        
        return {
            'by_type_findings': by_type_findings,
            'avg_file_size': avg_file_size
        }
    
    def symptom_diagnosis_correlation(self):
        """Korelasi antara symptoms dan diagnosis"""
        print("📊 Analyzing symptom-diagnosis correlation...")
        
        # Ambil data
        chats = list(self.db.chat_transcripts.find(
            {}, 
            {'_id': 0, 'diagnosis': 1, 'symptoms': 1}
        ))
        
        # Flatten symptoms dengan diagnosis
        correlations = []
        for chat in chats:
            diagnosis = chat.get('diagnosis', 'Unknown')
            symptoms = chat.get('symptoms', [])
            for symptom in symptoms:
                correlations.append({
                    'symptom': symptom,
                    'diagnosis': diagnosis
                })
        
        df = pd.DataFrame(correlations)
        
        if df.empty:
            return pd.DataFrame(columns=['symptom', 'diagnosis', 'count'])
        
        # Group dan hitung
        correlation_counts = df.groupby(['symptom', 'diagnosis']).size().reset_index(name='count')
        correlation_counts = correlation_counts.sort_values('count', ascending=False)
        
        print(f"✅ Found {len(correlation_counts)} symptom-diagnosis correlations")
        return correlation_counts
    
    def get_summary_stats(self):
        """Dapatkan statistik summary"""
        stats = {
            'total_chats': self.db.chat_transcripts.count_documents({}),
            'total_images': self.db.diagnostic_images.count_documents({}),
            'total_patients': len(self.db.chat_transcripts.distinct('patient_id')),
            'total_doctors': len(self.db.chat_transcripts.distinct('doctor_id'))
        }
        return stats

# Initialize analytics
analytics = TelemedicineAnalytics()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/symptom-trends')
def symptom_trends():
    try:
        df = analytics.analyze_symptom_trends()
        return jsonify(df.to_dict(orient='records'))
    except Exception as e:
        print(f"❌ Error in symptom_trends: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/diagnosis-distribution')
def diagnosis_distribution():
    try:
        df = analytics.analyze_diagnosis_distribution()
        return jsonify(df.to_dict(orient='records'))
    except Exception as e:
        print(f"❌ Error in diagnosis_distribution: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/severity-analysis')
def severity_analysis():
    try:
        df = analytics.analyze_severity_by_diagnosis()
        return jsonify(df.to_dict(orient='records'))
    except Exception as e:
        print(f"❌ Error in severity_analysis: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/image-metadata')
def image_metadata():
    try:
        result = analytics.analyze_image_metadata()
        return jsonify({
            'by_type_findings': result['by_type_findings'].to_dict(orient='records'),
            'avg_file_size': result['avg_file_size'].to_dict(orient='records')
        })
    except Exception as e:
        print(f"❌ Error in image_metadata: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/symptom-diagnosis-correlation')
def symptom_diagnosis():
    try:
        df = analytics.symptom_diagnosis_correlation()
        return jsonify(df.to_dict(orient='records'))
    except Exception as e:
        print(f"❌ Error in symptom_diagnosis: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/summary-stats')
def summary_stats():
    try:
        stats = analytics.get_summary_stats()
        return jsonify(stats)
    except Exception as e:
        print(f"❌ Error in summary_stats: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/health')
def health_check():
    try:
        # Test MongoDB connection
        client.server_info()
        stats = analytics.get_summary_stats()
        return jsonify({
            'status': 'ok', 
            'message': 'Server is running',
            'mongodb': 'connected',
            'data': stats
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e),
            'mongodb': 'disconnected'
        }), 500

if __name__ == '__main__':
    print("=" * 60)
    print("🏥 Telemedicine Analytics Dashboard")
    print("=" * 60)
    print("🔧 Tech Stack: MongoDB + Pandas + Flask")
    print("📍 Server: http://localhost:5000")
    print("💡 Press Ctrl+C to stop")
    print("=" * 60)
    
    # Test connection
    try:
        stats = analytics.get_summary_stats()
        print(f"\n📊 Data Summary:")
        print(f"   - Total Chats: {stats['total_chats']}")
        print(f"   - Total Images: {stats['total_images']}")
        print(f"   - Total Patients: {stats['total_patients']}")
        print(f"   - Total Doctors: {stats['total_doctors']}")
        
        if stats['total_chats'] == 0:
            print("\n⚠️  No data found! Run: python generate_sample_data.py\n")
        else:
            print("\n✅ Ready to serve analytics!\n")
    except Exception as e:
        print(f"\n❌ Error connecting to MongoDB: {str(e)}")
        print("💡 Make sure MongoDB is running!\n")
    
    print("=" * 60 + "\n")
    
    app.run(debug=True, port=5000, use_reloader=False)