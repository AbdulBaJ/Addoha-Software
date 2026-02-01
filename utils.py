import re
from datetime import datetime, date

def generate_batch_id(farm_code, house_code, date_obj, shift):
    """
    Generates a unique Batch ID.
    User Format: Farm(2)House(2)Day(2)Shift(2)Year(2) -> 0104260126
    
    Args:
        farm_code (str): Farm code (e.g., 'F01' or '01')
        house_code (str): House code (e.g., 'H03' or '03')
        date_obj (datetime.date): Date of production
        shift (str): Shift identifier (e.g., 'S1', 'S2', 'S3')
        
    Returns:
        str: Formatted Batch ID
    """
    # Strip F/H prefixes if present and ensure 2 digits
    f_clean = farm_code.upper().replace('F', '').zfill(2)
    h_clean = house_code.upper().replace('H', '').zfill(2)
    
    # Format date: Day (2 digits) and Year (last 2 digits)
    day = date_obj.strftime('%d')
    year = date_obj.strftime('%y')
    
    # Map shift S1->01, S2->02, S3->03
    # If unexpected shift, use 00 or just numbers
    shift_map = {'S1': '01', 'S2': '02', 'S3': '03'}
    shift_val = shift_map.get(shift, '00')
    
    # Logic based on user example: 0104260126
    # 01 (Farm?) 04 (House?) 26 (Day? Year?) 01 (Shift?) 26 (Year?)
    # Wait, user said "0104260126"
    # Actually, looking at the user's prompt: "0104260126 like what i did tell you"
    # Previous format was F01H042626A
    # F01 -> 01
    # H04 -> 04
    # 26 -> Day
    # 26 -> Year
    # A -> S1
    # User's Example: 01 04 26 01 26
    # Farm(01) House(04) Day(26) Shift(01) Year(26)
    
    return f"{f_clean}{h_clean}{day}{shift_val}{year}"

def decode_batch_id(batch_id):
    """
    Decodes a Batch ID into its components.
    Supports:
    1. Numeric Format: FFHH DDSSYY (e.g., 0104260126)
    2. Alphanumeric Format: FxxHxxDDYYA
    3. Old Format: Fxx-Hxx-YYYY-MM-DD-Sx
    
    Returns:
        dict: Dictionary containing 'farm_code', 'house_code', 'date', 'shift'
        None: If the format is invalid
    """
    # 1. Try Numeric Format: ^(\d{2})(\d{2})(\d{2})(\d{2})(\d{2})$
    # Groups: Farm, House, Day, Shift, Year
    numeric_pattern = r"^(\d{2})(\d{2})(\d{2})(\d{2})(\d{2})$"
    num_match = re.match(numeric_pattern, batch_id)
    
    if num_match:
        f_code, h_code, day, shift_val, year = num_match.groups()
        
        # Map shift val back to S1..
        reverse_shift_map = {'01': 'S1', '02': 'S2', '03': 'S3'}
        shift = reverse_shift_map.get(shift_val, f"S{int(shift_val)}")
        
        # Restore Prefixes for consistency in system
        # Actually existing system uses Farm/House Objects, codes are stored as strings.
        # But if we return keys, let's keep them clean or prefixed?
        # The input arguments to `generate` might be 'F01', so let's try to infer.
        # But here we just return the raw or prefixed. Let's return as is but maybe F-prefixed?
        # The prompt implies the USER WANTS the ID to look that way, but the internal "farm_code" might still be F01.
        # Let's return normalized codes Fxx if that's the system standard, or just the extracted.
        # Previous code returned what was in the ID.
        
        # Consistent with previous 'old_format' returns:
        farm_code = f"F{f_code}"
        house_code = f"H{h_code}"
        
        return {
            'farm_code': farm_code,
            'house_code': house_code,
            'day': day,
            'year': year,
            'shift': shift,
            'format': 'numeric'
        }

    # 2. Try Alphanumeric Format: FxxHxxDDYYA
    new_pattern = r"^(F\d+)(H\d+)(\d{2})(\d{2})([A-C])$"
    new_match = re.match(new_pattern, batch_id)
    
    if new_match:
        farm_code, house_code, day, year, shift_letter = new_match.groups()
        reverse_shift_map = {'A': 'S1', 'B': 'S2', 'C': 'S3'}
        shift = reverse_shift_map.get(shift_letter, shift_letter)
        
        return {
            'farm_code': farm_code,
            'house_code': house_code,
            'day': day,
            'year': year,
            'shift': shift,
            'format': 'alpha'
        }

    # 3. Try Old Format: Fxx-Hxx-YYYY-MM-DD-Sx
    old_pattern = r"^(F\d+)-(H\d+)-(\d{4}-\d{2}-\d{2})-(S\d+)$"
    old_match = re.match(old_pattern, batch_id)
    
    if old_match:
        farm_code, house_code, date_str, shift = old_match.groups()
        try:
            date_obj = datetime.strptime(date_str, '%Y-%m-%d').date()
        except ValueError:
            return None
            
        return {
            'farm_code': farm_code,
            'house_code': house_code,
            'date': date_obj,
            'shift': shift,
            'format': 'old'
        }
        
    return None
