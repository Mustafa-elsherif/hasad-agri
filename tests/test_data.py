from hasad.data import read_single, read_yields

HEAD = "Entity,Year," + ",".join(
    [f"{c}_attainable" for c in ("wheat", "maize", "soybean")]
    + [f"{c}_yield_gap" for c in ("wheat", "maize", "soybeans")]
)


def test_yield_is_attainable_minus_gap(tmp_path):
    path = tmp_path / "y.csv"
    path.write_text(HEAD + "\nA,2000,5,0,3,2,0,1\nA,2001,5,0,3,0,,1\n")
    points = read_yields(path)
    assert sorted((p.crop, p.year, p.tonnes, p.capped) for p in points) == [
        ("soybean", 2000, 2.0, False),
        ("soybean", 2001, 2.0, False),
        ("wheat", 2000, 3.0, False),
        ("wheat", 2001, 5.0, True),
    ]


def test_bad_values_are_skipped(tmp_path):
    path = tmp_path / "y.csv"
    path.write_text(HEAD + "\nA,2000,5,1,3,7,x,nan\n")
    assert read_yields(path) == []


def test_single_value_files(tmp_path):
    path = tmp_path / "f.csv"
    path.write_text("Entity,Year,Fertilizer\nA,2002,3.4\nA,2003,\n")
    assert read_single(path) == {("A", 2002): 3.4}
