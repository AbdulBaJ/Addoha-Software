from utils import generate_batch_id, decode_batch_id
from datetime import date

def test_traceability():
    print("Testing Traceability Logic...")
    
    # Test Data
    farm = "F01"
    house = "H03"
    prod_date = date(2026, 1, 22)
    shift = "S2"
    
    # Generate
    batch_id = generate_batch_id(farm, house, prod_date, shift)
    print(f"Generated Batch ID: {batch_id}")
    
    # New Expected: 0103220226
    # F01 -> 01
    # H03 -> 03
    # Day -> 22
    # Shift -> S2 -> 02
    # Year -> 26
    expected = "0103220226"
    assert batch_id == expected, f"Mismatch! Expected {expected}, got {batch_id}"
    
    # Decode
    decoded = decode_batch_id(batch_id)
    print(f"Decoded: {decoded}")
    
    # Decoder should return cleaned F/H codes to match system standard if that's what we decided?
    # In my implementation I prepended F and H.
    assert decoded['farm_code'] == "F01"
    assert decoded['house_code'] == "H03"
    assert decoded['day'] == "22"
    assert decoded['year'] == "26" 
    # Shift mapping back: 02 -> S2
    assert decoded['shift'] == "S2"
    
    print("✅ Traceability Logic Verified!")

if __name__ == "__main__":
    test_traceability()
