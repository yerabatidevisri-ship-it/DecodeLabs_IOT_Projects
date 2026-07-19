import time
import random

# --- Configurations from "Internet of things (Iot) Project 2.pdf" ---
ADC_DRY = 3200      # Raw value in dry air/sand
ADC_WET = 1200      # Raw value fully submerged
THRESHOLD_ON = 30   # Lower Activation Bound
THRESHOLD_OFF = 45  # Upper Deactivation Bound
EMA_ALPHA = 0.15    # Smoothing factor

# --- Industrial Safety Configurations ---
PUMP_MAX_RUNTIME_LIMIT = 5   # Reduced to 5 steps for quicker sandbox demonstration
SYSTEM_FAULT_STATE = False   # Software lock flag if dry-run is triggered

def map_value(x, in_min, in_max, out_min, out_max):
    return (x - in_min) * (out_max - out_min) / (in_max - in_min) + out_min

def constrain(value, min_val, max_val):
    return max(min_val, min(value, max_val))

def main():
    global SYSTEM_FAULT_STATE
    
    # Initial States
    true_moisture = 25.0  # Start low to trigger irrigation immediately
    filtered_adc = float(ADC_DRY)
    is_pump_active = False
    continuous_run_duration = 0

    print("=" * 75)
    print("   DECODELABS INDUSTRIAL TRAINING KIT - PROJECT 2 SIMULATOR [Python]")
    print("=" * 75)
    print(" [Controls]  Enter 'u' to add water, 'd' to dry soil, 'r' to reset fault, 'q' to quit")
    print("             Or just press Enter to let a cycle tick pass naturally.")
    print("=" * 75)

    # Simulating 12 iterative steps for clean automated terminal logging
    for step in range(1, 13):
        print(f"\n--- [CYCLE STEP {step}/12] ---")

        # 1. Simulate Sensor & Inject Noise
        target_adc = map_value(true_moisture, 0, 100, ADC_DRY, ADC_WET)
        noise = random.randint(-150, 150)
        raw_adc = constrain(int(target_adc + noise), 0, 4095)

        # 2. Input Shielding (EMA Filter)
        filtered_adc = (EMA_ALPHA * raw_adc) + ((1.0 - EMA_ALPHA) * filtered_adc)
        normalized_percentage = int(constrain(map_value(filtered_adc, ADC_DRY, ADC_WET, 0, 100), 0, 100))

        # 3. Process Logic: Hysteresis Deadband Guard
        if not SYSTEM_FAULT_STATE:
            if normalized_percentage < THRESHOLD_ON:
                if not is_pump_active:
                    is_pump_active = True
            elif normalized_percentage > THRESHOLD_OFF:
                is_pump_active = False
        else:
            is_pump_active = False

        # 4. Safety Mechanism Evaluation (Dry-Run Check)
        if is_pump_active:
            continuous_run_duration += 1
            if continuous_run_duration >= PUMP_MAX_RUNTIME_LIMIT:
                SYSTEM_FAULT_STATE = True
                is_pump_active = False
        else:
            continuous_run_duration = 0

        # 5. Output Actuation Simulation (Active-LOW Drive)
        relay_pin_state = "LOW" if is_pump_active else "HIGH"
        
        # Determine Status Text Message
        if SYSTEM_FAULT_STATE:
            pump_status = "!!! CRITICAL FAULT: DRY-RUN TIMEOUT TRIPPED !!!"
        elif is_pump_active:
            pump_status = f"RUNNING ({continuous_run_duration}/{PUMP_MAX_RUNTIME_LIMIT} cycles limit)"
        else:
            pump_status = "IDLE"

        # Display System Telemetry Log
        print(f" Moisture Status: {normalized_percentage}% (True: {int(true_moisture)}%) | Raw Noise ADC: {raw_adc}")
        print(f" Hardware Output: GPIO_25 Pin = {relay_pin_state} | Pump Engine = {pump_status}")

        # Automated adjustments to simulate system dynamics over time without blocky inputs
        if step == 4:
            print(">> [Simulation Event] Simulating manual tank refill (adding moisture)!")
            true_moisture = 55.0
        elif step == 8:
            print(">> [Simulation Event] Simulating rapid environmental drying!")
            true_moisture = 20.0
        elif step == 10 and SYSTEM_FAULT_STATE:
            print(">> [Simulation Event] Executing hardware emergency manual reset command!")
            SYSTEM_FAULT_STATE = False
            continuous_run_duration = 0
            true_moisture = 50.0

        time.sleep(0.1)

    print("\n" + "=" * 75)
    print(" Simulation Run Completed Successfully.")
    print("=" * 75)

if __name__ == "__main__":
    main()
