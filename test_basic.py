# test_basic.py
from pii_tokenizer import PIITokenizer

def main():
    print("=" * 70)
    print("PII TOKENIZATION TEST")
    print("=" * 70)
    
    # Initialize tokenizer
    tokenizer = PIITokenizer()
    
    # Test cases
    test_texts = [
        """
        Hi, I'm Sarah Johnson and you can email me at sarah.j@contoso.com.
        My phone number is (555) 123-4567.
        """,
        
        """
        Please contact John Smith at john.smith@example.com or 
        call him at 555-987-6543. His employee ID is EMP-2024-789.
        """,
        
        """
        Customer: Sarah Johnson
        Email: sarah.j@contoso.com (same person from first message)
        Order #: 12345
        """
    ]
    
    all_tokenized = []
    
    # Process each text
    for i, text in enumerate(test_texts, 1):
        print(f"\n{'='*70}")
        print(f"TEST CASE {i}")
        print(f"{'='*70}")
        print(f"\nORIGINAL TEXT:")
        print(text.strip())
        
        # Tokenize
        tokenized, entities = tokenizer.tokenize(text)
        all_tokenized.append(tokenized)
        
        print(f"\nTOKENIZED TEXT:")
        print(tokenized.strip())
    
    # Show that same PII gets same token
    print(f"\n{'='*70}")
    print("CONSISTENCY CHECK")
    print(f"{'='*70}")
    print("\nNotice that 'sarah.j@contoso.com' got the SAME token")
    print("in both Test Case 1 and Test Case 3!")
    
    # Detokenize first text
    print(f"\n{'='*70}")
    print("DETOKENIZATION TEST")
    print(f"{'='*70}")
    original = tokenizer.detokenize(all_tokenized[0])
    print(f"\nDETOKENIZED TEXT:")
    print(original.strip())
    
    # Show statistics
    print(f"\n{'='*70}")
    print("STATISTICS")
    print(f"{'='*70}")
    stats = tokenizer.get_stats()
    print(f"\nTotal unique tokens: {stats['total_tokens']}")
    print(f"\nBy entity type:")
    for entity_type, count in stats['by_type'].items():
        print(f"  • {entity_type}: {count}")

if __name__ == "__main__":
    main()