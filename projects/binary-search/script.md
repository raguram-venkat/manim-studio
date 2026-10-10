# Script

## Audience and goal
Someone who knows arrays but has never seen binary search. By the end they can trace it by hand and know why it is O(log n).

## Length
About 40 seconds.

## Story
- Title: Binary Search. Pose the question: find 72 in a sorted array of 11 numbers.
- Show the array 2 5 8 12 16 23 38 45 56 72 91 with indices, a low pointer at 0 and a high pointer at 10.
- Trace it: mid=5 (23 < 72, discard left half), mid=8 (56 < 72, discard left), mid=9 (found 72). Grey out the discarded part each step.
- Show the Python code and highlight the line that runs at each step. End with "each step halves the range: O(log n)".

## Must include
- The exact array above and target 72.
- Code: the standard while low <= high loop.

## Avoid
- LaTeX. Keep text short.
