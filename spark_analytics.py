from pyspark.sql import SparkSession
from pyspark.sql.functions import col, count, explode, desc, avg
from pymongo import MongoClient
import pandas as pd
import os

class TelemedicineAnalytics:
    def __init__(self):
        # Set environment agar Spark tidak cari Hadoop
        os.environ.setdefault('SPARK_LOCAL_IP', '127.0.0.1')
        
        # Spark session minimalis tanpa Hadoop
        self.spark = SparkSession.builder \
            .appName("TelemedicineAnalytics") \
            .master("local[*]") \
            .config("spark.ui.enabled", "false") \
            .config("spark.driver.bindAddress", "127.0.0.1") \
            .config("spark.driver.host", "127.0.0.1") \
            .getOrCreate()
        
        # Set log level minimal
        self.spark.sparkContext.setLogLevel("ERROR")
        
        # MongoDB connection
        self.mongo_client = MongoClient('mongodb://localhost:127.0.0.1:27017/')
        self.db = self.mongo_client['telemedicine_db']
        
        print("✅ Spark session started successfully!")
        print(f"✅ Spark version: {self.spark.version}")
    
    def analyze_symptom_trends(self):
        """Analisis tren gejala menggunakan Spark"""
        print("📊 Analyzing symptom trends...")
        
        # Baca data dari MongoDB menggunakan PyMongo
        chats_data = list(self.db.chat_transcripts.find({}, {'_id': 0}))
        
        if not chats_data:
            print("⚠️ No data found in chat_transcripts")
            return pd.DataFrame(columns=['symptom', 'count'])
        
        # Convert ke Spark DataFrame
        df = self.spark.createDataFrame(chats_data)
        
        # Explode symptoms array
        symptom_df = df.select(
            col("chat_id"), 
            explode(col("symptoms")).alias("symptom")
        )
        
        # Hitung frekuensi
        symptom_counts = symptom_df.groupBy("symptom") \
            .count() \
            .orderBy(desc("count"))
        
        result = symptom_counts.toPandas()
        print(f"✅ Found {len(result)} unique symptoms")
        return result
    
    def analyze_diagnosis_distribution(self):
        """Distribusi diagnosis"""
        print("📊 Analyzing diagnosis distribution...")
        
        chats_data = list(self.db.chat_transcripts.find({}, {'_id': 0}))
        
        if not chats_data:
            return pd.DataFrame(columns=['diagnosis', 'count'])
        
        df = self.spark.createDataFrame(chats_data)
        
        diagnosis_dist = df.groupBy("diagnosis") \
            .count() \
            .orderBy(desc("count"))
        
        result = diagnosis_dist.toPandas()
        print(f"✅ Found {len(result)} diagnosis types")
        return result
    
    def analyze_severity_by_diagnosis(self):
        """Analisis severity berdasarkan diagnosis"""
        print("📊 Analyzing severity by diagnosis...")
        
        chats_data = list(self.db.chat_transcripts.find({}, {'_id': 0}))
        
        if not chats_data:
            return pd.DataFrame(columns=['diagnosis', 'severity', 'count'])
        
        df = self.spark.createDataFrame(chats_data)
        
        severity_analysis = df.groupBy("diagnosis", "severity") \
            .count() \
            .orderBy("diagnosis", desc("count"))
        
        result = severity_analysis.toPandas()
        print(f"✅ Severity analysis complete")
        return result
    
    def analyze_image_metadata(self):
        """Analisis metadata gambar diagnostik"""
        print("📊 Analyzing image metadata...")
        
        images_data = list(self.db.diagnostic_images.find({}, {'_id': 0}))
        
        if not images_data:
            return {
                'by_type_findings': pd.DataFrame(columns=['image_type', 'findings', 'count']),
                'avg_file_size': pd.DataFrame(columns=['image_type', 'avg_size_mb', 'total_images'])
            }
        
        df = self.spark.createDataFrame(images_data)
        
        # Analisis per tipe gambar dan findings
        image_analysis = df.groupBy("image_type", "findings") \
            .count() \
            .orderBy("image_type", desc("count"))
        
        # Average file size per type
        avg_size = df.groupBy("image_type").agg(
            avg("file_size_mb").alias("avg_size_mb"),
            count("*").alias("total_images")
        ).orderBy(desc("total_images"))
        
        print(f"✅ Image metadata analysis complete")
        
        return {
            'by_type_findings': image_analysis.toPandas(),
            'avg_file_size': avg_size.toPandas()
        }
    
    def symptom_diagnosis_correlation(self):
        """Korelasi antara symptoms dan diagnosis"""
        print("📊 Analyzing symptom-diagnosis correlation...")
        
        chats_data = list(self.db.chat_transcripts.find({}, {'_id': 0}))
        
        if not chats_data:
            return pd.DataFrame(columns=['symptom', 'diagnosis', 'count'])
        
        df = self.spark.createDataFrame(chats_data)
        
        # Explode symptoms dan group dengan diagnosis
        symptom_df = df.select(
            col("diagnosis"),
            explode(col("symptoms")).alias("symptom")
        )
        
        correlation = symptom_df.groupBy("symptom", "diagnosis") \
            .count() \
            .orderBy(desc("count"))
        
        result = correlation.toPandas()
        print(f"✅ Found {len(result)} symptom-diagnosis correlations")
        return result
    
    def close(self):
        """Tutup semua koneksi"""
        print("🔒 Closing connections...")
        self.spark.stop()
        self.mongo_client.close()
        print("✅ All connections closed")
