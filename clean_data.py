"""
Quick dataset cleaner — command-line interface for data cleaning.

Usage:
    python3 clean_data.py path/to/your/data.csv
    python3 clean_data.py path/to/your/data.parquet
"""

import sys 
from pathlib import Path 

repo_root =Path (__file__ ).parent 
if str (repo_root )not in sys .path :
    sys .path .insert (0 ,str (repo_root ))

from src .ingestion .data_cleaner import (
load_and_clean_csv ,
load_and_clean_parquet ,
save_cleaned_data ,
)


def main ():
    if len (sys .argv )<2 :
        print ("❌ Usage: python3 clean_data.py <input_file>")
        print ("\nExamples:")
        print ("  python3 clean_data.py data/raw/transactions.csv")
        print ("  python3 clean_data.py data/raw/orders.parquet")
        sys .exit (1 )

    input_file =sys .argv [1 ]
    input_path =Path (input_file )

    if not input_path .exists ():
        print (f"❌ File not found: {input_file }")
        sys .exit (1 )

    print (f"\n📂 Reading: {input_file }")

    if input_path .suffix .lower ()==".csv":
        df =load_and_clean_csv (str (input_path ))
    elif input_path .suffix .lower ()in {".parquet",".pq"}:
        df =load_and_clean_parquet (str (input_path ))
    else :
        print (f"❌ Unsupported format: {input_path .suffix }")
        sys .exit (1 )

    output_file =input_path .stem +"_cleaned.parquet"
    output_path =Path ("data/bronze")/output_file 
    save_cleaned_data (df ,str (output_path ))

    print (f"\n✅ Cleaning complete!")
    print (f"   Input:  {input_file }")
    print (f"   Output: {output_path }")
    print (f"   Rows:   {len (df ):,}")


if __name__ =="__main__":
    main ()
