import time
import random

class ThirdPartyServiceDownException(Exception):
    pass

class CircuitBreaker:
    def __init__(self, failure_threshold=3, recovery_time=5):
        self.failure_threshold = failure_threshold
        self.recovery_time = recovery_time
        self.failure_count = 0
        self.state = "CLOSED"  # CLOSED, OPEN, HALF-OPEN
        self.last_failure_time = None

    def call(self, func, *args, **kwargs):
        if self.state == "OPEN":
            if time.time() - self.last_failure_time > self.recovery_time:
                print("[CircuitBreaker] Recovery timeout reached. Entering HALF-OPEN state...")
                self.state = "HALF-OPEN"
            else:
                print(f"[CircuitBreaker] State is OPEN. Bypassing uncritical call to '{func.__name__}' to prevent pipeline freeze.")
                return None  # Fail gracefully, pass nothing instead of blocking

        try:
            result = func(*args, **kwargs)
            if self.state == "HALF-OPEN":
                print("[CircuitBreaker] Test call succeeded. Resetting to CLOSED state.")
                self.state = "CLOSED"
                self.failure_count = 0
            return result
        except Exception as e:
            self.failure_count += 1
            self.last_failure_time = time.time()
            print(f"[CircuitBreaker] Call failed: {e}. Failure count: {self.failure_count}")
            
            if self.failure_count >= self.failure_threshold or self.state == "HALF-OPEN":
                self.state = "OPEN"
                print("[CircuitBreaker] Threshold reached! Circuit state changed to OPEN.")
            raise e

# Simulating an uncritical third-party notification agent (e.g., WhatsApp API banned)
def unstable_whatsapp_notification_service():
    # Simulating sudden ban / outage where requests hang or fail
    if random.random() < 0.8:
        raise ThirdPartyServiceDownException("API rate limit exceeded or Account Banned")
    return "Message sent successfully"

# Simulated CI/CD or Distribution Pipeline
def run_deployment_pipeline(cb):
    print("\n--- Starting Deployment Pipeline Step ---)")
    
    # Core build and test tasks (Must not be blocked by notifications)
    print("[Pipeline] Running critical unit tests... PASSED")
    print("[Pipeline] Packaging distribution artifact... DONE")
    
    # Uncritical notification step wrapped with Circuit Breaker
    print("[Pipeline] Attempting to dispatch build status via WhatsApp agent...")
    try:
        cb.call(unstable_whatsapp_notification_service)
    except Exception:
        print("[Pipeline] Non-critical notification failed, but pipeline continues safely without blocking.")
        
    print("[Pipeline] Deployment distribution completed successfully! \n")

if __name__ == "__main__":
    print("Demonstrating Circuit Breaker protection against sudden third-party API bans (WhatsApp agent scenario).")
    circuit_breaker = CircuitBreaker(failure_threshold=2, recovery_time=3)
    
    # Run pipeline multiple times to simulate the ongoing ban and system resilience
    for step in range(1, 6):
        print(f"\nIteration {step}:")
        run_deployment_pipeline(circuit_breaker)
        time.sleep(1)
