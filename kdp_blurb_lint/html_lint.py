"""HTML tag safety linter for Amazon KDP book descriptions."""

from html.parser import HTMLParser
from .models import Issue, Severity

# Amazon KDP supported HTML tags for book descriptions.
KDP_ALLOWED_TAGS = frozenset(
    {"b", "i", "u", "em", "strong", "p", "br", "ul", "ol", "li", "h4", "h5", "h6"}
)
VOID_TAGS = frozenset({"br"})
BLOCK_BREAK_TAGS = frozenset({"p", "br", "ul", "ol", "li", "h4", "h5", "h6"})


class _KDPHTMLParser(HTMLParser):
    """Parses KDP blurb HTML, collecting tag safety issues and visible text."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.stack: list[str] = []
        self.issues: list[Issue] = []
        self.text_parts: list[str] = []
        self.has_block_breaks: bool = False
        self._seen_disallowed: set[str] = set()
        self._seen_attr_tags: set[str] = set()

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        tag_lower = tag.lower()
        if tag_lower not in KDP_ALLOWED_TAGS:
            if tag_lower not in self._seen_disallowed:
                self._seen_disallowed.add(tag_lower)
                self.issues.append(
                    Issue(
                        code="HTML_DISALLOWED_TAG",
                        severity=Severity.ERROR,
                        message=f"Unsupported KDP HTML tag <{tag_lower}>.",
                        hint=f"Allowed tags: {', '.join(sorted(KDP_ALLOWED_TAGS))}.",
                    )
                )
        if attrs and tag_lower not in self._seen_attr_tags:
            self._seen_attr_tags.add(tag_lower)
            self.issues.append(
                Issue(
                    code="HTML_TAG_ATTRIBUTES",
                    severity=Severity.WARNING,
                    message=f"Attributes on <{tag_lower}> are stripped or ignored by KDP.",
                    hint="Remove inline styles, classes, or other attributes.",
                )
            )
        if tag_lower in BLOCK_BREAK_TAGS:
            self.has_block_breaks = True
            self.text_parts.append("\n")

        if tag_lower not in VOID_TAGS:
            self.stack.append(tag_lower)

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        tag_lower = tag.lower()
        if tag_lower not in KDP_ALLOWED_TAGS:
            if tag_lower not in self._seen_disallowed:
                self._seen_disallowed.add(tag_lower)
                self.issues.append(
                    Issue(
                        code="HTML_DISALLOWED_TAG",
                        severity=Severity.ERROR,
                        message=f"Unsupported KDP HTML tag <{tag_lower}/>.",
                        hint=f"Allowed tags: {', '.join(sorted(KDP_ALLOWED_TAGS))}.",
                    )
                )
        if tag_lower in BLOCK_BREAK_TAGS:
            self.has_block_breaks = True
            self.text_parts.append("\n")

    def handle_endtag(self, tag: str) -> None:
        tag_lower = tag.lower()
        if tag_lower in VOID_TAGS:
            return
        if tag_lower in BLOCK_BREAK_TAGS:
            self.text_parts.append("\n")

        if not self.stack:
            self.issues.append(
                Issue(
                    code="HTML_UNEXPECTED_CLOSING_TAG",
                    severity=Severity.ERROR,
                    message=f"Unexpected closing tag </{tag_lower}> with no matching opening tag.",
                    hint="Remove the extra closing tag or add the missing opening tag.",
                )
            )
            return

        if self.stack[-1] == tag_lower:
            self.stack.pop()
            return

        if tag_lower in self.stack:
            # Pop until we find the matching tag, reporting unclosed inner tags.
            while self.stack and self.stack[-1] != tag_lower:
                unclosed = self.stack.pop()
                self.issues.append(
                    Issue(
                        code="HTML_UNCLOSED_TAG",
                        severity=Severity.ERROR,
                        message=f"Unclosed <{unclosed}> tag before </{tag_lower}>.",
                        hint=f"Add </{unclosed}> in the proper nested order.",
                    )
                )
            if self.stack and self.stack[-1] == tag_lower:
                self.stack.pop()
        else:
            self.issues.append(
                Issue(
                    code="HTML_MISMATCHED_CLOSING_TAG",
                    severity=Severity.ERROR,
                    message=f"Closing tag </{tag_lower}> does not match open <{self.stack[-1]}>.",
                    hint="Fix tag nesting so every opening tag closes in reverse order.",
                )
            )

    def handle_data(self, data: str) -> None:
        self.text_parts.append(data)


def lint_html(raw_html: str) -> tuple[list[Issue], str, bool]:
    """Validate KDP HTML safety and return (issues, visible_text, has_block_breaks)."""
    parser = _KDPHTMLParser()
    parser.feed(raw_html)
    parser.close()

    for unclosed in reversed(parser.stack):
        parser.issues.append(
            Issue(
                code="HTML_UNCLOSED_TAG",
                severity=Severity.ERROR,
                message=f"Unclosed <{unclosed}> tag at end of blurb.",
                hint=f"Add </{unclosed}> before the end of your description.",
            )
        )

    visible_text = "".join(parser.text_parts)
    return parser.issues, visible_text, parser.has_block_breaks
