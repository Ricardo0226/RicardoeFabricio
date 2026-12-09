from app import database_configuration





def test_database_configuration_uses_supabase_transaction_pooler(monkeypatch):
  
    monkeypatch.delenv("DATABASE_URL", raising=False)
  
    monkeypatch.setenv("CURRENT_DATABASE", "postgresql")
  
    monkeypatch.setenv("DB_USERNAME", "postgres.project_ref")
  
    monkeypatch.setenv("DB_PASSWORD", "senha com espaço")
  
    monkeypatch.setenv("DB_HOST", "aws-0-sa-east-1.pooler.supabase.com")
  
    monkeypatch.setenv("DB_PORT", "6543")
  
    monkeypatch.setenv("DB_NAME", "postgres")
  


    uri, engine_options = database_configuration()
  


    assert uri == (
      
        "postgresql+psycopg2://postgres.project_ref:"
      
        "senha+com+espa%C3%A7o@aws-0-sa-east-1.pooler.supabase.com:6543/"
      
        "postgres?sslmode=require"
      
    )
  
    assert engine_options["poolclass"].__name__ == "NullPool"
  




def test_database_configuration_prefers_database_url(monkeypatch):
  
    monkeypatch.setenv("DATABASE_URL", "postgresql://user:password@host:5432/db")
  
    monkeypatch.setenv("CURRENT_DATABASE", "sqlite")
  


    uri, engine_options = database_configuration()
  


    assert uri == "postgresql://user:password@host:5432/db"
  
    assert engine_options["poolclass"].__name__ == "NullPool"
  





















