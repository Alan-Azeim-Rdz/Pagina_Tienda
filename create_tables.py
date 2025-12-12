#!/usr/bin/env python
"""Create all database tables"""

import sys
sys.path.insert(0, 'c:/Users/1gren/Documents/Pagina_Tienda')

from app import create_app
from db_models import db

print("=" * 80)
print("CREATING DATABASE TABLES")
print("=" * 80)

try:
    app = create_app()
    
    with app.app_context():
        print("\n[1] Creating all tables...")
        db.create_all()
        print("[OK] All tables created successfully!")
        
        print("\n[2] Verifying tables...")
        from sqlalchemy import text
        
        # Consultar las tablas desde SQL Server
        result = db.session.execute(text("""
            SELECT TABLE_NAME FROM INFORMATION_SCHEMA.TABLES 
            WHERE TABLE_TYPE = 'BASE TABLE'
            ORDER BY TABLE_NAME
        """))
        tables = [row[0] for row in result]
        
        print(f"\n[OK] Tables in database ({len(tables)} total):")
        for table in tables:
            print(f"  • {table}")
        
        print("\n" + "=" * 80)
        print("SUCCESS: Database tables verified!")
        print("=" * 80)
        
except Exception as e:
    print(f"\n[ERROR] {type(e).__name__}: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
