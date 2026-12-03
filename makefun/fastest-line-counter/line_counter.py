import sys
from collections import Counter

def solve():
    lines = []
    for line in sys.stdin:
        lines.append(line.strip())

    total_lines = len(lines)
    distinct_lines = len(set(lines))

    if not lines:
        print(f"0\n0\n\n0")
        return

    line_counts = Counter(lines)
    most_repeated_line, count = line_counts.most_common(1)[0]

    # Handle ties for most repeated line by choosing the smallest in byte order
    max_count = count
    tied_lines = [line for line, c in line_counts.items() if c == max_count]
    tied_lines.sort()
    most_repeated_line = tied_lines[0]

    print(f"{total_lines}\n{distinct_lines}\n{most_repeated_line}\n{max_count}")

if __name__ == "__main__":
    solve()
