import os
import csv
import logging
from app.elastic.connection import get_elasticsearch_client
from app.elastic.indices import create_all_indices
from app.utils.embeddings import get_embedding

logger = logging.getLogger("airguardian.elastic.ingest")

HOSPITALS_CSV_PATH = os.path.join(os.path.dirname(__file__), "..", "..", "datasets", "hospitals.csv")

# Guidelines Data Source to Ingest
GUIDELINES_DATA = [
    {
        "title": "WHO Air Quality Guidelines (2021 Update)",
        "content": "The World Health Organization (WHO) guidelines recommend a maximum annual mean level for PM2.5 of 5 microgram/m3 and a 24-hour mean limit of 15 microgram/m3. For PM10, the recommended annual limit is 15 microgram/m3 and the 24-hour limit is 45 microgram/m3. Long-term exposure to particulate matter is linked to respiratory illness, heart disease, stroke, and lung cancer. WHO emphasizes that there is no safe level of exposure to fine particulate matter.",
        "source_type": "WHO Guidelines",
        "section": "Global Standards"
    },
    {
        "title": "WHO Guidance on Vulnerable Populations",
        "content": "WHO identifies children under 5, elderly individuals (over 65), pregnant women, and patients with chronic respiratory illnesses (like asthma and COPD) or cardiovascular diseases as highly vulnerable to air pollution. In highly polluted areas (PM2.5 > 150), these groups are advised to remain indoors, use air purifiers equipped with HEPA filters, avoid physical exertion, and wear certified N95 or higher respirators if stepping outside is mandatory.",
        "source_type": "WHO Guidelines",
        "section": "Public Health Actions"
    },
    {
        "title": "Delhi GRAP Stage I: 'Poor' Air Quality (AQI 201-300)",
        "content": "Delhi's Graded Response Action Plan (GRAP) Stage I is triggered when AQI is between 201 and 300. Actions include strict enforcement of dust control measures at construction sites, mechanical sweeping and water sprinkling on roads, strict action against waste burning, and strict checks on polluting vehicles. Residents are advised to report waste burning and active construction dust violations.",
        "source_type": "Delhi GRAP",
        "section": "Stage I"
    },
    {
        "title": "Delhi GRAP Stage II: 'Very Poor' Air Quality (AQI 301-400)",
        "content": "GRAP Stage II is triggered when Delhi AQI is between 301 and 400. In addition to Stage I measures, the government bans the use of coal and firewood in open eateries, bans diesel generator sets (except for essential services), enhances parking fees to discourage private vehicle usage, and increases metro and bus frequencies. Residents are advised to use public transport, reduce private car usage, and replace air filters inside their homes.",
        "source_type": "Delhi GRAP",
        "section": "Stage II"
    },
    {
        "title": "Delhi GRAP Stage III: 'Severe' Air Quality (AQI 401-450)",
        "content": "GRAP Stage III is triggered when Delhi AQI is between 401 and 450. Actions include a complete ban on non-essential construction and demolition works, closure of brick kilns and stone crushers, and ban on the operation of BS-III petrol and BS-IV diesel light motor vehicles (cars) in Delhi-NCR. Educational institutions are encouraged to stop physical classes for primary school children (up to Class 5) and move them to virtual learning.",
        "source_type": "Delhi GRAP",
        "section": "Stage III"
    },
    {
        "title": "Delhi GRAP Stage IV: 'Severe Plus' Air Quality (AQI > 450)",
        "content": "GRAP Stage IV is triggered when AQI exceeds 450. Emergency actions include banning the entry of truck traffic into Delhi (except for essential commodities), banning Delhi-registered diesel medium and heavy goods vehicles, closing physical classes for all students (except classes 10 and 12), and shutting down non-essential commercial offices and public enterprises with 50% working from home. Odd-even vehicle rationing schemes may be enforced by the Delhi government.",
        "source_type": "Delhi GRAP",
        "section": "Stage IV"
    }
]

# FAQs Data Source to Ingest
FAQ_DATA = [
    {
        "question": "What mask should I wear for high air pollution in Delhi?",
        "answer": "You should wear a certified N95, N99, or FFP2 respirator. Surgical masks and cloth masks are not effective against fine particulate matter like PM2.5 because they do not form a tight seal around the face and the material cannot filter microscopic particles.",
        "category": "Protective Equipment"
    },
    {
        "question": "Does an air purifier help indoors? How should I use it?",
        "answer": "Yes, a HEPA-filter-equipped air purifier significantly reduces PM2.5 levels indoors. To use it effectively, keep all doors and windows closed, run it on auto or high mode initially, place it at least 3 feet away from walls/furniture to ensure air circulation, and replace filters every 6 months or according to the indicator.",
        "category": "Home Action"
    },
    {
        "question": "Is it safe to exercise outdoors when AQI is above 200?",
        "answer": "No. When the AQI is above 200 (classified as Poor/Very Poor), outdoor cardiovascular exercises (like running, cycling, or football) should be avoided because rapid breathing increases the inhalation of toxic pollutants. Shift to indoor activities or low-intensity yoga instead.",
        "category": "Health & Exercise"
    },
    {
        "question": "How does PM2.5 affect asthma and COPD patients?",
        "answer": "PM2.5 particles are small enough to travel deep into the lungs and enter the bloodstream. They cause inflammation of the airways, bronchospasms, and can trigger severe asthma attacks or acute exacerbation of COPD. Patients should keep their emergency inhalers close and check AQI daily.",
        "category": "Medical Vulnerability"
    }
]

def ingest_hospitals():
    """Ingests Delhi hospitals list from CSV to Elasticsearch."""
    es = get_elasticsearch_client()
    
    if not os.path.exists(HOSPITALS_CSV_PATH):
        logger.error(f"Hospitals CSV not found at: {HOSPITALS_CSV_PATH}")
        return

    logger.info("Ingesting hospitals into hospital_index...")
    with open(HOSPITALS_CSV_PATH, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for i, row in enumerate(reader):
            facilities = [fac.strip() for fac in row["facilities"].split(";")]
            
            # Map location to geo_point format: {"lat": x, "lon": y}
            lat = float(row["latitude"])
            lon = float(row["longitude"])
            
            doc = {
                "name": row["name"],
                "location": {"lat": lat, "lon": lon},
                "address": row["address"],
                "contact_number": row["contact_number"],
                "facilities": facilities,
                "status": row["status"]
            }
            
            es.index(index="hospital_index", document=doc, id=f"hosp_{i}")
    
    logger.info("Successfully ingested hospitals.")

def ingest_guidelines():
    """Ingests WHO and GRAP guidelines into guidelines_index using vector embeddings."""
    es = get_elasticsearch_client()
    logger.info("Ingesting guidelines into guidelines_index with vector embeddings...")
    
    for i, item in enumerate(GUIDELINES_DATA):
        # Generate vector embedding for the content field
        vector = get_embedding(item["content"])
        
        doc = {
            "title": item["title"],
            "content": item["content"],
            "content_vector": vector,
            "source_type": item["source_type"],
            "section": item["section"]
        }
        es.index(index="guidelines_index", document=doc, id=f"guide_{i}")
        
    logger.info("Successfully ingested guidelines.")

def ingest_faqs():
    """Ingests FAQ database into faq_index using vector embeddings."""
    es = get_elasticsearch_client()
    logger.info("Ingesting FAQs into faq_index with vector embeddings...")
    
    for i, item in enumerate(FAQ_DATA):
        # Embed the question for semantic search match
        vector = get_embedding(item["question"])
        
        doc = {
            "question": item["question"],
            "answer": item["answer"],
            "question_vector": vector,
        "category": item["category"]
        }
        es.index(index="faq_index", document=doc, id=f"faq_{i}")
        
    logger.info("Successfully ingested FAQs.")

def ingest_historical_aqi():
    """Ingests the historical_aqi.csv file into historical_index."""
    es = get_elasticsearch_client()
    logger.info("Ingesting historical AQI dataset into historical_index...")
    
    csv_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "datasets", "historical_aqi.csv"))
    if not os.path.exists(csv_path):
        logger.warning(f"Historical AQI CSV file not found at {csv_path}. Skipping.")
        return
        
    import csv
    operations = []
    with open(csv_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for i, row in enumerate(reader):
            doc = {
                "date": row["timestamp"],
                "aqi": float(row["aqi"]),
                "pm25": float(row["pm25"]),
                "temp": float(row["temp"]),
                "humidity": float(row["humidity"]),
                "wind_speed": float(row["wind_speed"])
            }
            operations.append({"index": {"_index": "historical_index", "_id": f"hist_{i}"}})
            operations.append(doc)
            
            if len(operations) >= 400:
                es.bulk(operations=operations)
                operations = []
                
    if operations:
        es.bulk(operations=operations)
        
    logger.info("Successfully ingested historical AQI data.")

def run_full_ingestion():
    """Prepares index structures and populates initial datasets."""
    logger.info("Starting database initialization and ingestion...")
    create_all_indices(delete_existing=True)
    ingest_hospitals()
    ingest_guidelines()
    ingest_faqs()
    ingest_historical_aqi()
    logger.info("Full ingestion workflow complete.")

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    run_full_ingestion()
