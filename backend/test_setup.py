"""
Script de test pour vérifier la configuration et la connectivité des services.

Usage: python test_setup.py
"""

import sys
import os
from dotenv import load_dotenv

# Charger les variables d'environnement
load_dotenv()

def test_imports():
    """Tester que tous les imports nécessaires fonctionnent"""
    print("🔍 Testing imports...")
    try:
        import fastapi
        import pika
        import sqlalchemy
        import langchain
        import langchain_openai
        print("   ✅ All required packages are installed")
        return True
    except ImportError as e:
        print(f"   ❌ Missing package: {e}")
        return False


def test_env_variables():
    """Vérifier que les variables d'environnement sont configurées"""
    print("\n🔍 Testing environment variables...")
    required_vars = [
        "DATABASE_URL",
        "OPENROUTER_API_KEY",
        "RABBITMQ_HOST",
        "RABBITMQ_QUEUE"
    ]
    
    all_ok = True
    for var in required_vars:
        value = os.getenv(var)
        if value:
            # Masquer les clés API
            if "KEY" in var or "PASSWORD" in var:
                display_value = value[:10] + "..." if len(value) > 10 else "***"
            else:
                display_value = value
            print(f"   ✅ {var}: {display_value}")
        else:
            print(f"   ❌ {var}: Not set")
            all_ok = False
    
    return all_ok


def test_database_connection():
    """Tester la connexion à PostgreSQL"""
    print("\n🔍 Testing PostgreSQL connection...")
    try:
        from sqlalchemy import create_engine, text
        
        database_url = os.getenv("DATABASE_URL")
        engine = create_engine(database_url)
        
        with engine.connect() as conn:
            result = conn.execute(text("SELECT version();"))
            version = result.fetchone()[0]
            print(f"   ✅ PostgreSQL connected: {version.split(',')[0]}")
            
            # Vérifier les tables
            result = conn.execute(text("""
                SELECT table_name 
                FROM information_schema.tables 
                WHERE table_schema = 'public'
            """))
            tables = [row[0] for row in result.fetchall()]
            
            expected_tables = ['enterprises', 'products', 'clients', 'sessions', 'conversation_logs']
            missing_tables = [t for t in expected_tables if t not in tables]
            
            if missing_tables:
                print(f"   ⚠️  Missing tables: {', '.join(missing_tables)}")
            else:
                print(f"   ✅ All required tables exist: {len(tables)} tables found")
        
        return True
        
    except Exception as e:
        print(f"   ❌ Database connection failed: {e}")
        return False


def test_rabbitmq_connection():
    """Tester la connexion à RabbitMQ"""
    print("\n🔍 Testing RabbitMQ connection...")
    try:
        import pika
        
        rabbitmq_host = os.getenv("RABBITMQ_HOST", "localhost")
        rabbitmq_user = os.getenv("RABBITMQ_USER", "admin")
        rabbitmq_pass = os.getenv("RABBITMQ_PASS", "admin123")
        
        credentials = pika.PlainCredentials(rabbitmq_user, rabbitmq_pass)
        connection = pika.BlockingConnection(
            pika.ConnectionParameters(host=rabbitmq_host, credentials=credentials)
        )
        channel = connection.channel()
        
        # Obtenir les informations de la queue
        queue_name = os.getenv("RABBITMQ_QUEUE", "whatsapp_messages")
        # S'assurer que la queue existe
        channel.queue_declare(queue=queue_name, durable=True)
        method_frame = channel.queue_declare(queue=queue_name, durable=True, passive=True)
        
        print(f"   ✅ RabbitMQ connected: {rabbitmq_host}")
        print(f"   ✅ Queue '{queue_name}' exists with {method_frame.method.message_count} messages")
        
        connection.close()
        return True
        
    except Exception as e:
        print(f"   ❌ RabbitMQ connection failed: {e}")
        print(f"   💡 Make sure RabbitMQ is running: docker-compose up -d rabbitmq")
        return False


def test_llm_configuration():
    """Tester la configuration du LLM"""
    print("\n🔍 Testing LLM configuration...")
    try:
        from agentWhatsapp.services.llm_service import get_llm_chat
        from langchain_core.messages import HumanMessage
        
        llm = get_llm_chat()
        # In some versions of langchain-openai it's model_name, in others it's model
        model_display = getattr(llm, "model_name", getattr(llm, "model", "Unknown"))
        print(f"   ✅ LLM initialized: {model_display}")
        
        # Test simple (optionnel - peut être désactivé pour économiser des tokens)
        test_llm = input("\n   ❓ Do you want to test the LLM with a simple query? (y/n): ")
        if test_llm.lower() == 'y':
            print("   ⏳ Testing LLM response...")
            response = llm.invoke([HumanMessage(content="Say 'Hello' in one word")])
            print(f"   ✅ LLM response: {response.content}")
        
        return True
        
    except Exception as e:
        print(f"   ❌ LLM configuration failed: {e}")
        return False


def test_database_data():
    """Vérifier qu'il y a des données de test dans la base"""
    print("\n🔍 Checking database data...")
    try:
        from agentWhatsapp.db.connexion import SessionLocal
        from sqlalchemy import text
        
        session = SessionLocal()
        
        # Compter les entreprises
        result = session.execute(text("SELECT COUNT(*) FROM enterprises"))
        enterprise_count = result.scalar()
        
        # Compter les produits
        result = session.execute(text("SELECT COUNT(*) FROM products"))
        product_count = result.scalar()
        
        session.close()
        
        print(f"   📊 Enterprises: {enterprise_count}")
        print(f"   📊 Products: {product_count}")
        
        if enterprise_count == 0:
            print("\n   ⚠️  No enterprises found! You should add test data:")
            print("   💡 See README.md section 'Ajouter une Entreprise de Test'")
            return False
        
        return True
        
    except Exception as e:
        print(f"   ❌ Failed to check data: {e}")
        return False


def main():
    """Exécuter tous les tests"""
    print("=" * 60)
    print("🧪 WhatsApp AI Agent - Setup Test")
    print("=" * 60)
    
    tests = [
        ("Imports", test_imports),
        ("Environment Variables", test_env_variables),
        ("PostgreSQL", test_database_connection),
        ("RabbitMQ", test_rabbitmq_connection),
        ("Database Data", test_database_data),
        ("LLM Configuration", test_llm_configuration),
    ]
    
    results = {}
    
    for test_name, test_func in tests:
        try:
            results[test_name] = test_func()
        except Exception as e:
            print(f"\n❌ {test_name} test crashed: {e}")
            results[test_name] = False
    
    # Résumé
    print("\n" + "=" * 60)
    print("📊 Test Summary")
    print("=" * 60)
    
    for test_name, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {test_name}")
    
    passed = sum(1 for r in results.values() if r)
    total = len(results)
    
    print(f"\nTests passed: {passed}/{total}")
    
    if passed == total:
        print("\n🎉 All tests passed! Your setup is ready.")
        print("\n📋 Next steps:")
        print("   1. Start the API: python main.py")
        print("   2. Start the Worker: python worker.py")
        print("   3. Test the webhook: curl http://localhost:8000/health")
        return 0
    else:
        print("\n⚠️  Some tests failed. Please check the errors above.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
