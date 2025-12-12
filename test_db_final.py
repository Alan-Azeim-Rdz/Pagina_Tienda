#!/usr/bin/env python
"""Test database connection with Flask app"""

import sys
import os

# Clear any cached imports
for key in list(sys.modules.keys()):
    if 'config' in key or 'app' in key:
        del sys.modules[key]

sys.path.insert(0, 'c:/Users/1gren/Documents/Pagina_Tienda')

# Fresh import
from urllib.parse import quote_plus

connection_string = r"Driver={ODBC Driver 17 for SQL Server};Server=LUX_ALAN\SQLEXPRESS;Database=STEAM_OG;Trusted_Connection=yes;"
uri = f"mssql+pyodbc:///?odbc_connect={quote_plus(connection_string)}"

print("=" * 80)
print("TESTING DATABASE CONNECTION")
print("=" * 80)
print(f"\nConnection String: {connection_string}")
print(f"\nGenerated URI: {uri[:100]}...")

try:
    print("\n[Step 1] Creating Flask app...")
    from app import create_app
    app = create_app()
    print("[OK] Flask app created with all blueprints")
    
    print("\n[Step 2] Creating app context...")
    with app.app_context():
        from db_models import db
        
        print("[OK] App context created")
        
        print("\n[Step 3] Executing test query...")
        result = db.session.execute(db.text("SELECT @@VERSION as version"))
        row = result.fetchone()
        
        print("[OK] Database connection successful!")
        print(f"[OK] SQL Server Version: {row[0][:100]}")
        print("\n" + "=" * 80)
        print("SUCCESS: Application can connect to database!")
        print("=" * 80)
        
except Exception as e:
    print(f"\n[ERROR] {type(e).__name__}: {e}")
    import traceback
    print("\nFull traceback:")
    traceback.print_exc()
    print("\n" + "=" * 80)
    print("FAILED: Could not connect to database")
    print("=" * 80)
    sys.exit(1)
