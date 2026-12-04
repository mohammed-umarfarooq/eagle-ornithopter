"""
Project Aquila: Eagle-Inspired Robotic Ornithopter
Master Technical Drawing Generator Script
Executes all drawing generators to produce the complete 9-sheet engineering drawing package.
"""

import os
import sys

# Ensure local directory is in python search path
current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.append(current_dir)

import generate_part1
import generate_part2
import generate_part3

def main():
    print("=" * 80)
    print("PROJECT AQUILA: GENERATING COMPLETE 9-SHEET TECHNICAL DRAWING PACKAGE")
    print("=" * 80)

    print("\n--- Part 1: Overall General Arrangement Drawings ---")
    generate_part1.generate_overall_top_view()
    generate_part1.generate_overall_front_view()
    generate_part1.generate_overall_side_view()

    print("\n--- Part 2: Wing & Hinge Detailed Mechanical Drawings ---")
    generate_part2.generate_wing_dimensions()
    generate_part2.generate_wing_cross_section()
    generate_part2.generate_wing_hinge_detail()

    print("\n--- Part 3: Body, Tail & Exploded Assembly Drawings ---")
    generate_part3.generate_body_dimensions()
    generate_part3.generate_tail_dimensions()
    generate_part3.generate_exploded_assembly()

    print("\n" + "=" * 80)
    print("ALL 9 TECHNICAL ENGINEERING DRAWINGS GENERATED SUCCESSFULLY (300 DPI, ANSI B)")
    print("=" * 80)

if __name__ == '__main__':
    main()
