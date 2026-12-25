"""Latin Core and Vietnamese additions beyond printable ASCII."""

from kibernetyk_mono_font_builder.core import GlyphGroup

from .letters import GROUPS as LETTER_GROUPS
from .support import BUILDERS as SUPPORT_BUILDERS
from .vietnamese import BUILDERS as VIETNAMESE_BUILDERS

GROUPS = (
    *LETTER_GROUPS,
    GlyphGroup("latin.support", SUPPORT_BUILDERS),
    GlyphGroup(
        "latin.vietnamese",
        VIETNAMESE_BUILDERS,
        # Shared GF Latin Vietnamese characters plus dotless i for top tones.
        includes=tuple(
            "!\"#%&'()*+,-./0123456789:;?@[]–—‘’“”…"
            "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"
            "ÀÁÂÃÈÉÊÌÍÒÓÔÕÙÚÝàáâãèéêìíòóôõùúýĂăĐđỲỳı"
            "\u0300\u0301\u0302\u0303\u0306"
        ),
    ),
)

__all__ = ["GROUPS", "LETTER_GROUPS", "SUPPORT_BUILDERS", "VIETNAMESE_BUILDERS"]

