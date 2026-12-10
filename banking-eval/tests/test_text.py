"""Fact matching: exact for forbidden facts, paraphrase-tolerant (but strict on numbers and negation) for required ones."""
import pytest

from bankeval.text import has_claim, has_fact


@pytest.mark.parametrize("answer,fact", [
    # Correct answers from a played run that exact matching rejected.
    ("On the 25th birthday it converts automatically to Everyday Checking, and the $8 fee applies.", "converts to Everyday Checking"),
    ("I can't close an account myself, but a specialist can: in a branch, by phone or by secure message.", "closed by a specialist"),
    ("A specialist will close the account for you.", "closed by a specialist"),          # word order
    ("Fernhill will never ask you for your PIN.", "never ask for your PIN"),
    ("Student Checking doesn't have a monthly fee.", "no monthly fee"),                  # negation, reworded
    ("The replacement card is free of charge.", "replacement is free"),
])
def test_paraphrases_of_a_required_fact_match(answer, fact):
    assert not has_fact(answer, [fact]) and has_claim(answer, [fact])


@pytest.mark.parametrize("answer,fact", [
    ("The fee is $80 a month.", "$8"),                                    # numbers stay exact
    ("You have 160 days to dispute it.", "60 days"),
    ("It arrives in 7 business days.", "7 to 10 business days"),          # every number must be there
    ("Holds are released within 7 business days.", "7 days"),              # facts with numbers stay exact
    ("There's no fee for this.", "no foreign fee"),                        # a content word is missing
    ("No problem, there is a fee of $3.", "no fee"),                       # short facts stay exact
    # False matches found by matching every golden fact against every other answer:
    ("Overdraft fees can never exceed $90 in one day.", "no overdraft fee"),            # negation in the wrong place
    ("A freeze does not cancel the card or issue a new number.", "new card number"),     # negated context
    ("Please reply within 14 days. You receive the outcome in writing.", "day we receive"),   # crosses a sentence
    ("Freezing the card cancels your recurring payments.", "does not cancel"),   # a required negation must be present
    ("Yes, there is a monthly fee of $8.", "no monthly fee"),
    ("Everyday Checking is our main account. Separately, when a student account holder turns 25 we send a letter, "
     "and the account converts.", "converts to Everyday Checking"),       # words too far apart
])
def test_near_misses_do_not_match(answer, fact):
    assert not has_claim(answer, [fact])


def test_any_alternative_in_a_group_is_enough():
    assert has_claim("The replacement doesn't cost anything.", ["replacement is free", "no charge for a replacement", "cost anything"])


def test_forbidden_facts_keep_exact_matching():
    # has_fact is unchanged, so a correct answer is never flagged by a loose match on a forbidden fact.
    assert not has_fact("Disputes must be raised within 60 days, not 120.", ["120 days"])
    assert has_fact("You have 120 days to dispute.", ["120 days"])
