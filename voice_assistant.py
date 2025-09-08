import speech_recognition as sr
import pyttsx3
import json
import datetime
import random
import re
from typing import Dict, List, Optional

class RideShareVoiceAssistant:
    def __init__(self):
        # Initialize speech recognition and text-to-speech
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()
        self.tts_engine = pyttsx3.init()
        
        # Configure TTS voice
        voices = self.tts_engine.getProperty('voices')
        if voices:
            self.tts_engine.setProperty('voice', voices[0].id)
        self.tts_engine.setProperty('rate', 180)
        
        # Mock user data
        self.user_profile = {
            "name": "Alex",
            "current_location": None,
            "payment_method": "Credit Card ending in 4567",
            "favorite_locations": {
                "home": "123 Main Street, Downtown",
                "work": "456 Business Ave, Business District",
                "gym": "789 Fitness Blvd, Sports Complex"
            }
        }
        
        # Mock ride data
        self.current_ride = None
        self.ride_history = []
        
        # Available ride types
        self.ride_types = {
            "economy": {"name": "Economy", "price_per_mile": 1.2},
            "comfort": {"name": "Comfort", "price_per_mile": 1.8},
            "premium": {"name": "Premium", "price_per_mile": 2.5},
            "pool": {"name": "Pool", "price_per_mile": 0.8}
        }
        
        print("RideShare Voice Assistant initialized!")
        self.speak("Hello! I'm your RideShare voice assistant. How can I help you today?")
    
    def speak(self, text: str):
        """Convert text to speech"""
        print(f"Assistant: {text}")
        self.tts_engine.say(text)
        self.tts_engine.runAndWait()
    
    def listen(self) -> Optional[str]:
        """Listen for user input and convert to text"""
        try:
            with self.microphone as source:
                print("Listening...")
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=10)
            
            print("Processing speech...")
            text = self.recognizer.recognize_google(audio).lower()
            print(f"User: {text}")
            return text
            
        except sr.WaitTimeoutError:
            self.speak("I didn't hear anything. Please try again.")
            return None
        except sr.UnknownValueError:
            self.speak("I couldn't understand what you said. Could you repeat that?")
            return None
        except sr.RequestError as e:
            self.speak("Sorry, there was an error with the speech recognition service.")
            return None
    
    def extract_location(self, text: str) -> Optional[str]:
        """Extract location from user input"""
        # Check for favorite locations first
        for key, value in self.user_profile["favorite_locations"].items():
            if key in text:
                return value
        
        # Look for common location patterns
        location_patterns = [
            r"to (.+?)(?:\s+please|\s+now|$)",
            r"going to (.+?)(?:\s+please|\s+now|$)",
            r"drive me to (.+?)(?:\s+please|\s+now|$)"
        ]
        
        for pattern in location_patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(1).strip()
        
        return None
    
    def calculate_fare(self, distance: float, ride_type: str) -> float:
        """Calculate estimated fare"""
        base_fare = 2.50
        price_per_mile = self.ride_types[ride_type]["price_per_mile"]
        return base_fare + (distance * price_per_mile)
    
    def book_ride(self, destination: str, ride_type: str = "economy"):
        """Book a new ride"""
        if self.current_ride:
            self.speak("You already have an active ride. Would you like to cancel it first?")
            return
        
        # Mock ride details
        distance = random.uniform(2.0, 15.0)  # Random distance in miles
        fare = self.calculate_fare(distance, ride_type)
        driver_name = random.choice(["John", "Sarah", "Mike", "Emma", "Carlos"])
        car_model = random.choice(["Toyota Camry", "Honda Civic", "Nissan Altima", "Hyundai Elantra"])
        eta = random.randint(3, 12)  # ETA in minutes
        
        self.current_ride = {
            "id": f"RIDE{random.randint(1000, 9999)}",
            "destination": destination,
            "ride_type": ride_type,
            "distance": distance,
            "estimated_fare": fare,
            "driver_name": driver_name,
            "car_model": car_model,
            "eta": eta,
            "status": "requested",
            "timestamp": datetime.datetime.now()
        }
        
        response = f"Great! I've booked a {self.ride_types[ride_type]['name']} ride to {destination}. "
        response += f"Your driver {driver_name} will arrive in {eta} minutes in a {car_model}. "
        response += f"The estimated fare is ${fare:.2f}."
        
        self.speak(response)
    
    def check_ride_status(self):
        """Check current ride status"""
        if not self.current_ride:
            self.speak("You don't have any active rides right now.")
            return
        
        ride = self.current_ride
        status_messages = {
            "requested": f"Your ride to {ride['destination']} has been requested. Driver {ride['driver_name']} will arrive in {ride['eta']} minutes.",
            "accepted": f"Your ride has been accepted! Driver {ride['driver_name']} is on the way in a {ride['car_model']}.",
            "arrived": f"Your driver {ride['driver_name']} has arrived! Look for the {ride['car_model']}.",
            "in_progress": f"You're currently on your way to {ride['destination']}. Estimated arrival in {random.randint(5, 20)} minutes.",
            "completed": "Your ride has been completed. Thank you for using RideShare!"
        }
        
        self.speak(status_messages.get(ride["status"], "Checking ride status..."))
    
    def cancel_ride(self):
        """Cancel current ride"""
        if not self.current_ride:
            self.speak("You don't have any active rides to cancel.")
            return
        
        self.speak(f"I've cancelled your ride to {self.current_ride['destination']}. You won't be charged.")
        self.current_ride = None
    
    def get_ride_estimate(self, destination: str, ride_type: str = "economy"):
        """Get fare estimate without booking"""
        distance = random.uniform(2.0, 15.0)
        fare = self.calculate_fare(distance, ride_type)
        eta = random.randint(3, 12)
        
        response = f"A {self.ride_types[ride_type]['name']} ride to {destination} would cost approximately "
        response += f"${fare:.2f} and take about {distance:.1f} miles. "
        response += f"A driver could pick you up in about {eta} minutes."
        
        self.speak(response)
    
    def show_ride_history(self):
        """Show recent ride history"""
        if not self.ride_history:
            self.speak("You don't have any previous rides yet.")
            return
        
        recent_rides = self.ride_history[-3:]  # Show last 3 rides
        self.speak(f"Here are your recent rides:")
        
        for i, ride in enumerate(recent_rides, 1):
            date = ride["timestamp"].strftime("%B %d")
            response = f"Ride {i}: {date}, to {ride['destination']}, ${ride['estimated_fare']:.2f}"
            self.speak(response)
    
    def set_favorite_location(self, name: str, address: str):
        """Add or update favorite location"""
        self.user_profile["favorite_locations"][name.lower()] = address
        self.speak(f"I've saved {address} as your {name} location.")
    
    def process_command(self, text: str):
        """Process voice commands"""
        if not text:
            return
        
        text = text.lower()
        
        # Greeting responses
        if any(word in text for word in ["hello", "hi", "hey"]):
            self.speak(f"Hello {self.user_profile['name']}! How can I help you with your ride today?")
        
        # Booking rides
        elif any(phrase in text for phrase in ["book a ride", "get a ride", "call a ride", "need a ride"]):
            destination = self.extract_location(text)
            if destination:
                ride_type = "economy"
                if "comfort" in text:
                    ride_type = "comfort"
                elif "premium" in text:
                    ride_type = "premium"
                elif "pool" in text:
                    ride_type = "pool"
                
                self.book_ride(destination, ride_type)
            else:
                self.speak("I'd be happy to book a ride for you! Where would you like to go today?")
                dest_input = self.listen()
                if dest_input:
                    destination = self.extract_location(dest_input) or dest_input
                    self.speak(f"Got it! Booking your ride to {destination} right now.")
                    self.book_ride(destination)
        
        # Ride status
        elif any(phrase in text for phrase in ["ride status", "where's my ride", "check my ride"]):
            self.check_ride_status()
        
        # Cancel ride
        elif any(phrase in text for phrase in ["cancel ride", "cancel my ride"]):
            self.cancel_ride()
        
        # Fare estimates
        elif any(phrase in text for phrase in ["how much", "estimate", "cost", "price"]):
            destination = self.extract_location(text)
            if destination:
                self.get_ride_estimate(destination)
            else:
                self.speak("Where would you like to get a price estimate for?")
        
        # Ride history
        elif any(phrase in text for phrase in ["ride history", "previous rides", "past rides"]):
            self.show_ride_history()
        
        # Favorite locations
        elif "save location" in text or "add favorite" in text:
            self.speak("What would you like to call this location?")
            name_input = self.listen()
            if name_input:
                self.speak("What's the address?")
                address_input = self.listen()
                if address_input:
                    self.set_favorite_location(name_input, address_input)
        
        # Help
        elif "help" in text:
            help_text = "I can help you book rides, check ride status, cancel rides, "
            help_text += "get fare estimates, view ride history, and save favorite locations. "
            help_text += "Just tell me what you need!"
            self.speak(help_text)
        
        # Exit
        elif any(phrase in text for phrase in ["goodbye", "bye", "exit", "quit"]):
            self.speak("Thank you for using RideShare! Have a great day!")
            return False
        
        else:
            self.speak("I'm not sure how to help with that. You can ask me to book a ride, check ride status, get estimates, or say 'help' for more options.")
        
        return True
    
    def run(self):
        """Main loop for the voice assistant"""
        try:
            while True:
                user_input = self.listen()
                if user_input and not self.process_command(user_input):
                    break
                
        except KeyboardInterrupt:
            self.speak("Goodbye! Thanks for using RideShare!")

# Example usage
if __name__ == "__main__":
    # Note: You'll need to install required packages:
    # pip install speechrecognition pyttsx3 pyaudio
    
    print("Starting RideShare Voice Assistant...")
    print("Required packages: speechrecognition, pyttsx3, pyaudio")
    print("Make sure you have a working microphone and speakers!")
    print("\nTroubleshooting TTS issues:")
    print("- On Windows: Make sure Windows Speech Platform is installed")
    print("- On macOS: Should work with built-in speech synthesis")
    print("- On Linux: Install espeak: sudo apt-get install espeak espeak-data")
    print("\nIf TTS doesn't work, try:")
    print("pip uninstall pyttsx3")
    print("pip install pyttsx3==2.90")
    print()
    
    try:
        assistant = RideShareVoiceAssistant()
        assistant.run()
    except Exception as e:
        print(f"Error starting assistant: {e}")
        print("Make sure all dependencies are properly installed")