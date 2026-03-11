#!/usr/bin/env python3
"""baseconv - Convert numbers between bases (2-36). Zero deps."""
import sys

def convert(value, from_base=10, to_base=10):
    n = int(str(value), from_base)
    if to_base == 10: return str(n)
    if to_base == 16: return hex(n)
    if to_base == 8: return oct(n)
    if to_base == 2: return bin(n)
    digits = "0123456789abcdefghijklmnopqrstuvwxyz"
    if n == 0: return "0"
    result, neg = [], n < 0
    n = abs(n)
    while n:
        result.append(digits[n % to_base])
        n //= to_base
    if neg: result.append("-")
    return "".join(reversed(result))

def main():
    if len(sys.argv) < 2:
        print("Usage: baseconv.py <number> [--from N] [--to N]"); sys.exit(1)
    val, fb, tb = sys.argv[1], 10, 10
    args = sys.argv[2:]
    i = 0
    while i < len(args):
        if args[i] == "--from": fb = int(args[i+1]); i += 2
        elif args[i] == "--to": tb = int(args[i+1]); i += 2
        else: i += 1
    if val.startswith("0x"): val, fb = val[2:], 16
    elif val.startswith("0b"): val, fb = val[2:], 2
    elif val.startswith("0o"): val, fb = val[2:], 8
    result = convert(val, fb, tb)
    print(result)

if __name__ == "__main__":
    main()
