#!/usr/bin/env python3
"""baseconv - Universal base/radix converter.

Convert numbers between any bases (2-62). Supports binary, octal, decimal, hex,
base32, base36, base58 (Bitcoin), base62, and arbitrary bases up to 62.

Usage:
    baseconv <number> [--from BASE] [--to BASE]
    baseconv <number> --all
    baseconv <number> --explain

Examples:
    baseconv 255 --to 16          # decimal to hex: FF
    baseconv 0xFF --to 2          # hex to binary: 11111111
    baseconv 0b11111111 --to 10   # binary to decimal: 255
    baseconv 0o377 --to 16        # octal to hex: FF
    baseconv 255 --all            # show in all common bases
    baseconv "Hello" --bytes      # show byte values of string
"""
import argparse
import sys
import string

DIGITS = string.digits + string.ascii_lowercase + string.ascii_uppercase  # 0-9a-zA-Z = 62

BASE_NAMES = {
    2: "bin", 8: "oct", 10: "dec", 16: "hex",
    32: "base32", 36: "base36", 58: "base58", 62: "base62",
}

# Bitcoin base58 alphabet (no 0OIl)
BASE58_ALPHA = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"


def detect_base(s: str) -> tuple[int, str]:
    """Auto-detect base from prefix. Returns (base, clean_string)."""
    s = s.strip()
    if s.startswith(("0x", "0X")):
        return 16, s[2:]
    if s.startswith(("0b", "0B")):
        return 2, s[2:]
    if s.startswith(("0o", "0O")):
        return 8, s[2:]
    return 10, s


def to_int(s: str, base: int) -> int:
    """Convert string in given base to integer."""
    if base <= 36:
        return int(s, base)
    # For bases > 36, use our extended alphabet
    s = s.strip()
    result = 0
    for ch in s:
        idx = DIGITS.index(ch)
        if idx >= base:
            raise ValueError(f"Digit '{ch}' invalid for base {base}")
        result = result * base + idx
    return result


def from_int(n: int, base: int) -> str:
    """Convert integer to string in given base."""
    if n == 0:
        return "0"
    negative = n < 0
    n = abs(n)
    chars = []
    while n:
        chars.append(DIGITS[n % base])
        n //= base
    if negative:
        chars.append("-")
    return "".join(reversed(chars))


def from_int_base58(n: int) -> str:
    """Convert integer to base58 (Bitcoin alphabet)."""
    if n == 0:
        return BASE58_ALPHA[0]
    chars = []
    while n:
        chars.append(BASE58_ALPHA[n % 58])
        n //= 58
    return "".join(reversed(chars))


def to_int_base58(s: str) -> int:
    """Convert base58 string to integer."""
    result = 0
    for ch in s:
        idx = BASE58_ALPHA.index(ch)
        result = result * 58 + idx
    return result


def format_grouped(s: str, group: int, sep: str = " ") -> str:
    """Group digits for readability."""
    if len(s) <= group:
        return s
    neg = s.startswith("-")
    if neg:
        s = s[1:]
    # Right-align groups
    padded = s.zfill((len(s) + group - 1) // group * group)
    grouped = sep.join(padded[i:i+group] for i in range(0, len(padded), group))
    return f"-{grouped}" if neg else grouped


def show_all(n: int):
    """Show number in all common bases."""
    bases = [2, 8, 10, 16, 32, 36, 58, 62]
    max_label = max(len(BASE_NAMES.get(b, f"base{b}")) for b in bases)
    for b in bases:
        label = BASE_NAMES.get(b, f"base{b}")
        if b == 58:
            val = from_int_base58(n)
        else:
            val = from_int(n, b)
        # Add grouping for readability
        if b == 2:
            val = format_grouped(val, 4)
        elif b == 16:
            val = format_grouped(val, 4).upper()
        elif b == 8:
            val = format_grouped(val, 3)
        print(f"  {label:>{max_label}}: {val}")


def explain(n: int, from_base: int, to_base: int):
    """Show step-by-step conversion."""
    from_str = from_int(n, from_base)
    to_str = from_int(n, to_base)
    print(f"Converting {from_str} (base {from_base}) → base {to_base}")
    print(f"  Step 1: Parse '{from_str}' in base {from_base}")
    if from_base != 10:
        parts = []
        for i, ch in enumerate(from_str):
            power = len(from_str) - 1 - i
            digit_val = DIGITS.index(ch)
            parts.append(f"{digit_val}×{from_base}^{power}")
        print(f"          = {' + '.join(parts)}")
    print(f"          = {n} (decimal)")
    if to_base != 10:
        print(f"  Step 2: Convert {n} to base {to_base}")
        temp = n
        steps = []
        while temp:
            steps.append((temp, temp % to_base, DIGITS[temp % to_base]))
            temp //= to_base
        for t, rem, ch in steps:
            print(f"          {t} ÷ {to_base} = {t // to_base} remainder {rem} ('{ch}')")
    print(f"  Result: {to_str}")


def bytes_mode(s: str):
    """Show byte values of a string."""
    print(f"  String: {s}")
    print(f"  Length: {len(s)} chars, {len(s.encode('utf-8'))} bytes (UTF-8)")
    print()
    for i, ch in enumerate(s):
        b = ord(ch)
        print(f"  [{i:3d}] '{ch}' = dec:{b:>3d}  hex:{b:02X}  bin:{b:08b}  oct:{b:03o}")


def main():
    parser = argparse.ArgumentParser(description="Universal base/radix converter")
    parser.add_argument("number", help="Number to convert (auto-detects 0x/0b/0o prefixes)")
    parser.add_argument("--from", dest="from_base", type=int, help="Source base (2-62, default: auto-detect)")
    parser.add_argument("--to", dest="to_base", type=int, help="Target base (2-62)")
    parser.add_argument("--all", action="store_true", help="Show in all common bases")
    parser.add_argument("--explain", action="store_true", help="Show step-by-step conversion")
    parser.add_argument("--bytes", action="store_true", help="Show byte values of input string")
    parser.add_argument("--group", action="store_true", help="Group digits for readability")
    args = parser.parse_args()

    if args.bytes:
        bytes_mode(args.number)
        return

    # Parse input
    if args.from_base:
        from_base = args.from_base
        clean = args.number
    else:
        from_base, clean = detect_base(args.number)

    try:
        n = to_int(clean, from_base)
    except (ValueError, IndexError) as e:
        print(f"Error: Cannot parse '{args.number}' as base {from_base}: {e}", file=sys.stderr)
        sys.exit(1)

    if args.explain and args.to_base:
        explain(n, from_base, args.to_base)
        return

    if args.all:
        print(f"  input: {args.number} (base {from_base}, decimal: {n})")
        show_all(n)
        return

    if not args.to_base:
        # Default: show all
        print(f"  input: {args.number} (base {from_base}, decimal: {n})")
        show_all(n)
        return

    to_base = args.to_base
    if to_base == 58:
        result = from_int_base58(n)
    else:
        result = from_int(n, to_base)

    if args.group:
        if to_base == 2:
            result = format_grouped(result, 4)
        elif to_base == 16:
            result = format_grouped(result, 4)
        elif to_base == 8:
            result = format_grouped(result, 3)
    print(result)


if __name__ == "__main__":
    main()
