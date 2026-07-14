"""Tests for src/analysis/sec_parser.py."""
from src.analysis.sec_parser import SECParser


class TestExtractRiskFactors:
    def test_extracts_section_between_1a_and_1b(self):
        text = (
            "PART I\n"
            "ITEM 1A. RISK FACTORS\n"
            "We face many risks including X and Y.\n"
            "ITEM 1B. UNRESOLVED STAFF COMMENTS\n"
            "Nothing here."
        )
        result = SECParser(text).extract_risk_factors()
        assert result.startswith("ITEM 1A. RISK FACTORS")
        assert "We face many risks" in result
        assert "ITEM 1B" not in result
        assert "UNRESOLVED STAFF COMMENTS" not in result

    def test_case_insensitive_pattern_matching(self):
        text = "Item 1A. Risk Factors\nSome risk.\nItem 2. Properties\nMore stuff."
        result = SECParser(text).extract_risk_factors()
        assert "Some risk." in result
        assert "Properties" not in result

    def test_no_match_returns_empty_string(self):
        assert SECParser("Nothing relevant in this document.").extract_risk_factors() == ""

    def test_empty_text_returns_empty_string(self):
        assert SECParser("").extract_risk_factors() == ""

    def test_falls_back_to_end_of_text_when_no_end_marker(self):
        text = "ITEM 1A. RISK FACTORS\nSome risk text with no further sections at all."
        result = SECParser(text).extract_risk_factors()
        assert result == text.strip()


class TestCleanRiskText:
    def test_removes_html_tags(self):
        assert SECParser("").clean_risk_text("<div>Hello <b>world</b></div>") == "Hello world"

    def test_removes_standalone_page_numbers(self):
        assert SECParser("").clean_risk_text("Line one\n42\nLine two") == "Line one\nLine two"

    def test_collapses_excessive_newlines(self):
        assert SECParser("").clean_risk_text("A\n\n\n\nB") == "A\n\nB"

    def test_removes_table_of_contents_lines(self):
        assert SECParser("").clean_risk_text("Intro\nTable of Contents\nBody") == "Intro\nBody"

    def test_strips_leading_and_trailing_whitespace(self):
        assert SECParser("").clean_risk_text("  \nHello\n  ") == "Hello"


class TestChunkText:
    def test_short_text_returns_single_chunk(self):
        text = "short text"
        assert SECParser("").chunk_text(text, max_chars=100) == [text]

    def test_long_text_splits_into_overlapping_chunks(self):
        text = "A" * 10 + "B" * 10 + "C" * 10 + "D" * 10  # 40 distinguishable chars
        chunks = SECParser("").chunk_text(text, max_chars=15, overlap=5)
        assert chunks == [
            "AAAAAAAAAABBBBB",
            "BBBBBBBBBBCCCCC",
            "CCCCCCCCCCDDDDD",
            "DDDDDDDDDD",
        ]
        # Each consecutive pair overlaps by exactly `overlap` characters
        for i in range(len(chunks) - 1):
            assert chunks[i][-5:] == chunks[i + 1][:5]
