"""Build the static Pages directory from a TeX note and its compiled PDF."""

import argparse
from collections.abc import Iterator
from dataclasses import dataclass
from hashlib import sha256
from html import escape
from io import BytesIO
import json
from pathlib import Path, PurePosixPath
import re
from shutil import copyfile
from string import Template
import tarfile
from urllib.request import urlopen


PAGES_DIR = Path(__file__).resolve().parent
KATEX_URL = "https://github.com/KaTeX/KaTeX/releases/download/v0.19.1/katex.tar.gz"
KATEX_SHA256 = "751e29ffb0c5bc184f08692a0aa905ff86a59ced07f635a27e72a7b7bc53036c"
KATEX_LICENSE_URL = "https://raw.githubusercontent.com/KaTeX/KaTeX/v0.19.1/LICENSE"

CONTROL_WORD = re.compile(r"\\[A-Za-z@]+")
CONTROL = rf"{CONTROL_WORD.pattern}|\\[^\n]"
COMMENTS = re.compile(rf"(?P<word>{CONTROL_WORD.pattern})?%[^\n]*(?:\n[ \t]*|$)|{CONTROL}")
GROUP_TOKENS = re.compile(rf"{CONTROL}|[{{}}\[\]]")
CONTENT_TOKENS = re.compile(rf"{CONTROL}|\$\$?|[~{{}}]")
PARAGRAPH_BREAK = re.compile(r"\n[ \t]*\n+")
SPACE = re.compile(r"[ \t\r\n]+")
DELIMITERS = {"$": "$", "$$": "$$", r"\(": r"\)", r"\[": r"\]"}
DISPLAY_ENVIRONMENTS = {"align", "alignat", "equation", "gather", "multline"}
TEXT_ESCAPES = {f"\\{character}": character for character in "&%#$_{}"}
TEXT_ESCAPES.update({"~": "\u00a0", r"\ ": " "})
TEXT_GROUPS = {r"\emph", r"\textbf", r"\textit", r"\textmd", r"\textnormal"}
FONT_DECLARATIONS = {r"\large", r"\Large", r"\LARGE", r"\small", r"\normalsize"}


@dataclass(frozen=True)
class Math:
    tex: str
    original: str
    display: bool


def skip_space(source: str, position: int) -> int:
    space = SPACE.match(source, position)
    return space.end() if space else position


def argument_at(source: str, start: int, opening: str = "{") -> tuple[str, int] | None:
    """Read a balanced argument, returning its contents and the next position."""
    start = skip_space(source, start)
    if source[start : start + 1] != opening:
        return None

    depth = 0
    for token in GROUP_TOKENS.finditer(source, start + 1):
        if token[0] == "{":
            depth += 1
        elif token[0] == "}":
            if depth == 0 and opening == "{":
                return source[start + 1 : token.start()], token.end()
            depth -= 1
        elif token[0] == "]" and opening == "[" and depth == 0:
            return source[start + 1 : token.start()], token.end()
    raise ValueError(f"Unclosed TeX argument at character {start + 1}")


def environment_end(source: str, start: int, name: str) -> tuple[int, int] | None:
    for token in GROUP_TOKENS.finditer(source, start):
        if token[0] == r"\end":
            argument = argument_at(source, token.end())
            if argument is not None and argument[0].strip() == name:
                return token.start(), argument[1]
    return None


def read_note(source: str) -> tuple[str, str, dict[str, str]]:
    def without_comment(token: re.Match[str]) -> str:
        if token["word"]:
            return token["word"] + " "
        return "" if token[0].startswith("%") else token[0]

    source = COMMENTS.sub(without_comment, source)
    title = ""
    abstract = None
    macros = {}
    environments = []
    depth = 0
    consumed = 0
    for token in GROUP_TOKENS.finditer(source):
        if token.start() < consumed:
            continue
        command = token[0]
        if command == "{":
            depth += 1
        elif command == "}":
            depth -= 1
        if depth or command in ("{", "}"):
            continue

        position = token.end()
        if command in (r"\begin", r"\end"):
            argument = argument_at(source, position)
            if argument is None:
                continue
            name, consumed = argument
            name = name.strip()
            if command == r"\end":
                if environments and environments[-1] == name:
                    environments.pop()
                if name == "document":
                    break
            elif name == "abstract" and environments in ([], ["document"]):
                closing = environment_end(source, consumed, name)
                if closing is None:
                    raise ValueError("Missing \\end{abstract}")
                if abstract is None:
                    abstract = source[consumed : closing[0]]
                consumed = closing[1]
            else:
                environments.append(name)
        elif command == r"\title" and environments in ([], ["document"]):
            argument = argument_at(source, position)
            if argument is not None:
                title, consumed = argument
        elif command == r"\usepackage" and not environments:
            options = argument_at(source, position, "[")
            packages = argument_at(source, options[1] if options else position)
            if packages is not None:
                names, consumed = packages
                if any(name.strip() == "physics" for name in names.split(",")):
                    macros[r"\braket"] = r"\left\langle #1\middle|#2\right\rangle"
        elif command == r"\newcommand" and not environments:
            position = skip_space(source, position)
            if source[position : position + 1] == "*":
                position += 1
            name = argument_at(source, position)
            if name is None:
                word = CONTROL_WORD.match(source, skip_space(source, position))
                if word:
                    name = word[0], word.end()
            if name is None or not CONTROL_WORD.fullmatch(name[0].strip()):
                continue
            arity = argument_at(source, name[1], "[")
            if arity is not None and arity[0].strip() != "0":
                continue
            body = argument_at(source, arity[1] if arity else name[1])
            if body is not None:
                macros[name[0].strip()], consumed = body
    return title, abstract or "", macros


def math_at(source: str, token: re.Match[str]) -> tuple[Math, int] | None:
    opening = token[0]
    if opening in DELIMITERS:
        for closing in CONTENT_TOKENS.finditer(source, token.end()):
            if closing[0] == DELIMITERS[opening]:
                tex = source[token.end() : closing.start()]
                original = source[token.start() : closing.end()]
                return Math(tex, original, opening in ("$$", r"\[")), closing.end()
    elif opening == r"\begin":
        argument = argument_at(source, token.end())
        if argument and argument[0].strip().removesuffix("*") in DISPLAY_ENVIRONMENTS:
            closing = environment_end(source, argument[1], argument[0].strip())
            if closing:
                tex = source[token.start() : closing[1]]
                return Math(tex, tex, True), closing[1]
    return None


def content_parts(source: str, *, tab_title: bool = False) -> Iterator[str | Math | None]:
    """Yield prose, math, and explicit line breaks from the displayed TeX fields."""
    position = 0
    for token in CONTENT_TOKENS.finditer(source):
        if token.start() < position:
            continue
        if token.start() > position:
            yield source[position : token.start()]
        command = token[0]
        position = token.end()

        math = math_at(source, token)
        if math is not None:
            formula, position = math
            yield formula
        elif command == r"\texorpdfstring":
            tex = argument_at(source, position)
            plain = argument_at(source, tex[1]) if tex else None
            if tex and plain:
                yield from content_parts(plain[0] if tab_title else tex[0], tab_title=tab_title)
                position = plain[1]
            else:
                yield command
        elif command == r"\\":
            yield None
        elif command == "{":
            group, position = argument_at(source, token.start())
            yield from content_parts(group, tab_title=tab_title)
        elif command in TEXT_GROUPS:
            group = argument_at(source, position)
            if group is not None:
                yield from content_parts(group[0], tab_title=tab_title)
                position = group[1]
            else:
                yield command
        elif command in TEXT_ESCAPES:
            yield TEXT_ESCAPES[command]
        elif command in FONT_DECLARATIONS:
            continue
        else:
            # Preserve unsupported commands with their arguments as TeX text.
            if CONTROL_WORD.fullmatch(command):
                options = argument_at(source, position, "[")
                group = argument_at(source, options[1] if options else position)
                if group:
                    position = group[1]
            yield source[token.start() : position]
    if position < len(source):
        yield source[position:]


def math_html(formula: Math, *, display: bool) -> str:
    attributes = f'data-note-math="{escape(formula.tex)}"'
    original = escape(formula.original)
    if display:
        return f'<div class="note-display-math note-math-source" {attributes}>{original}</div>'
    return f'<span class="note-math-source" {attributes}>{original}</span>'


def inline_html(part: str | Math | None) -> str:
    if part is None:
        return "<br>"
    if isinstance(part, Math):
        return math_html(part, display=False)
    return escape(SPACE.sub(" ", part))


def abstract_html(parts: list[str | Math | None]) -> str:
    blocks = []
    paragraph = []

    def finish_paragraph():
        contents = "".join(paragraph).strip()
        if contents:
            blocks.append(f"<p>{contents}</p>")
        paragraph.clear()

    for part in parts:
        if isinstance(part, Math) and part.display:
            finish_paragraph()
            blocks.append(math_html(part, display=True))
        elif isinstance(part, str):
            for i, line in enumerate(PARAGRAPH_BREAK.split(part)):
                if i:
                    finish_paragraph()
                paragraph.append(inline_html(line))
        else:
            paragraph.append(inline_html(part))
    finish_paragraph()
    if not blocks:
        return ""
    body = "\n        ".join(blocks)
    return f"""      <section class="note-abstract" aria-labelledby="abstract-title">
        <h2 id="abstract-title">概要</h2>
        {body}
      </section>"""


def used_macros(macros: dict[str, str], formulas: list[Math]) -> dict[str, str]:
    selected = {}
    pending = [formula.tex for formula in formulas]
    while pending:
        for token in CONTENT_TOKENS.findall(pending.pop()):
            if token in macros and token not in selected:
                selected[token] = macros[token]
                pending.append(macros[token])
    return selected


def copy_katex(output: Path):
    with urlopen(KATEX_URL, timeout=30) as response:
        data = response.read()
    if sha256(data).hexdigest() != KATEX_SHA256:
        raise ValueError("KaTeX archive checksum mismatch")

    assets = {"katex.min.css", "katex.min.js", "LICENSE"}
    copied = set()
    with tarfile.open(fileobj=BytesIO(data), mode="r:gz") as archive:
        for member in archive:
            name = PurePosixPath(member.name)
            if not member.isfile() or name.parts[0] != "katex":
                continue
            relative = name.relative_to("katex")
            is_font = (
                len(relative.parts) == 2
                and relative.parts[0] == "fonts"
                and relative.suffix in {".woff2", ".woff", ".ttf"}
            )
            if str(relative) not in assets and not is_font:
                continue
            destination = output / "katex" / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            with archive.extractfile(member) as contents:
                destination.write_bytes(contents.read())
            copied.add(str(relative))
    if not {"katex.min.css", "katex.min.js"} <= copied or not any(
        name.startswith("fonts/") for name in copied
    ):
        raise ValueError("The KaTeX archive is missing the styles, script, or fonts")
    if "LICENSE" not in copied:
        with urlopen(KATEX_LICENSE_URL, timeout=30) as response:
            (output / "katex" / "LICENSE").write_bytes(response.read())


def build_pages(tex: Path, pdf: Path, output: Path):
    if not pdf.is_file():
        raise ValueError(f"Compiled PDF not found: {pdf}")
    title, abstract, macros = read_note(tex.read_text(encoding="utf-8-sig"))
    title = title.strip() or "LaTeX Note"
    heading_parts = list(content_parts(title))
    summary_parts = list(content_parts(abstract))
    tab_text = "".join(
        part.tex if isinstance(part, Math) else part or " "
        for part in content_parts(title, tab_title=True)
    )
    tab_title = SPACE.sub(" ", tab_text).strip() or "LaTeX Note"
    heading = "".join(inline_html(part) for part in heading_parts).strip()
    abstract_section = abstract_html(summary_parts)
    formulas = [part for part in heading_parts + summary_parts if isinstance(part, Math)]
    math_assets = ""
    if formulas:
        copy_katex(output)
        copyfile(PAGES_DIR / "math.js", output / "math.js")
        macros_json = json.dumps(used_macros(macros, formulas), ensure_ascii=False).replace(
            "<", r"\u003c"
        )
        math_assets = f"""  <link rel="stylesheet" href="./katex/katex.min.css">
  <script id="note-macros" type="application/json">{macros_json}</script>
  <script defer src="./katex/katex.min.js"></script>
  <script defer src="./math.js"></script>"""

    html = Template((PAGES_DIR / "index.html").read_text(encoding="utf-8")).substitute(
        page_title=escape(tab_title),
        heading=heading or "LaTeX Note",
        abstract=abstract_section,
        math_assets=math_assets,
    )
    output.mkdir(parents=True, exist_ok=True)
    copyfile(pdf, output / "main.pdf")
    copyfile(PAGES_DIR / "style.css", output / "style.css")
    (output / "index.html").write_text(html, encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tex", required=True, type=Path)
    parser.add_argument("--pdf", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    try:
        build_pages(args.tex, args.pdf, args.out)
    except (OSError, ValueError, tarfile.TarError) as error:
        parser.exit(1, f"Pages build failed: {error}\n")


if __name__ == "__main__":
    main()
