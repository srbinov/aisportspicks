#!/usr/bin/env python3
"""
Display picks with clear market formatting
"""

import json

def display_picks_clearly():
    """Display the AI parlay picks with clear market formatting."""
    
    try:
        with open('ai_parlay_analysis.json', 'r') as f:
            data = json.load(f)
    except FileNotFoundError:
        print("No parlay analysis found. Please run the AI parlay optimizer first.")
        return
    
    print("🎯 AI PARLAY RECOMMENDATIONS - OCTOBER 23, 2025")
    print("=" * 80)
    
    optimal_parlays = data.get('optimal_parlays', [])
    enhanced_picks = data.get('enhanced_picks', [])
    
    # Create a lookup for pick details
    pick_lookup = {}
    for pick in enhanced_picks:
        pick_lookup[pick['pick']] = pick
    
    print("TOP PARLAY RECOMMENDATIONS:")
    print("-" * 50)
    
    for i, parlay in enumerate(optimal_parlays[:3], 1):
        print(f"{i}. {parlay['legs']}-LEG PARLAY")
        print(f"   Expected Value: {parlay['parlay_ev']:+.1%}")
        print(f"   AI Confidence: {parlay['ai_confidence_score']:.0f}%")
        print(f"   Recommended Stake: ${parlay['recommended_stake']:.2f}")
        print()
        
        print("   PICKS:")
        for pick_name in parlay['picks']:
            if pick_name in pick_lookup:
                pick_data = pick_lookup[pick_name]
                market = pick_data['market']
                line = pick_data['line']
                odds = pick_data['odds']
                edge = pick_data['edge']
                
                # Format the pick clearly
                if 'OVER' in pick_name:
                    player = pick_name.split(' OVER ')[0]
                    line_value = pick_name.split(' OVER ')[1]
                    formatted_pick = f"   • {player} OVER {line_value} ({market.upper()})"
                else:
                    formatted_pick = f"   • {pick_name} ({market.upper()})"
                
                print(f"{formatted_pick}")
                print(f"     Odds: {odds} | Edge: {edge:+.1f}% | Confidence: {pick_data.get('enhanced_confidence', pick_data['confidence']):.0f}%")
            else:
                print(f"   • {pick_name}")
        
        print()
        print(f"   Reasoning: {parlay['reasoning']}")
        print()
        print("-" * 50)
        print()
    
    # Also show individual top picks
    print("TOP INDIVIDUAL PICKS:")
    print("-" * 50)
    
    # Sort by edge
    top_picks = sorted(enhanced_picks, key=lambda x: x['edge'], reverse=True)[:5]
    
    for i, pick in enumerate(top_picks, 1):
        market = pick['market']
        line = pick['line']
        odds = pick['odds']
        edge = pick['edge']
        confidence = pick.get('enhanced_confidence', pick['confidence'])
        
        # Format the pick clearly
        if 'OVER' in pick['pick']:
            player = pick['pick'].split(' OVER ')[0]
            line_value = pick['pick'].split(' OVER ')[1]
            formatted_pick = f"{player} OVER {line_value} ({market.upper()})"
        else:
            formatted_pick = f"{pick['pick']} ({market.upper()})"
        
        print(f"{i}. {formatted_pick}")
        print(f"   Odds: {odds} | Edge: {edge:+.1f}% | EV: {pick['ev']:+.3f} | Confidence: {confidence:.0f}%")
        print(f"   Stake: ${pick['stake']:.2f} | Kelly: {pick['kelly_fraction']:.3f}")
        print()

if __name__ == "__main__":
    display_picks_clearly()
