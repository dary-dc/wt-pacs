"""The fix's IDC queries for m1: python3 -I m1.py PATH/idc_index.parquet (idc-index-data 26.0.0)."""
import sys
import duckdb
c = duckdb.connect()
c.execute(f"create view idx as select * from '{sys.argv[1]}'")
L = "license_short_name in ('CC BY 3.0','CC BY 4.0')"
Q = {
    "MR, XC, SEG, ANN of 1 GB or more stored, CC BY, by collection":
        f"select Modality, collection_id, count(*), round(max(series_size_MB)), max(instanceCount) from idx where {L} and Modality in ('MR','XC','SEG','ANN') and series_size_MB>=1000 group by 1,2 order by 1,3 desc",
    "US of 1 GB or more outside the liver collection":
        f"select collection_id, round(series_size_MB), instanceCount, transfer_syntax_name, PhotometricInterpretation, SeriesDescription from idx where {L} and Modality='US' and series_size_MB>=1000 and collection_id!='b_mode_and_ceus_liver' order by 2 desc",
    "CT of 1 GB or more outside the projection data: single-frame MONOCHROME2 explicit or implicit LE":
        f"select collection_id, round(series_size_MB), instanceCount, transfer_syntax_name, PhotometricInterpretation from idx where {L} and Modality='CT' and series_size_MB>=1000 and collection_id!='ldct_and_projection_data' order by 2 desc",
}
for t, q in Q.items():
    print(f"# {t}")
    for r in c.execute(q).fetchall():
        print(r)
