"""Seeds the disease knowledge base on first run."""
from backend.models import disease as disease_model
from backend.utils.logger import get_logger


log = get_logger(__name__)


DEFAULT_DISEASES = [
    {
        "name": "Common Cold",
        "symptoms": "cold,cough,sneezing,runny nose,blocked nose,sore throat",
        "meaning": "Common cold is a viral infection that affects the nose and throat.",
        "tips": "Drink warm water|Take steam inhalation|Avoid cold drinks|Rest properly|Consult doctor if cough lasts more than one week",
        "risk": "Low",
        "category": "Respiratory",
        "specialties": ["General Physician", "ENT"],
    },
    {
        "name": "Viral Fever / Flu",
        "symptoms": "fever,body pain,chills,weakness,tired,cough,headache",
        "meaning": "Viral fever or flu happens when your body fights a viral infection.",
        "tips": "Drink plenty of water|Take proper rest|Eat light food|Monitor temperature|Visit doctor if fever continues more than two days",
        "risk": "Medium",
        "category": "Infectious",
        "specialties": ["General Physician", "Internal Medicine"],
    },
    {
        "name": "Migraine / Headache",
        "symptoms": "headache,head pain,migraine,dizziness,eye pain",
        "meaning": "Headache may happen due to stress, dehydration, lack of sleep or screen time.",
        "tips": "Drink water|Sleep properly|Avoid too much screen time|Rest in a quiet place|Consult doctor if pain is severe",
        "risk": "Low",
        "category": "Neurological",
        "specialties": ["Neurologist", "General Physician"],
    },
    {
        "name": "Food Poisoning / Stomach Infection",
        "symptoms": "stomach pain,vomiting,loose motion,diarrhea,nausea,food poison",
        "meaning": "Food poisoning may happen due to contaminated food or water.",
        "tips": "Drink ORS or clean water|Eat light food like rice curd banana|Avoid oily and spicy food|Take rest|Visit doctor if vomiting continues",
        "risk": "Medium",
        "category": "Gastrointestinal",
        "specialties": ["Gastroenterologist", "General Physician"],
    },
    {
        "name": "Diabetes",
        "symptoms": "diabetes,sugar,frequent urination,thirst,weight loss,blurred vision",
        "meaning": "Diabetes means blood sugar level is higher than normal.",
        "tips": "Avoid too much sugar|Exercise daily|Eat healthy food|Check sugar regularly|Follow doctor's advice",
        "risk": "Medium",
        "category": "Endocrine",
        "specialties": ["Endocrinologist", "Diabetologist", "General Physician"],
    },
    {
        "name": "High Blood Pressure",
        "symptoms": "bp,blood pressure,high pressure,headache,dizziness,chest discomfort",
        "meaning": "High blood pressure means the pressure of blood in arteries is higher than normal.",
        "tips": "Reduce salt intake|Walk daily|Avoid stress|Check BP regularly|Take medicine only as prescribed",
        "risk": "Medium",
        "category": "Cardiovascular",
        "specialties": ["Cardiologist", "General Physician"],
    },
    {
        "name": "Asthma / Breathing Problem",
        "symptoms": "breathing problem,shortness of breath,wheezing,asthma,chest tightness",
        "meaning": "Asthma affects the airways and may make breathing difficult.",
        "tips": "Sit upright|Avoid dust and smoke|Use prescribed inhaler if available|Stay calm|Consult doctor immediately if breathing is severe",
        "risk": "High",
        "category": "Respiratory",
        "specialties": ["Pulmonologist", "Allergist"],
    },
    {
        "name": "Dengue Awareness",
        "symptoms": "high fever,joint pain,skin rash,eye pain,platelet,dengue",
        "meaning": "Dengue is a mosquito-borne viral infection that can cause high fever and body pain.",
        "tips": "Drink fluids|Avoid self-medication|Check platelet count if advised|Prevent mosquito bites|Consult doctor immediately",
        "risk": "High",
        "category": "Infectious",
        "specialties": ["General Physician", "Infectious Disease"],
    },
    {
        "name": "Malaria Awareness",
        "symptoms": "fever,chills,sweating,malaria,body pain,weakness",
        "meaning": "Malaria is a mosquito-borne disease that causes fever, chills and weakness.",
        "tips": "Consult doctor for blood test|Drink fluids|Rest properly|Avoid mosquito bites|Do not take medicine without prescription",
        "risk": "High",
        "category": "Infectious",
        "specialties": ["General Physician", "Infectious Disease"],
    },
    {
        "name": "Skin Allergy",
        "symptoms": "skin rash,itching,redness,allergy,hives,eczema",
        "meaning": "An allergic skin reaction to food, dust, pollen, fabric or medication.",
        "tips": "Identify and avoid the trigger|Apply a cool compress|Avoid scratching|Use mild fragrance-free soap|Consult a dermatologist if rash spreads",
        "risk": "Low",
        "category": "Dermatology",
        "specialties": ["Dermatologist", "Allergist"],
    },
    {
        "name": "Back & Joint Pain",
        "symptoms": "back pain,joint pain,knee pain,arthritis,stiffness,muscle pain",
        "meaning": "Pain in the back or joints often related to posture, age, or inflammation.",
        "tips": "Maintain good posture|Do gentle stretching|Apply hot or cold pack|Avoid heavy lifting|Consult an orthopedic doctor if pain persists",
        "risk": "Low",
        "category": "Orthopedic",
        "specialties": ["Orthopedic", "Rheumatologist"],
    },
    {
        "name": "Anxiety / Stress",
        "symptoms": "anxiety,stress,panic,worry,depression,low mood,insomnia",
        "meaning": "Mental health conditions that affect mood, focus, sleep and daily life.",
        "tips": "Practice deep breathing|Sleep 7-8 hours|Talk to someone you trust|Limit caffeine|Seek a mental health professional if symptoms persist",
        "risk": "Medium",
        "category": "Mental Health",
        "specialties": ["Psychiatrist", "Psychologist"],
    },
]


def seed_default_diseases() -> None:
    """Insert defaults on first boot; on later boots, backfill `specialties` and `category` if missing."""
    from backend.config.database import Database
    coll = Database.get()[disease_model.COLLECTION]
    inserted_count = 0
    if disease_model.count() == 0:
        inserted_count = disease_model.bulk_insert(DEFAULT_DISEASES)
        log.info("Seeded %d default diseases.", inserted_count)
        return

    # Backfill missing fields for upgraded installs.
    backfilled = 0
    for d in DEFAULT_DISEASES:
        existing = coll.find_one({"name": d["name"]})
        if not existing:
            continue
        patch = {}
        if not existing.get("specialties"):
            patch["specialties"] = d["specialties"]
        if not existing.get("category"):
            patch["category"] = d["category"]
        if patch:
            coll.update_one({"_id": existing["_id"]}, {"$set": patch})
            backfilled += 1
    if backfilled:
        log.info("Backfilled specialties/category on %d existing diseases.", backfilled)
