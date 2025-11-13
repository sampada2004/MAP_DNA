import random
import sys
import os

def generate_dna(length):
    """Generate a random DNA sequence of given length."""
    return ''.join(random.choice('AGCT') for _ in range(length))

def main():
    # Default length = 10000 if not passed as argument
    length = int(sys.argv[1]) if len(sys.argv) > 1 else 10000
    
    # Create 'data' folder if not exists
    os.makedirs('data', exist_ok=True)

    # Generate and save two random sequences
    seq1 = generate_dna(length)
    seq2 = generate_dna(length)

    with open('data/random1.txt', 'w') as f1, open('data/random2.txt', 'w') as f2:
        f1.write(seq1)
        f2.write(seq2)

    print(f"✅ Generated two random DNA sequences of length {length} each.")
    print("📂 Saved as:")
    print("  data/random1.txt")
    print("  data/random2.txt")

if __name__ == "__main__":
    main()
