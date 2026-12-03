import polars as pl

from pygef.common import read_csv_columns


def test_read_csv_columns_selects_and_names():
    df = read_csv_columns(b"1,2,3\n4,5,6", [(0, "a"), (2, "c")])
    assert df.equals(pl.DataFrame({"a": [1, 4], "c": [3, 6]}))


def test_read_csv_columns_order_independent():
    # polars 1 ignores selection order, polars 2 follows it
    df = read_csv_columns(b"1,2,3\n4,5,6", [(2, "c"), (0, "a")])
    assert df.equals(pl.DataFrame({"a": [1, 4], "c": [3, 6]}))
