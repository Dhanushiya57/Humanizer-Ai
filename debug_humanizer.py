#!/usr/bin/env python
"""Debug humanizer to see each transformation step"""

import re
from app.text_humanizer import TextHumanizer

humanizer = TextHumanizer()

test_text = "In conclusion, it is important to note that this approach has the ability to improve efficiency significantly."

print("=" * 80)
print("HUMANIZER STEP-BY-STEP DEBUGGING")
print("=" * 80)

print(f"\nOriginal:\n{test_text}\n")

# Step by step
text = test_text

# 1. Grammar correction
step1 = humanizer._correct_grammar(text)
print(f"1. After Grammar Correction:\n{step1}\n")

# 2. Reduce complexity
step2 = humanizer._reduce_sentence_complexity(step1)
print(f"2. After Reduce Complexity:\n{step2}\n")

# 3. Improve passive voice
step3 = humanizer._improve_passive_voice(step2)
print(f"3. After Improve Passive Voice:\n{step3}\n")

# 4. Replace AI words
step4 = humanizer._replace_ai_words(step3)
print(f"4. After Replace AI Words:\n{step4}\n")

# 5. Replace robotic phrases
step5 = humanizer._replace_robotic_phrases(step4)
print(f"5. After Replace Robotic Phrases:\n{step5}\n")

# 6. Remove redundancy
step6 = humanizer._remove_redundancy(step5)
print(f"6. After Remove Redundancy:\n{step6}\n")

# 7. Improve flow
step7 = humanizer._improve_sentence_flow(step6)
print(f"7. After Improve Flow:\n{step7}\n")

# 8. Apply tone
step8 = humanizer._apply_tone(step7, 'professional')
print(f"8. After Apply Tone:\n{step8}\n")

# 9. Vary structure
step9 = humanizer._vary_sentence_structure(step8)
print(f"9. After Vary Structure:\n{step9}\n")

# 10. Add natural expressions
step10 = humanizer._add_natural_expressions(step9, 'professional')
print(f"10. After Add Natural Expressions:\n{step10}\n")

# 11. Fix spacing
step11 = humanizer._fix_spacing(step10)
print(f"11. Final Result:\n{step11}\n")

print("=" * 80)
