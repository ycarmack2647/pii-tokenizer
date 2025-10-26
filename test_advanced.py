# test_advanced.py - Batch processing
from pii_tokenizer import PIITokenizer
import time

def test_batch_processing():
    """Test processing multiple records efficiently"""
    tokenizer = PIITokenizer()
    
    # Simulate customer database
    customers = [
        {"id": 1, "notes": "Customer John Doe, email: john@example.com"},
        {"id": 2, "notes": "Contact Sarah at sarah@test.com, phone: 555-1234"},
        {"id": 3, "notes": "John Doe called again about order #123"},  # Same John
    ]
    
    print("\n" + "="*70)
    print("BATCH PROCESSING TEST")
    print("="*70)
    
    start = time.time()
    
    for customer in customers:
        print(f"\nProcessing customer #{customer['id']}...")
        tokenized, _ = tokenizer.tokenize(customer['notes'], verbose=False)
        customer['tokenized_notes'] = tokenized
        print(f"  Original: {customer['notes']}")
        print(f"  Tokenized: {tokenized}")
    
    elapsed = time.time() - start
    print(f"\n✅ Processed {len(customers)} records in {elapsed:.2f} seconds")
    print(f"Average: {elapsed/len(customers):.2f} seconds per record")

if __name__ == "__main__":
    test_batch_processing()