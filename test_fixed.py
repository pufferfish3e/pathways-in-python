import pandas as pd

# Lab vial inventory (100 vials, sorted by ID)
vials = pd.DataFrame({
    'vial_id': [f'V{str(i).zfill(3)}' for i in range(1, 101)],
    'pH': [7.0] * 66 + [4.8] + [7.0] * 33,  # V067 is contaminated
})

print("CONTAMINATION ALERT")
print("Searching 100 vials using binary search...")
print("-" * 60)

# Step 1: Initialize search boundaries
low = 0
high = len(vials) - 1
iteration = 0
found = False

# Step 2: Binary search loop
while low <= high:
    iteration += 1
    
    mid = (low + high) // 2
    
    mid_vial_id = vials.iloc[mid]['vial_id']
    mid_pH = vials.iloc[mid]['pH']
    
    print(f"Iteration {iteration}: Checking {mid_vial_id} (pH: {mid_pH})")
    
    # Check if we found the contaminated vial
    if mid_vial_id >= 'V042' and mid_pH < 6.0:
        found = True
        break
    
    # Decide which half to search
    # If current vial is before V042 OR has normal pH, search right
    if mid_vial_id < 'V042' or mid_pH >= 6.0:
        low = mid + 1
    else:
        high = mid - 1

# Step 3: Display results
if found:
    print(f"\nCONTAMINATION SOURCE LOCATED: {mid_vial_id}")
    print(f"Search completed in {iteration} iterations")
    print(f"pH reading: {mid_pH}")
    print("DOOR UNLOCKING...")
else:
    print("\nSEARCH FAILED!")
