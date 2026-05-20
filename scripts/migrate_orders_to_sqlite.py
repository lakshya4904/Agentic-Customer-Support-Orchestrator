"""
Migration Script: In-Memory Orders to SQLite Database

This script migrates existing order data from the in-memory ORDERS_DB dictionary
in tools/order_tools.py to the persistent SQLite database.

Usage:
    python scripts/migrate_orders_to_sqlite.py

Requirements: 1.1, 1.2
"""

import sys
import os
from datetime import datetime

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tools.order_tools import ORDERS_DB
from data.database.db_manager import DatabaseManager


def migrate_orders(db_path: str = "data/database/database.db", backup: bool = True):
    """
    Migrate all orders from in-memory storage to SQLite database.
    
    Args:
        db_path: Path to the SQLite database file
        backup: Whether to create a backup of existing data
        
    Returns:
        Tuple of (success_count, error_count, errors_list)
    """
    print("="*70)
    print("ORDER MIGRATION: In-Memory → SQLite")
    print("="*70)
    print()
    
    # Initialize database manager
    print(f"📁 Database path: {db_path}")
    db_manager = DatabaseManager(db_path)
    
    # Initialize schema (creates tables if they don't exist)
    print("🔧 Initializing database schema...")
    db_manager.initialize_schema()
    print("✅ Schema initialized")
    print()
    
    # Create backup if requested
    if backup:
        backup_path = f"{db_path}.backup.{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        print(f"💾 Creating backup: {backup_path}")
        try:
            import shutil
            if os.path.exists(db_path):
                shutil.copy2(db_path, backup_path)
                print(f"✅ Backup created: {backup_path}")
            else:
                print("ℹ️  No existing database to backup")
        except Exception as e:
            print(f"⚠️  Backup failed: {e}")
            print("   Continuing with migration...")
        print()
    
    # Migrate orders
    print(f"📦 Found {len(ORDERS_DB)} orders to migrate")
    print()
    
    success_count = 0
    error_count = 0
    errors = []
    
    for order_id, order in ORDERS_DB.items():
        try:
            print(f"  Migrating {order_id}...", end=" ")
            
            # Format order_date as string for SQLite
            order_date_str = order.order_date.strftime("%Y-%m-%d %H:%M:%S")
            
            # Insert order into database
            db_manager.insert_order(
                order_id=order.order_id,
                customer_id=order.customer_id,
                product_name=order.product_name,
                quantity=order.quantity,
                status=order.status,
                order_date=order_date_str,
                total_amount=order.total_amount
            )
            
            print("✅")
            success_count += 1
            
        except Exception as e:
            print(f"❌ Error: {e}")
            error_count += 1
            errors.append((order_id, str(e)))
    
    print()
    print("="*70)
    print("MIGRATION SUMMARY")
    print("="*70)
    print(f"✅ Successfully migrated: {success_count} orders")
    print(f"❌ Failed: {error_count} orders")
    
    if errors:
        print()
        print("Errors:")
        for order_id, error in errors:
            print(f"  - {order_id}: {error}")
    
    print()
    
    # Verify migration
    print("🔍 Verifying migration...")
    try:
        for order_id in ORDERS_DB.keys():
            db_order = db_manager.get_order_by_id(order_id)
            if db_order:
                print(f"  ✅ {order_id} verified in database")
            else:
                print(f"  ❌ {order_id} NOT FOUND in database")
                error_count += 1
    except Exception as e:
        print(f"  ⚠️  Verification error: {e}")
    
    print()
    print("="*70)
    
    if error_count == 0:
        print("🎉 MIGRATION COMPLETED SUCCESSFULLY!")
        print()
        print("Next steps:")
        print("  1. Test the database by running: python tools/db_tools.py")
        print("  2. Update your application to use db_tools instead of order_tools")
        print("  3. Consider archiving the in-memory ORDERS_DB after verification")
    else:
        print("⚠️  MIGRATION COMPLETED WITH ERRORS")
        print(f"   Please review the {error_count} error(s) above")
    
    print("="*70)
    print()
    
    return success_count, error_count, errors


def verify_migration(db_path: str = "data/database/database.db"):
    """
    Verify that all orders from ORDERS_DB exist in the database.
    
    Args:
        db_path: Path to the SQLite database file
    """
    print("="*70)
    print("MIGRATION VERIFICATION")
    print("="*70)
    print()
    
    db_manager = DatabaseManager(db_path)
    
    print(f"📋 Checking {len(ORDERS_DB)} orders...")
    print()
    
    all_verified = True
    
    for order_id, original_order in ORDERS_DB.items():
        db_order = db_manager.get_order_by_id(order_id)
        
        if not db_order:
            print(f"❌ {order_id}: NOT FOUND in database")
            all_verified = False
            continue
        
        # Verify all fields match
        mismatches = []
        
        if db_order['order_id'] != original_order.order_id:
            mismatches.append("order_id")
        if db_order['customer_id'] != original_order.customer_id:
            mismatches.append("customer_id")
        if db_order['product_name'] != original_order.product_name:
            mismatches.append("product_name")
        if db_order['quantity'] != original_order.quantity:
            mismatches.append("quantity")
        if db_order['status'] != original_order.status:
            mismatches.append("status")
        if abs(db_order['total_amount'] - original_order.total_amount) > 0.01:
            mismatches.append("total_amount")
        
        if mismatches:
            print(f"⚠️  {order_id}: Field mismatches: {', '.join(mismatches)}")
            all_verified = False
        else:
            print(f"✅ {order_id}: All fields match")
    
    print()
    print("="*70)
    
    if all_verified:
        print("✅ ALL ORDERS VERIFIED SUCCESSFULLY")
    else:
        print("❌ VERIFICATION FAILED - Some orders have issues")
    
    print("="*70)
    print()
    
    return all_verified


def main():
    """Main migration execution"""
    import argparse
    
    parser = argparse.ArgumentParser(
        description="Migrate orders from in-memory storage to SQLite database"
    )
    parser.add_argument(
        "--db-path",
        default="data/database/database.db",
        help="Path to SQLite database (default: data/database/database.db)"
    )
    parser.add_argument(
        "--no-backup",
        action="store_true",
        help="Skip creating a backup of existing database"
    )
    parser.add_argument(
        "--verify-only",
        action="store_true",
        help="Only verify existing migration, don't migrate"
    )
    
    args = parser.parse_args()
    
    if args.verify_only:
        verify_migration(args.db_path)
    else:
        success, errors, error_list = migrate_orders(
            db_path=args.db_path,
            backup=not args.no_backup
        )
        
        # Exit with error code if migration failed
        if errors > 0:
            sys.exit(1)


if __name__ == "__main__":
    main()
