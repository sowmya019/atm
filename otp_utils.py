import random
import time

otps = {}

def generate_otp():
    """Generate a 4-digit OTP"""
    return str(random.randint(1000, 9999))

def save_otp(mobile, otp):
    """Save OTP with timestamp"""
    otps[mobile] = {
        'otp': otp,
        'created_at': time.time()
    }

def verify_otp(mobile, user_otp):
    """
    Verify if the OTP is valid for the given mobile number
    Returns True if OTP is valid, False otherwise
    """
    if mobile not in otps:
        return False
    
    stored_data = otps[mobile]
    current_time = time.time()
    
    if current_time - stored_data['created_at'] > 300:
        del otps[mobile]
        return False
    
    if stored_data['otp'] == user_otp:
        del otps[mobile]  
        return True
    
    return False

def get_stored_otp(mobile):
    """Get stored OTP for a mobile number (for testing/debugging)"""
    if mobile in otps:
        return otps[mobile]['otp']
    return None