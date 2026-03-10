import sys
from pathlib import Path
import os
from dotenv import load_dotenv

# Add the mcp-servers directory to path
mcp_path = Path(__file__).parent
sys.path.append(str(mcp_path))

import metadata_server

def test_metadata_server():
    print("Testing Metadata-Server tools...")
    
    # 1. Test get_database_summary
    print("\nExecuting get_database_summary()...")
    try:
        summary = metadata_server.get_database_summary()
        print(f"Summary: {summary}")
        if "Error" in summary:
            print(f"FAILURE: get_database_summary returned an error.")
        else:
            print("SUCCESS: get_database_summary executed successfully.")
    except Exception as e:
        print(f"FAILURE: get_database_summary raised an exception: {e}")

    # 2. Test get_table_metadata
    print("\nExecuting get_table_metadata('data_pipeline_ingestion')...")
    try:
        metadata = metadata_server.get_table_metadata("data_pipeline_ingestion")
        print(f"Metadata (truncated): {str(metadata)[:500]}...")
        if "Error" in metadata:
            print(f"FAILURE: get_table_metadata returned an error.")
        else:
            print("SUCCESS: get_table_metadata executed successfully.")
    except Exception as e:
        print(f"FAILURE: get_table_metadata raised an exception: {e}")

if __name__ == "__main__":
    test_metadata_server()
