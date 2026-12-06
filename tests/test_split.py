from nesting.split import split_names


def test_split_is_deterministic_disjoint_and_complete():
    names = [f"case_{n}.json" for n in range(10)]
    development, held_out = split_names(names)
    assert (len(development), len(held_out)) == (8, 2)
    assert set(development).isdisjoint(held_out)
    assert set(development) | set(held_out) == set(names)
    assert split_names(list(reversed(names))) == (development, held_out)
