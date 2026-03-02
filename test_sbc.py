import screen_brightness_control as sbc

try:
    print("Current brightness:", sbc.get_brightness())
    print("Setting brightness to 50...")
    sbc.set_brightness(50)
    print("New brightness:", sbc.get_brightness())
except Exception as e:
    print(f"Error: {e}")
