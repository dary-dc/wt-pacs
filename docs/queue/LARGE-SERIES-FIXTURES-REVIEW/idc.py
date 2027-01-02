"""The review's IDC queries: python3 -I idc.py PATH/idc_index.parquet (idc-index-data 26.0.0's wheel, unzipped; needs duckdb)."""
import sys
import duckdb

c = duckdb.connect()
c.execute(f"create view idx as select * from '{sys.argv[1]}'")
Q = {
    "every modality with a series of 1 GB or more stored, CC BY 3.0 or 4.0":
        "select Modality, license_short_name, count(*), round(max(series_size_MB)), sum((series_size_MB>=1000)::int), sum((series_size_MB>=4000)::int) "
        "from idx where license_short_name in ('CC BY 3.0','CC BY 4.0') group by 1,2 having max(series_size_MB)>=1000 order by 5 desc",
    "CT series of 1 GB or more stored, CC BY, by collection":
        "select collection_id, count(*), round(max(series_size_MB)) from idx where Modality='CT' and license_short_name in ('CC BY 3.0','CC BY 4.0') "
        "and series_size_MB>=1000 group by 1 order by 2 desc",
    "the largest CT series outside the projection data":
        "select collection_id, license_short_name, transfer_syntax_name, PhotometricInterpretation, instanceCount, round(series_size_MB), SeriesDescription, SeriesInstanceUID, series_aws_url "
        "from idx where Modality='CT' and license_short_name in ('CC BY 3.0','CC BY 4.0') and series_size_MB>=1000 and collection_id!='ldct_and_projection_data' order by series_size_MB desc limit 6",
    "US series of 1 GB or more stored, CC BY 4.0, by collection":
        "select collection_id, count(*), sum((series_size_MB>=4570)::int), round(max(series_size_MB)) from idx where Modality='US' and license_short_name='CC BY 4.0' and series_size_MB>=1000 group by 1",
}
for title, q in Q.items():
    print(f"# {title}")
    for row in c.execute(q).fetchall():
        print(row)
