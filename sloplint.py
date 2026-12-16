#!/usr/bin/env python3
"""
RACHNAVA CREATION — Hallmark Sloplint Check
Anti-AI-slop design validation for templates and CSS.
Checks against Hallmark's Floor, Reflex, and Finish gates.

Usage: python sloplint.py [--fix] [path]
"""

import re
import sys
import argparse
from pathlib import Path
from typing import List, Tuple, Dict, Set
from dataclasses import dataclass
from enum import Enum

class Gate(Enum):
    FLOOR = "floor"       # Never ships - hard blockers
    REFLEX = "reflex"     # Default model falls into - warn
    FINISH = "finish"     # Craft detail - info

class Severity(Enum):
    ERROR = "ERROR"
    WARN = "WARN"
    INFO = "INFO"

@dataclass
class Violation:
    gate: Gate
    severity: Severity
    rule: str
    message: str
    file: str
    line: int
    context: str = ""

class Sloplint:
    def __init__(self, root: Path):
        self.root = root
        self.violations: List[Violation] = []
        self.files_checked = 0

    # ===== FLOOR GATES (Hard Blockers) =====
    def check_contrast(self, content: str, file: str, lines: List[str]):
        """Contrast: text must meet WCAG AA against background"""
        # This is a heuristic - real check needs browser rendering
        # Flag obvious low-contrast patterns
        for i, line in enumerate(lines, 1):
            stripped = line.strip()
            # Skip comments
            if stripped.startswith(('//', '/*', '#', '<!--', '{#')):
                continue
            # Allow rgba in background/overlay contexts (not text color)
            if 'background:' in line and 'rgba' in line and ('0.1' in line or '0.2' in line or '0.3' in line):
                continue
            if 'border-color:' in line and 'rgba' in line:
                continue
            # Check for very transparent text color
            if re.search(r'color:\s*rgba?\([^)]*0\.[0-3][^)]*\)', line, re.IGNORECASE):
                self.violations.append(Violation(
                    Gate.FLOOR, Severity.ERROR, "contrast",
                    f"Very transparent text color: {stripped}", file, i, stripped
                ))

    def check_focus_visible(self, content: str, file: str, lines: List[str]):
        """Focus: interactive elements must have visible focus styles"""
        if file.endswith('.css'):
            # Check for :focus-visible or :focus with outline
            has_focus_visible = re.search(r':focus-visible\s*\{', content)
            has_focus_outline = re.search(r':focus\s*\{[^}]*outline:', content)
            has_no_outline_reset = re.search(r':focus\s*\{[^}]*outline:\s*none', content)
            if has_no_outline_reset and not has_focus_visible:
                self.violations.append(Violation(
                    Gate.FLOOR, Severity.ERROR, "focus",
                    "Focus outline removed without :focus-visible alternative", file, 1
                ))

    def check_reduced_motion(self, content: str, file: str, lines: List[str]):
        """Reduced motion: @media (prefers-reduced-motion) must be respected"""
        if file.endswith('.css'):
            has_reduced_motion = '@media (prefers-reduced-motion: reduce)' in content
            has_animations = 'animation:' in content or 'transition:' in content
            if has_animations and not has_reduced_motion:
                self.violations.append(Violation(
                    Gate.FLOOR, Severity.ERROR, "reduced-motion",
                    "Animations/transitions present without prefers-reduced-motion handling", file, 1
                ))

    def check_invented_facts(self, content: str, file: str, lines: List[str]):
        """Invented facts: no fake stats, testimonials, or placeholder content"""
        for i, line in enumerate(lines, 1):
            stripped = line.strip()
            # Skip comments, template tags, and code blocks
            if stripped.startswith(('//', '/*', '#', '<!--', '{#', '{%')):
                continue
            
            # Allow form placeholders - they're UX, not fake content
            if 'placeholder=' in stripped and ('input' in stripped or 'textarea' in stripped or 'select' in stripped):
                continue
            
            # Allow CSS ::placeholder styling
            if '::placeholder' in stripped:
                continue
                
            fake_patterns = [
                (r'\b\d+%\s*(client retention|satisfaction|conversion|increase|growth)\b', 'Fake percentage statistic'),
                (r'\b(50\+|100\+|1000\+)\s*(projects|clients|customers|users)\b', 'Fake round-number claim'),
                (r'Lorem ipsum|placeholder|dummy|sample data|test content', 'Placeholder text'),
                (r'John Doe|Jane Smith|Client Name|Company Name', 'Fake testimonial names'),
                (r'★★★★★|5/5 stars|5 stars', 'Fake rating'),
            ]
            for pattern, msg in fake_patterns:
                if re.search(pattern, stripped, re.IGNORECASE):
                    # Allow specific measurable claims in portfolio context
                    if 'portfolio' in file.lower() and 'conversion' in stripped.lower():
                        continue
                    self.violations.append(Violation(
                        Gate.FLOOR, Severity.ERROR, "invented-facts",
                        f"{msg}: {stripped[:100]}", file, i, stripped
                    ))

    def check_broken_mobile(self, content: str, file: str, lines: List[str]):
        """Mobile: viewport meta, touch targets, no horizontal overflow"""
        if file.endswith('.html'):
            # Check if this is a base template or child template
            # Base template should have viewport; child templates extend it
            is_base = 'base.html' in file or 'base/' in file
            has_viewport = 'viewport' in content and 'width=device-width' in content
            has_extends = '{% extends' in content
            if is_base and not has_viewport:
                self.violations.append(Violation(
                    Gate.FLOOR, Severity.ERROR, "mobile",
                    "Missing viewport meta tag with width=device-width", file, 1
                ))
            elif not is_base and not has_extends and not has_viewport:
                # Standalone HTML without viewport
                self.violations.append(Violation(
                    Gate.FLOOR, Severity.ERROR, "mobile",
                    "Missing viewport meta tag with width=device-width", file, 1
                ))

    # ===== REFLEX GATES (Model Defaults - Warn) =====
    def check_eyebrow_spam(self, content: str, file: str, lines: List[str]):
        """Eyebrow above every heading: .section-eyebrow, .eyebrow, .category-label"""
        eyebrow_count = len(re.findall(r'class=["\'][^"\']*(?:eyebrow|category-label|section-label)[^"\']*["\']', content, re.IGNORECASE))
        heading_count = len(re.findall(r'<h[1-6][^>]*>', content))
        if heading_count > 0 and eyebrow_count / heading_count > 0.7:
            self.violations.append(Violation(
                Gate.REFLEX, Severity.WARN, "eyebrow-spam",
                f"Eyebrow labels on {eyebrow_count}/{heading_count} headings — remove decorative labels", file, 1
            ))

    def check_tracked_caps(self, content: str, file: str, lines: List[str]):
        """Tracked capital labels: TEXT-TRANSFORM: UPPERCASE with LETTER-SPACING > 0.05em on labels"""
        tracked_caps = re.findall(r'text-transform:\s*uppercase[^;]*letter-spacing:\s*([0-9.]+)em', content, re.IGNORECASE)
        for spacing in tracked_caps:
            if float(spacing) > 0.05:
                self.violations.append(Violation(
                    Gate.REFLEX, Severity.WARN, "tracked-caps",
                    f"Tracked uppercase label (letter-spacing: {spacing}em) — use sparingly", file, 1
                ))

    def check_single_colored_word(self, content: str, file: str, lines: List[str]):
        """One colored word in headline: <span class="highlight">word</span> in h1/h2"""
        for i, line in enumerate(lines, 1):
            # Check for highlight spans in headings
            if re.search(r'<h[12][^>]*>.*<span[^>]*class=["\'][^"\']*highlight[^"\']*["\'][^>]*>[^<]+</span>', line, re.IGNORECASE):
                # Count colored spans in heading
                colored = len(re.findall(r'<span[^>]*class=["\'][^"\']*highlight[^"\']*["\'][^>]*>', line, re.IGNORECASE))
                # Allow in CTA sections (intentional emphasis)
                if 'cta' in content.lower() or 'call' in content.lower():
                    continue
                if colored == 1:
                    self.violations.append(Violation(
                        Gate.REFLEX, Severity.WARN, "single-colored-word",
                        "Single colored word in headline — use meaningful emphasis instead", file, i, line.strip()
                    ))

    def check_empty_frames(self, content: str, file: str, lines: List[str]):
        """Empty frames: placeholder images, empty cards, skeleton loaders without content"""
        empty_patterns = [
            (r'class=["\'][^"\']*(?:placeholder|skeleton|empty-state)[^"\']*["\']', 'Placeholder/empty frame'),
            (r'<img[^>]*src=["\'][^"\']*(?:placeholder|blank|empty)[^"\']*["\']', 'Placeholder image'),
            (r'background:\s*linear-gradient[^;]*opacity:\s*0', 'Invisible gradient placeholder'),
        ]
        for pattern, msg in empty_patterns:
            for i, line in enumerate(lines, 1):
                if re.search(pattern, line, re.IGNORECASE):
                    self.violations.append(Violation(
                        Gate.REFLEX, Severity.WARN, "empty-frames",
                        f"{msg}: {line.strip()[:100]}", file, i, line.strip()
                    ))

    def check_hero_miss(self, content: str, file: str, lines: List[str]):
        """Hero misses its screen: hero height not 100vh, content below fold"""
        # Check if hero class exists and has viewport height
        # This is a template file - the actual CSS might be in a separate file
        # For now, check if hero section has min-height or height set
        if file.endswith('.html'):
            has_hero = 'class="hero"' in content or "class='hero'" in content
            if has_hero:
                # Check for inline style with vh
                inline_vh = re.search(r'class=["\']hero["\'][^>]*style=["\'][^"\']*(?:min-height|height):\s*[^"\']*vh', content)
                # Check for CSS class that might have it (we can't easily check external CSS)
                # For now, warn but don't error since CSS is separate
                if not inline_vh:
                    self.violations.append(Violation(
                        Gate.REFLEX, Severity.WARN, "hero-miss",
                        "Hero section - verify min-height: 100vh in CSS", file, 1
                    ))

    def check_email_signup_everywhere(self, content: str, file: str, lines: List[str]):
        """Email signup at end of every page"""
        signup_count = len(re.findall(r'(newsletter|subscribe|email signup|join our list)', content, re.IGNORECASE))
        if signup_count > 1:
            self.violations.append(Violation(
                Gate.REFLEX, Severity.WARN, "email-signup-spam",
                f"Email signup appears {signup_count} times — limit to one strategic location", file, 1
            ))

    def check_form_no_action(self, content: str, file: str, lines: List[str]):
        """Form says thanks without sending: form with no action or fake success"""
        forms = re.findall(r'<form[^>]*>.*?</form>', content, re.DOTALL | re.IGNORECASE)
        for form in forms:
            has_action = 'action=' in form
            has_method = 'method=' in form
            fake_success = 'thank you' in form.lower() or 'thanks!' in form.lower()
            if not has_action or not has_method:
                self.violations.append(Violation(
                    Gate.REFLEX, Severity.WARN, "form-no-action",
                    "Form missing action/method — won't actually submit", file, 1
                ))
            if fake_success and not has_action:
                self.violations.append(Violation(
                    Gate.REFLEX, Severity.WARN, "fake-form-success",
                    "Form shows success message but has no submit handler", file, 1
                ))

    # ===== FINISH GATES (Craft Detail - Info) =====
    def check_typography_scale(self, content: str, file: str, lines: List[str]):
        """Typography: fluid clamp() scale, not fixed breakpoints"""
        if file.endswith('.css'):
            fixed_sizes = re.findall(r'font-size:\s*(\d+)px', content)
            clamp_usage = content.count('clamp(')
            if len(fixed_sizes) > 5 and clamp_usage == 0:
                self.violations.append(Violation(
                    Gate.FINISH, Severity.INFO, "typography-scale",
                    "Many fixed font sizes — consider fluid clamp() scale", file, 1
                ))

    def check_color_tokens(self, content: str, file: str, lines: List[str]):
        """Colors: design tokens used, not raw hex"""
        if file.endswith('.css'):
            # Skip design-tokens.css since it DEFINES the tokens
            if 'design-tokens' in file:
                return
            raw_hex = len(re.findall(r'#[0-9a-fA-F]{6}(?!\w)', content))
            var_usage = content.count('var(--')
            if raw_hex > 10 and var_usage == 0:
                self.violations.append(Violation(
                    Gate.FINISH, Severity.INFO, "color-tokens",
                    f"{raw_hex} raw hex colors — use design tokens (var(--color-name))", file, 1
                ))

    def check_shadow_depth(self, content: str, file: str, lines: List[str]):
        """Shadows: layered system, not flat box-shadow"""
        if file.endswith('.css'):
            flat_shadows = re.findall(r'box-shadow:\s*0\s+\d+px\s+\d+px\s+[^;]+;', content)
            layered = any(',' in s and s.count('px') >= 6 for s in flat_shadows)
            if flat_shadows and not layered:
                self.violations.append(Violation(
                    Gate.FINISH, Severity.INFO, "shadow-depth",
                    "Flat box-shadows — consider layered shadow system", file, 1
                ))

    def check_semantic_html(self, content: str, file: str, lines: List[str]):
        """Semantic HTML: proper landmarks, heading hierarchy"""
        if file.endswith('.html'):
            # Check heading hierarchy
            headings = re.findall(r'<h([1-6])[^>]*>', content)
            if headings:
                levels = [int(h) for h in headings]
                for i in range(1, len(levels)):
                    if levels[i] > levels[i-1] + 1:
                        self.violations.append(Violation(
                            Gate.FINISH, Severity.INFO, "heading-hierarchy",
                            f"Heading jump: h{levels[i-1]} → h{levels[i]}", file, 1
                        ))

    def run_file(self, file: Path):
        """Run all checks on a single file"""
        self.files_checked += 1
        try:
            content = file.read_text(encoding='utf-8')
        except UnicodeDecodeError:
            return

        lines = content.split('\n')

        # Floor gates
        self.check_contrast(content, str(file), lines)
        self.check_focus_visible(content, str(file), lines)
        self.check_reduced_motion(content, str(file), lines)
        self.check_invented_facts(content, str(file), lines)
        self.check_broken_mobile(content, str(file), lines)

        # Reflex gates
        self.check_eyebrow_spam(content, str(file), lines)
        self.check_tracked_caps(content, str(file), lines)
        self.check_single_colored_word(content, str(file), lines)
        self.check_empty_frames(content, str(file), lines)
        self.check_hero_miss(content, str(file), lines)
        self.check_email_signup_everywhere(content, str(file), lines)
        self.check_form_no_action(content, str(file), lines)

        # Finish gates
        self.check_typography_scale(content, str(file), lines)
        self.check_color_tokens(content, str(file), lines)
        self.check_shadow_depth(content, str(file), lines)
        self.check_semantic_html(content, str(file), lines)

    def run(self, paths: List[Path]):
        """Run checks on all files"""
        for path in paths:
            if path.is_file():
                self.run_file(path)
            elif path.is_dir():
                for ext in ('*.html', '*.css', '*.js'):
                    for file in path.rglob(ext):
                        if 'venv' not in file.parts and '__pycache__' not in file.parts:
                            self.run_file(file)

    def report(self) -> int:
        """Print report and return exit code"""
        errors = [v for v in self.violations if v.severity == Severity.ERROR]
        warns = [v for v in self.violations if v.severity == Severity.WARN]
        infos = [v for v in self.violations if v.severity == Severity.INFO]

        print(f"\n{'='*60}")
        print(f"RACHNAVA CREATION — Hallmark Sloplint Report")
        print(f"{'='*60}")
        print(f"Files checked: {self.files_checked}")
        print(f"Violations: {len(errors)} errors, {len(warns)} warnings, {len(infos)} info")
        print(f"{'='*60}\n")

        for v in errors + warns + infos:
            icon = "✗" if v.severity == Severity.ERROR else "⚠" if v.severity == Severity.WARN else "ℹ"
            gate_label = f"[{v.gate.value.upper()}]"
            print(f"{icon} {gate_label} {v.severity.value}: {v.rule}")
            print(f"   {v.file}:{v.line}")
            print(f"   {v.message}")
            if v.context:
                print(f"   → {v.context[:120]}")
            print()

        if errors:
            print(f"❌ FLOOR gate failed — {len(errors)} hard blockers must be fixed before ship")
            return 1
        elif warns:
            print(f"⚠️  REFLEX gates triggered — {len(warns)} warnings to review")
            return 0
        else:
            print(f"✅ All gates passed — ready for review")
            return 0

def main():
    parser = argparse.ArgumentParser(description='Hallmark Sloplint — Anti-AI-slop design check')
    parser.add_argument('paths', nargs='*', default=['.'], help='Paths to check (default: current dir)')
    parser.add_argument('--fix', action='store_true', help='Attempt auto-fix (not implemented)')
    args = parser.parse_args()

    root = Path.cwd()
    paths = [root / p for p in args.paths]

    linter = Sloplint(root)
    linter.run(paths)
    return linter.report()

if __name__ == '__main__':
    sys.exit(main())