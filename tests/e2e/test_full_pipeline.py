"""End-to-end tests for the full pipeline (real Claude API calls).

WARNING: These tests make real API calls and cost money.
Run with: pytest tests/e2e -v -m e2e
"""

import pytest

# TODO: Implement e2e tests
# - Test full pipeline with real Gatsby text
# - Verify output quality
# - Test PDF generation


@pytest.mark.e2e
class TestFullPipeline:
    @pytest.mark.skip(reason="E2E test - costs money, run manually")
    async def test_full_pipeline(self):
        """Run the complete pipeline and verify outputs."""
        # TODO: Implement
        pass
