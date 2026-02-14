from agent.prompts import CAREER_PAGE_SYSTEM_PROMPT


def test_prompt_mentions_linkedin():
    assert "LinkedIn" in CAREER_PAGE_SYSTEM_PROMPT


def test_prompt_is_static():
    # Prompt should not contain format placeholders
    assert "{company_url}" not in CAREER_PAGE_SYSTEM_PROMPT
    assert "{" not in CAREER_PAGE_SYSTEM_PROMPT


def test_prompt_contains_key_instructions():
    prompt = CAREER_PAGE_SYSTEM_PROMPT.lower()

    assert "careers" in prompt
    assert "jobs" in prompt
    assert "extract_hyperlinks" in prompt
    assert "/careers" in prompt
    assert "/jobs" in prompt
