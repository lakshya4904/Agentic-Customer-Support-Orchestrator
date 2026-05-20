"""
Script to add return policy information to the knowledge base.
"""
import os
import sys
import chromadb

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def add_policy_data():
    """Add return and refund policy information to the knowledge base."""
    
    # Initialize ChromaDB
    db_client = chromadb.PersistentClient(path="./db/knowledge_base")
    collection = db_client.get_or_create_collection(name="tech_knowledge")
    
    # Policy documents to add
    policies = [
        {
            "id": "return_policy_general",
            "document": "Return Policy: Customers can return delivered orders within 30 days of delivery for a full refund. Items must be in original condition with tags attached. Free return shipping is provided for all eligible returns.",
            "metadata": {"type": "policy", "category": "returns"}
        },
        {
            "id": "return_policy_conditions",
            "document": "Return Conditions: To be eligible for a return, the product must be unused, in the same condition as received, and in the original packaging. Proof of purchase or receipt is required for all returns.",
            "metadata": {"type": "policy", "category": "returns"}
        },
        {
            "id": "refund_policy",
            "document": "Refund Policy: Once we receive and inspect your returned item, we will process your refund within 5-7 business days. The refund will be credited to your original payment method. Shipping costs are non-refundable except in cases of defective or damaged items.",
            "metadata": {"type": "policy", "category": "refunds"}
        },
        {
            "id": "return_process",
            "document": "Return Process: To initiate a return, log into your account, go to Order History, select the order, and click 'Request Return'. Print the prepaid return label and ship the item back. You will receive a confirmation email once your return is processed.",
            "metadata": {"type": "policy", "category": "returns"}
        },
        {
            "id": "non_returnable_items",
            "document": "Non-Returnable Items: Certain items cannot be returned including downloadable software, gift cards, perishable goods, and personalized items. Final sale items are also not eligible for returns.",
            "metadata": {"type": "policy", "category": "returns"}
        },
        {
            "id": "exchange_policy",
            "document": "Exchange Policy: If you need to exchange an item for a different size or color, please return the original item and place a new order. Exchanges are processed as returns followed by new purchases to ensure faster service.",
            "metadata": {"type": "policy", "category": "exchanges"}
        }
    ]
    
    # Add policies to the collection
    for policy in policies:
        collection.upsert(
            documents=[policy["document"]],
            metadatas=[policy["metadata"]],
            ids=[policy["id"]]
        )
        print(f"✓ Added: {policy['id']}")
    
    print(f"\n✅ Successfully added {len(policies)} policy documents to the knowledge base.")
    print(f"📊 Total items in collection: {collection.count()}")

if __name__ == "__main__":
    add_policy_data()
