# backend/backfill_risk_scores.py

import sys
import argparse
import time
import uuid
import traceback
from collections import Counter

from sqlalchemy.orm import Session
from app.core.database import SessionLocal
from app.models.transaction import Transaction
from app.models.risk_score import RiskScore
from app.models.case import Case
from app.models.alert import Alert
from app.services.risk_service import risk_scoring_service


def run_audit(db: Session):
    """
    Perform a pre-run database consistency audit.
    """
    print("DATABASE AUDIT REPORT")
    print("=" * 60)
    
    total_txns = db.query(Transaction).count()
    total_scores = db.query(RiskScore).count()
    total_cases = db.query(Case).count()
    total_alerts = db.query(Alert).count()
    
    # Identify scored transactions
    scored_txn_ids = {s.transaction_id for s in db.query(RiskScore.transaction_id).all()}
    
    # Query transactions lacking a score
    all_txn_ids = {t.transaction_id for t in db.query(Transaction.transaction_id).all()}
    missing_ids = all_txn_ids - scored_txn_ids
    
    print(f"Current Transaction Count: {total_txns}")
    print(f"Current Risk Score Count:  {total_scores}")
    print(f"Current Case Count:        {total_cases}")
    print(f"Current Alert Count:       {total_alerts}")
    print(f"Transactions Scanned:      {total_txns}")
    print(f"Already Scored:            {len(scored_txn_ids)}")
    print(f"Missing RiskScores:        {len(missing_ids)}")
    print("=" * 60)
    
    return missing_ids


def execute_backfill(dry_run=True, batch_size=100):
    db = SessionLocal()
    try:
        # Step 1: Run audit and get missing IDs
        missing_ids = run_audit(db)
        
        if not missing_ids:
            print("No missing risk scores to process. Database is consistent.")
            return
            
        print(f"\nStarting {'DRY RUN' if dry_run else 'ACTUAL BACKFILL'}...")
        if dry_run:
            print("NOTE: No changes will be committed to the database.")
        print("-" * 60)
        
        # Query all missing transactions
        transactions = (
            db.query(Transaction)
            .filter(Transaction.transaction_id.in_(missing_ids))
            .order_by(Transaction.created_at.asc())
            .all()
        )
        
        scanned_count = len(transactions)
        new_scores_count = 0
        failed_count = 0
        risk_distribution = Counter()
        
        start_time = time.time()
        
        # Process in batches
        for i in range(0, scanned_count, batch_size):
            batch = transactions[i : i + batch_size]
            print(f"Processing batch {i // batch_size + 1} (Transactions {i + 1} to {min(i + batch_size, scanned_count)} of {scanned_count})...")
            
            try:
                for txn in batch:
                    try:
                        # Call live hybrid scoring pipeline
                        score_res = risk_scoring_service.calculate_hybrid_score(db, txn)
                        risk_level = score_res["risk_level"]
                        risk_distribution[risk_level] += 1
                        
                        if not dry_run:
                            # Create RiskScore record matching live transaction routes
                            risk_score = RiskScore(
                                risk_score_id=str(uuid.uuid4()),
                                transaction_id=txn.transaction_id,
                                rule_score=score_res["rule_score"],
                                ml_score=score_res["ml_score"],
                                unified_risk_score=score_res["unified_risk_score"],
                                risk_level=risk_level,
                                is_flagged=risk_level in ["HIGH", "CRITICAL"],
                                evaluated_at=txn.created_at
                            )
                            db.add(risk_score)
                            
                        new_scores_count += 1
                    except Exception as e:
                        failed_count += 1
                        print(f"Error scoring transaction {txn.transaction_id}: {e}")
                
                # Commit or rollback current batch
                if not dry_run:
                    db.commit()
                    print(f"Successfully committed batch.")
            except Exception as batch_error:
                if not dry_run:
                    db.rollback()
                    print(f"Batch execution failed! Rolling back changes for this batch. Error: {batch_error}")
                    # Re-count failures for this batch
                    new_scores_count -= len(batch)
                    failed_count += len(batch)
        
        end_time = time.time()
        execution_time = end_time - start_time
        
        # Step 2: Print summary report
        print("\n" + "=" * 60)
        print("BACKFILL SUMMARY")
        print("=" * 60)
        print(f"Transactions Scanned:     {scanned_count}")
        print(f"Already Scored:           {db.query(Transaction).count() - scanned_count}")
        print(f"New RiskScores Created:   {new_scores_count if not dry_run else 0} (Simulated: {new_scores_count if dry_run else 0})")
        print(f"Failed:                   {failed_count}")
        print(f"Execution Time:           {execution_time:.2f} seconds")
        print("-" * 60)
        print("Risk Distribution:")
        print(f"  LOW:      {risk_distribution['LOW']}")
        print(f"  MEDIUM:   {risk_distribution['MEDIUM']}")
        print(f"  HIGH:     {risk_distribution['HIGH']}")
        print(f"  CRITICAL: {risk_distribution['CRITICAL']}")
        print("=" * 60)
        
        if dry_run:
            print("Dry run completed successfully. No database modifications performed.")
        else:
            print("Actual backfill completed successfully.")
            
    except Exception as e:
        print(f"Critical error during backfill script execution: {e}")
        traceback.print_exc()
    finally:
        db.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="One-time historical RiskScore backfill script for Nexora.")
    parser.add_argument(
        "--dry-run",
        action="store_true",
        default=False,
        help="Run scoring calculations without persisting records to the database."
    )
    parser.add_argument(
        "--batch-size",
        type=int,
        default=100,
        help="Number of records to commit at once during actual backfill."
    )
    
    args = parser.parse_args()
    
    execute_backfill(dry_run=args.dry_run, batch_size=args.batch_size)
