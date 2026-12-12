"""Static checks on a generated scene file, run before any rendering.

Catches the failures LLMs make most often with Manim Community:
ManimGL / pre-0.18 names, names that don't exist in the installed manim,
missing class, LaTeX use when the storyboard disallows it.
"""

from __future__ import annotations

import ast
import builtins
import difflib
from pathlib import Path

# Old or ManimGL names -> what to use instead in Manim Community
RENAMED = {
    "ShowCreation": "Create",
    "TextMobject": "Text (or Tex if you need LaTeX)",
    "TexMobject": "MathTex",
    "GraphScene": "Axes inside a normal Scene",
    "NumberLineScene": "NumberLine inside a normal Scene",
    "ShowCreationThenDestruction": "ShowPassingFlash",
    "ShowCreationThenFadeOut": "Create then FadeOut",
    "ApplyMethod": "mob.animate.<method>(...)",
    "CONFIG": "__init__ arguments (CONFIG dicts are ManimGL style)",
    "InteractiveScene": "Scene",
    "OldTex": "MathTex",
    "OldTexText": "Tex",
}
LATEX_CLASSES = {"MathTex", "Tex", "SingleStringMathTex", "DecimalMatrix", "IntegerMatrix", "Matrix", "BulletedList", "Title"}


def _manim_names() -> set[str]:
    import manim

    return set(dir(manim))


def _studio_names() -> set[str]:
    import studio.lib as lib

    return set(getattr(lib, "__all__", dir(lib)))


def lint_scene(path: str | Path, class_name: str, latex_allowed: bool) -> list[str]:
    path = Path(path)
    if not path.exists():
        return [f"{path} does not exist; write the scene file first"]
    src = path.read_text(encoding="utf-8")
    try:
        tree = ast.parse(src)
    except SyntaxError as e:
        return [f"{path.name}:{e.lineno}: SyntaxError: {e.msg}"]

    errors: list[str] = []
    manim_names = _manim_names()
    studio_names = _studio_names()
    defined: set[str] = set(dir(builtins))
    star_from_manim = star_from_studio = False

    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom):
            mod = node.module or ""
            if mod.startswith("manimlib"):
                errors.append(f"{path.name}:{node.lineno}: 'manimlib' is ManimGL; use 'from manim import *'")
            for a in node.names:
                if a.name == "*":
                    star_from_manim |= mod == "manim"
                    star_from_studio |= mod in ("studio.lib", "studio")
                else:
                    defined.add(a.asname or a.name)
        elif isinstance(node, ast.Import):
            for a in node.names:
                if a.name.startswith("manimlib"):
                    errors.append(f"{path.name}:{node.lineno}: 'manimlib' is ManimGL; use 'from manim import *'")
                defined.add((a.asname or a.name).split(".")[0])
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            defined.add(node.name)
        elif isinstance(node, (ast.Assign, ast.AnnAssign, ast.AugAssign, ast.For, ast.comprehension, ast.With, ast.NamedExpr)):
            targets = []
            if isinstance(node, ast.Assign):
                targets = node.targets
            elif isinstance(node, (ast.AnnAssign, ast.AugAssign, ast.NamedExpr)):
                targets = [node.target]
            elif isinstance(node, (ast.For, ast.comprehension)):
                targets = [node.target]
            elif isinstance(node, ast.With):
                targets = [i.optional_vars for i in node.items if i.optional_vars is not None]
            for t in targets:
                for n in ast.walk(t):
                    if isinstance(n, ast.Name):
                        defined.add(n.id)
        elif isinstance(node, ast.arguments):
            for a in node.args + node.kwonlyargs + node.posonlyargs:
                defined.add(a.arg)
            if node.vararg:
                defined.add(node.vararg.arg)
            if node.kwarg:
                defined.add(node.kwarg.arg)
        elif isinstance(node, ast.ExceptHandler) and node.name:
            defined.add(node.name)

    if not star_from_manim:
        errors.append(f"{path.name}: add 'from manim import *' at the top")
    if not star_from_studio:
        errors.append(f"{path.name}: add 'from studio.lib import *' (theme, captions, ArrayRow, tag(), ...)")

    available = defined | (manim_names if star_from_manim else set()) | (studio_names if star_from_studio else set())
    reported: set[str] = set()
    found_class = False
    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef) and node.name == class_name:
            found_class = True
        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load):
            name = node.id
            if name in reported:
                continue
            if name in RENAMED:
                errors.append(f"{path.name}:{node.lineno}: '{name}' is old/ManimGL API; use {RENAMED[name]}")
                reported.add(name)
            elif name in LATEX_CLASSES and not latex_allowed:
                errors.append(f"{path.name}:{node.lineno}: '{name}' needs LaTeX but format.latex is false; use Text / MarkupText")
                reported.add(name)
            elif name not in available:
                close = difflib.get_close_matches(name, manim_names | studio_names, n=3)
                hint = f" (did you mean {', '.join(close)}?)" if close else ""
                errors.append(f"{path.name}:{node.lineno}: name '{name}' is not defined in manim, studio.lib or this file{hint}")
                reported.add(name)
        if isinstance(node, ast.Attribute) and node.attr == "get_graph":
            errors.append(f"{path.name}:{node.lineno}: '.get_graph' is GraphScene API; use axes.plot(...)")

    if not found_class:
        errors.append(f"{path.name}: class '{class_name}' (from the storyboard) is not defined")
    return errors
