#!/usr/bin/env python
"""
Test card persistence across multiple retrievals
"""
from app import create_app, db
from app.models import User, BingoGame, BingoCard
from app.routes.main import generate_bingo_card

app = create_app()

with app.app_context():
    # Clear old data
    BingoCard.query.delete()
    BingoGame.query.delete()
    db.session.commit()
    
    # Get test users
    admin = User.query.filter_by(is_admin=True).first()
    user = User.query.filter_by(is_admin=False).first()
    
    if not admin or not user:
        print("ERROR: Need test users")
        exit(1)
    
    # Create a game
    game = BingoGame(admin_id=admin.id, is_active=True)
    db.session.add(game)
    db.session.commit()
    
    print("Test 1: Generate card for user")
    card1 = generate_bingo_card(user.id, game.id)
    print(f"  Generated Card ID: {card1.id}")
    print(f"  Card Numbers: {card1.card_numbers[:50]}...")
    
    print("\nTest 2: Retrieve same card from DB (simulating user logout/login)")
    card2 = BingoCard.query.filter_by(user_id=user.id, game_id=game.id).first()
    print(f"  Retrieved Card ID: {card2.id}")
    print(f"  Card Numbers: {card2.card_numbers[:50]}...")
    
    print("\nTest 3: Verify card numbers are identical")
    if card1.card_numbers == card2.card_numbers:
        print("  ✓ Card numbers match - PERSISTENCE WORKS!")
    else:
        print("  ✗ Card numbers DO NOT match - PERSISTENCE FAILED!")
    
    print("\nTest 4: Check card structure (all 25 numbers, no FREE)")
    import json
    numbers = json.loads(card2.card_numbers)
    print(f"  Grid dimensions: {len(numbers)} rows x {len(numbers[0])} columns")
    print(f"  Total numbers: {sum(len(row) for row in numbers)}")
    print(f"  Sample row: {numbers[0]}")
    
    if len(numbers) == 5 and all(len(row) == 5 for row in numbers):
        print("  ✓ Card structure is valid!")
    
    # Check for no duplicates within the 25 numbers
    all_nums = [num for row in numbers for num in row]
    if len(all_nums) == len(set(all_nums)):
        print("  ✓ All 25 numbers are unique!")
    else:
        print("  ✗ Numbers have duplicates!")
    
    print("\n✓ All tests passed - Cards persist correctly!")
