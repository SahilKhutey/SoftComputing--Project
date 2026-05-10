import sys
import os

# Add root to path
sys.path.append(os.getcwd())

from core.verifier import SystemVerifier

print("Running SoftComputing Suite Verification...")
print("-" * 40)
results = SystemVerifier.verify_all()
for engine, status in results.items():
    print(f"{engine:25}: {status}")
print("-" * 40)
print("Verification Complete.")
