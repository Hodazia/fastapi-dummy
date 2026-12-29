
import sys
import logging

import mcp.client.auth.utils as auth_utils

logger = logging.getLogger(__name__)

_original_validator = auth_utils.validate_metadata_issuer


def compatible_validate_metadata_issuer(
    oauth_metadata,
    expected_issuer: str,
) -> None:

    actual_issuer = str(oauth_metadata.issuer)

    # Use the SDK's own URL-aware issuer comparison.
    if auth_utils.issuers_match(
        actual_issuer,
        expected_issuer,
    ):
        return

    # Preserve the SDK's original strict error for
    # genuinely different issuers.
    return _original_validator(
        oauth_metadata,
        expected_issuer,
    )


def install_oauth_compatibility():

    # Patch the canonical utility.
    auth_utils.validate_metadata_issuer = (
        compatible_validate_metadata_issuer
    )

    # Also patch modules that imported the original
    # function directly before this compatibility layer ran.
    for module in tuple(sys.modules.values()):

        if module is None:
            continue

        if (
            getattr(module, "validate_metadata_issuer", None)
            is _original_validator
        ):
            module.validate_metadata_issuer = (
                compatible_validate_metadata_issuer
            )

    logger.info(
        "[OAUTH COMPAT] Root issuer comparison compatibility enabled"
    )
