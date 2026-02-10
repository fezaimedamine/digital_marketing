import os
import psycopg2
from dotenv import load_dotenv

def apply_migration():
    load_dotenv()
    db_url = os.getenv("DATABASE_URL")
    
    print(f"Connecting to database...")
    try:
        conn = psycopg2.connect(db_url)
        cur = conn.cursor()
        
        # SQL for the new table
        migration_sql = """
        -- ===============================================
        -- 7️⃣ Table des rendez-vous (Appointments)
        -- Permet de prendre des rendez-vous via WhatsApp
        -- ===============================================
        CREATE TABLE IF NOT EXISTS appointments (
            id SERIAL PRIMARY KEY,
            enterprise_id INT NOT NULL REFERENCES enterprises(id) ON DELETE CASCADE,
            client_id INT NOT NULL REFERENCES clients(id) ON DELETE CASCADE,
            appointment_date TIMESTAMP NOT NULL,
            status VARCHAR(50) DEFAULT 'scheduled', -- scheduled, completed, cancelled
            notes TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """
        
        print("Applying migration: Creating 'appointments' table...")
        cur.execute(migration_sql)
        conn.commit()
        print("✅ Migration applied successfully!")
        
        cur.close()
        conn.close()
    except Exception as e:
        print(f"❌ Error applying migration: {e}")

if __name__ == "__main__":
    apply_migration()
