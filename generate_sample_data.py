from pymongo import MongoClient
from datetime import datetime, timedelta
import random

client = MongoClient('mongodb://localhost:27017/')
db = client['telemedicine_db']

# Sample symptoms dan diagnoses
symptoms = [
    "demam tinggi", "batuk kering", "sakit kepala", "mual", "pusing",
    "sesak napas", "nyeri dada", "sakit perut", "diare", "lemas"
]

diagnoses = [
    "Flu", "COVID-19", "Demam Berdarah", "Tifus", "Gastritis",
    "Migrain", "Hipertensi", "Diabetes", "Asma", "GERD"
]

# Generate chat transcripts
print("Generating chat transcripts...")
chats = []
for i in range(1000):
    chat = {
        "chat_id": f"CHAT{i:05d}",
        "patient_id": f"P{random.randint(1000, 9999)}",
        "doctor_id": f"D{random.randint(100, 999)}",
        "timestamp": datetime.now() - timedelta(days=random.randint(0, 30)),
        "symptoms": random.sample(symptoms, random.randint(1, 3)),
        "diagnosis": random.choice(diagnoses),
        "transcript": f"Pasien mengeluh {', '.join(random.sample(symptoms, 2))}. Dokter mendiagnosis {random.choice(diagnoses)}.",
        "severity": random.choice(["ringan", "sedang", "berat"])
    }
    chats.append(chat)

db.chat_transcripts.insert_many(chats)
print(f"Inserted {len(chats)} chat transcripts")

# Generate diagnostic images metadata
print("Generating diagnostic images metadata...")
images = []
image_types = ["X-Ray", "CT-Scan", "MRI", "Ultrasound", "Lab Result"]

for i in range(500):
    image = {
        "image_id": f"IMG{i:05d}",
        "patient_id": f"P{random.randint(1000, 9999)}",
        "chat_id": f"CHAT{random.randint(0, 999):05d}",
        "timestamp": datetime.now() - timedelta(days=random.randint(0, 30)),
        "image_type": random.choice(image_types),
        "file_path": f"/images/{random.choice(image_types)}/{i}.jpg",
        "file_size_mb": round(random.uniform(0.5, 10.0), 2),
        "resolution": random.choice(["512x512", "1024x1024", "2048x2048"]),
        "findings": random.choice(["Normal", "Abnormal", "Requires Follow-up"])
    }
    images.append(image)

db.diagnostic_images.insert_many(images)
print(f"Inserted {len(images)} diagnostic images")

print("Sample data generation complete!")
client.close()