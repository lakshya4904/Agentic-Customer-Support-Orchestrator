from datasets import load_dataset
import os

def format_instruction(sample):
    """
    Converts a raw Bitext sample into the Alpaca format.
    Standard Format:
    ### Instruction:
    {instruction}
    
    ### Response:
    {response}
    """
    # Adjust these keys based on the exact column names in your HF dataset
    instruction = sample.get("instruction", "")
    intent = sample.get("intent", "Customer Support")
    response = sample.get("response", "")

    # We wrap the intent into the instruction to give the model context
    full_instruction = f"Role: Customer Support. Intent: {intent}. Task: {instruction}"
    
    return {
        "text": f"### Instruction:\n{full_instruction}\n\n### Response:\n{response}"
    }

def main():
    dataset_name = "bitext/Bitext-customer-support-llm-chatbot-training-dataset"
    print(f"📥 Loading {dataset_name}...")
    
    # Load only the train split to save time
    dataset = load_dataset(dataset_name, split="train")

    # Apply formatting
    print("🧹 Formatting to Alpaca style...")
    formatted_dataset = dataset.map(format_instruction, remove_columns=dataset.column_names)

    # Save locally so we can upload it to Google Colab
    formatted_dataset.to_json("data/customer_support_train.jsonl")
    print("✅ Preprocessing complete. File saved to data/customer_support_train.jsonl")

if __name__ == "__main__":
    main()