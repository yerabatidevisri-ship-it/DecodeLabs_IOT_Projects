# DecodeLabs_IOT_Projects
import machine
import dht
import time

# Set up the DHT22 sensor on GPIO Pin 4 (as required by your PDF)
sensor = dht.DHT22(machine.Pin(4))

print("Smart Environmental Monitor Initialized!")
print("Sampling data every 2 seconds...")
print("-" * 40)

while True:
    try:
        # Measure environmental properties
        sensor.measure()
        temp = sensor.temperature()
        hum = sensor.humidity()
        
        # Print clean telemetry data stream to the screen
        print(f"Temperature: {temp:.1f}°C | Humidity: {hum:.1f}%")
        
    except OSError as e:
        print("ERR: Failed to read from DHT22 sensor!")
        
    # Strict 2-second non-blocking interval rule to prevent self-heating
    time.sleep(2)
