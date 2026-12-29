from supervisor_agent import decide
from llm_router import route

TESTS = [
    ("Celebrity wedding draws huge crowds", "discard"),
    ("Cricket final ends in a thriller", "discard"),
    ("New museum opens in Paris", "discard"),
    ("Routine inspection at Mumbai port", "update_kb"),
    ("Scheduled upgrade at Kochi container terminal", "update_kb"),
    ("Indian refiner renews existing crude supply contract", "update_kb"),
    ("India and EU discuss new tariff terms", "brief_interrogate"),
    ("China reviews rare earth export rules", "brief_interrogate"),
    ("OPEC ministers to debate output policy", "brief_interrogate"),
    ("Extreme weather shuts Chennai port", "simulate"),
    ("Houthi strikes halt Red Sea shipping", "simulate"),
    ("China bans gallium exports", "simulate"),
]

llm_correct = keyword_correct = fallbacks = 0
for headline, expected in TESTS:
    answer, routed_by = route(headline, "", decide)
    llm_correct += answer == expected
    keyword_correct += decide(headline) == expected
    fallbacks += routed_by != "llm"
    if answer != expected:
        print(f"LLM missed: {headline} -> {answer}, expected {expected}")

print(f"LLM: {llm_correct}/{len(TESTS)}  Keywords: {keyword_correct}/{len(TESTS)}  Fallbacks: {fallbacks}")
