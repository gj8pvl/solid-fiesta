import time
import math
import msvcrt
import requests
import pyttsx3
from colorama import init, Fore, Back, Style

# Initialize colorama for Windows terminal color support
init(autoreset=True)

def get_user_inputs():
    """Prompts for the 3 required configuration parameters."""
    print("=== PiAware Proximity Alert System ===")
    print("--------------------------------------")
    
    # 1. IP Address of the Pi
    pi_ip = input("1. Enter Raspberry Pi IP address (e.g., 192.168.1.50): ").strip()
    
    # 2. Current Latitude and Longitude
    print("2. Enter your current coordinates:")
    my_lat = float(input("   Latitude (e.g., 34.0522): ").strip())
    my_lon = float(input("   Longitude (e.g., -118.2437): ").strip())
    
    # 3. Danger Zone Miles
    safety_dist = float(input("3. Enter danger zone limit (in miles): ").strip())
    
    print("--------------------------------------")
    return pi_ip, my_lat, my_lon, safety_dist

def haversine(lat1, lon1, lat2, lon2):
    """Calculates the distance in miles between two coordinates."""
    R = 3958.8  # Earth's radius in miles
    d_lat = math.radians(lat2 - lat1)
    d_lon = math.radians(lon2 - lon1)
    
    a = (math.sin(d_lat / 2) ** 2 + 
         math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(d_lon / 2) ** 2)
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return R * c

def flash_screen_and_alert(callsign, distance):
    """Flashes terminal screen, initializes a clean TTS instance, and announces the aircraft safely."""
    print("\n" + "="*60)
    
    # Alternates background colors to create a distinct flashing screen effect
    for i in range(6):
        if i % 2 == 0:
            print(f"{Back.YELLOW}{Fore.BLACK}{Style.BRIGHT} **Danger** | Callsign: {callsign:<8} | Distance: {distance:.2f} miles  {Style.RESET_ALL}", end="\r", flush=True)
        else:
            print(f"{Back.RED}{Fore.WHITE}{Style.BRIGHT} **Danger** | Callsign: {callsign:<8} | Distance: {distance:.2f} miles  {Style.RESET_ALL}", end="\r", flush=True)
        
        time.sleep(0.4)
    
    # Permanent console print out after the flash sequence finishes
    print(f"\n{Style.BRIGHT}{Fore.RED}**Danger** Callsign: {callsign} | Distance: {distance:.2f} miles")
    print("="*60 + "\n")
    
    # FIX: Initialize a fresh TTS instance right here to bypass the Windows event loop freeze bug
    try:
        engine = pyttsx3.init()
        engine.setProperty('rate', 140)  # Voice speed
        spoken_phrase = f"Danger, the aircraft {callsign} is entering the set zone limit"
        engine.say(spoken_phrase)
        engine.runAndWait()
        
        # Explicit clean up to release the Windows COM audio layer
        engine.stop()
        del engine
    except Exception as tts_err:
        print(f"[WARNING] TTS Audio failed to broadcast: {tts_err}")

def main():
    # Gather inputs from the user
    pi_ip, my_lat, my_lon, safety_dist = get_user_inputs()
    
    # PiAware aircraft JSON URL
    url = f"http://{pi_ip}/skyaware/data/aircraft.json"
    
    # Permanent historical record of alerted planes to guarantee NO duplicate announcements
    alerted_history = set()
    
    print(f"\n[INFO] Monitoring started for a {safety_dist} mile radius. Press 'q' to quit.\n")
    
    while True:
        # Check if user wants to exit
        if msvcrt.kbhit():
            if msvcrt.getch().decode().lower() == 'q':
                print("[INFO] Exiting program.")
                break
                
        try:
            response = requests.get(url, timeout=4)
            if response.status_code == 200:
                data = response.json()
                aircraft_list = data.get("aircraft", [])
                
                for ac in aircraft_list:
                    icao = ac.get("hex", "").strip()
                    callsign = ac.get("flight", "UNKNOWN").strip()
                    ac_lat = ac.get("lat")
                    ac_lon = ac.get("lon")
                    
                    if not icao:
                        continue
                    
                    # Ensure aircraft has valid GPS coordinates before calculation
                    if ac_lat is not None and ac_lon is not None:
                        distance = haversine(my_lat, my_lon, ac_lat, ac_lon)
                        
                        if distance <= safety_dist:
                            # Strict check: Skip if already processed in this runtime session
                            if icao not in alerted_history:
                                alerted_history.add(icao)
                                # The visual flash and the verbal announcement happen together smoothly now
                                flash_screen_and_alert(callsign, distance)
                                                
        except requests.exceptions.RequestException as e:
            print(f"[ERROR] Connection failed to PiAware at {url}: {e}")
            
        time.sleep(2)  # Check for updates every 2 seconds

if __name__ == "__main__":
    main()