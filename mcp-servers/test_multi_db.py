import sys
from pathlib import Path
import os
from dotenv import load_dotenv

# Add the mcp-servers directory to path
mcp_path = Path(__file__).parent
sys.path.append(str(mcp_path))

import metadata_server

def test_multi_db():
    print("Testing Multi-DB Metadata-Server tools...")
    
    # 1. Test list_databases
    print("\nExecuting list_databases()...")
    try:
        dbs = metadata_server.list_databases()
        print(f"Databases: {dbs}")
        if "SQL_MD_DB" in dbs and "SQL_SRC_DB" in dbs and "SQL_DATA_DB" in dbs:
            print("SUCCESS: list_databases detected all databases.")
        else:
            print("FAILURE: list_databases did not detect all databases.")
    except Exception as e:
        print(f"FAILURE: list_databases raised an exception: {e}")

    # 2. Test list_tables on different DBs
    databases_to_test = ["metadata", "sources", "data"]
    for db in databases_to_test:
        print(f"\nExecuting list_tables(db_name='{db}')...")
        try:
            tables = metadata_server.list_tables(db_name=db)
            print(f"Tables in '{db}': {tables}")
            if "Error" in tables:
                print(f"FAILURE: list_tables for '{db}' failed.")
            else:
                print(f"SUCCESS: list_tables for '{db}' worked.")
        except Exception as e:
            print(f"FAILURE: list_tables for '{db}' raised exception: {e}")

if __name__ == "__main__":
    test_multi_db()
