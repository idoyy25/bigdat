from pymongo import MongoClient
from pyspark.sql import SparkSession
import os

print("=" * 60)
print("🧪 Testing Connections")
print("=" * 60)

# Test MongoDB
print("\n1️⃣ Testing MongoDB connection...")
try:
    client = MongoClient('mongodb://localhost:27017/', serverSelectionTimeoutMS=5000)
    client.server_info()
    db = client['telemedicine_db']
    
    chat_count = db.chat_transcripts.count_documents({})
    image_count = db.diagnostic_images.count_documents({})
    
    print(f"   ✅ MongoDB connected successfully!")
    print(f"   📊 Chat transcripts: {chat_count}")
    print(f"   🖼️  Diagnostic images: {image_count}")
    
    if chat_count == 0:
        print("\n   ⚠️  No data found! Run: python generate_sample_data.py")
    
    client.close()
except Exception as e:
    print(f"   ❌ MongoDB Error: {str(e)}")
    print("   💡 Make sure MongoDB is running!")

# Test Spark
print("\n2️⃣ Testing Spark session...")
try:
    os.environ.setdefault('SPARK_LOCAL_IP', '127.0.0.1')
    
    spark = SparkSession.builder \
        .appName("TestConnection") \
        .master("local[*]") \
        .config("spark.ui.enabled", "false") \
        .config("spark.driver.bindAddress", "127.0.0.1") \
        .config("spark.driver.host", "127.0.0.1") \
        .getOrCreate()
    
    spark.sparkContext.setLogLevel("ERROR")
    
    # Test simple operation
    data = [("Alice", 34), ("Bob", 45), ("Charlie", 28)]
    df = spark.createDataFrame(data, ["name", "age"])
    count = df.count()
    
    print(f"   ✅ Spark session created successfully!")
    print(f"   📊 Spark version: {spark.version}")
    print(f"   🧮 Test DataFrame count: {count}")
    
    spark.stop()
except Exception as e:
    print(f"   ❌ Spark Error: {str(e)}")

print("\n" + "=" * 60)
print("✅ Connection test complete!")
print("=" * 60)