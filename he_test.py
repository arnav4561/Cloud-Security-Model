from Pyfhel import Pyfhel
import numpy as np

# 1. SETUP: Create an empty HE object
HE = Pyfhel()

# 2. CONTEXT & KEY GENERATION: Define the encryption "rules" and generate keys
HE.contextGen(scheme='bfv', n=2**14, t_bits=20)
HE.keyGen()  # Generates public/secret keys

print("✅ HE Context and Keys generated.")

# 3. ENCRYPTION: Encrypt two numbers
integer1 = np.array([123], dtype=np.int64)
integer2 = np.array([456], dtype=np.int64)

ctxt1 = HE.encryptInt(integer1)
ctxt2 = HE.encryptInt(integer2)

print(f"Number 1 ({integer1[0]}) has been encrypted.")
print(f"Number 2 ({integer2[0]}) has been encrypted.")

# 4. HOMOMORPHIC OPERATION: Add the two encrypted numbers together
ctxt_sum = ctxt1 + ctxt2

print("\n➕ Performing homomorphic addition on the two encrypted numbers...")

# 5. DECRYPTION: Decrypt the result
result = HE.decryptInt(ctxt_sum)[0]  # The result will be a numpy array; get the first element

print("✅ Decryption complete.")

# 6. VERIFICATION: Check the result
print("\n--- Verification ---")
print(f"Original calculation: {integer1[0]} + {integer2[0]} = {integer1[0] + integer2[0]}")
print(f"Result from HE:       {result}")

assert (integer1[0] + integer2[0]) == result
print("🎉 Success! The homomorphic calculation is correct.")
