"""
Tests for the VLSM planner (Aisha, task B2).
Run from the backend folder:   python test_vlsm.py
No database or .env needed.
"""
from app.vlsm import plan_labs, block_size_for


def test_block_sizes():
    assert block_size_for(60) == 64     # 61 needed -> 64 (62 usable)
    assert block_size_for(25) == 32     # 26 needed -> 32 (30 usable)
    assert block_size_for(10) == 16     # 11 needed -> 16 (14 usable)
    assert block_size_for(62) == 128    # 63 needed does NOT fit in 62 usable -> 128
    print("block sizes OK")


def test_worked_example():
    # the example from our project document
    labs = [("Lab A", 60), ("Lab B", 50), ("Lab C", 25), ("Faculty room", 10)]
    result = plan_labs("10.13.0.0/24", labs)

    for lab in result:
        print(f"  {lab['name']:13} {lab['subnet']:16} gw {lab['gateway']:12} "
              f"PCs {lab['first_pc']} - {lab['last_pc']}  bc {lab['broadcast']}")

    assert result[0]["name"] == "Lab A" and result[0]["subnet"] == "10.13.0.0/26"
    assert result[0]["gateway"] == "10.13.0.1"
    assert result[0]["broadcast"] == "10.13.0.63"
    assert result[1]["name"] == "Lab B" and result[1]["subnet"] == "10.13.0.64/26"
    assert result[2]["name"] == "Lab C" and result[2]["subnet"] == "10.13.0.128/27"
    assert result[3]["name"] == "Faculty room" and result[3]["subnet"] == "10.13.0.160/28"
    assert result[3]["last_pc"] == "10.13.0.174"
    print("worked example OK")


def test_too_small():
    try:
        plan_labs("10.13.0.0/26", [("Lab A", 60), ("Lab B", 50)])
    except ValueError as e:
        print("too small OK:", e)
        assert "64 more addresses" in str(e)
        return
    raise AssertionError("expected a ValueError")


def test_bad_block():
    try:
        plan_labs("10.13.0.5/24", [("Lab A", 10)])   # host bits set
    except ValueError as e:
        print("bad block OK:", e)
        return
    raise AssertionError("expected a ValueError")


if __name__ == "__main__":
    test_block_sizes()
    test_worked_example()
    test_too_small()
    test_bad_block()
    print("All planner tests passed")
