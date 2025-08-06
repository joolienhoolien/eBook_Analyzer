import sys

# import pyparsing - available if you need it!
# import lark - available if you need it!


def match_pattern(input_line, pattern):
    input_line = input_line.rstrip('\n')
    if len(pattern) == 1:
        return pattern in input_line

    #Iterate pattern and perform functions based on the char found
    i, j, k, m = 0, 0, 0, -1
    start_anchor = False
    last_char = ""
    while i < len(pattern):
        #End of line anchor
        if j == len(input_line):
            if i == len(pattern) - 1 and pattern[i] == r"$":
                return True
            elif i == len(pattern) - 1 and pattern[i] == r"+":
                return True
            elif i == len(pattern) - 1 and pattern[i] == r"?":
                return True
            elif i == len(pattern) - 2 and pattern[i+1] == r"?":
                return True
            elif i < len(pattern) - 1 and (pattern[i] == r"?"  or pattern[i] == r"+") and m != -1:
                print(f".+ or .? pattern found")
                print(f"i: {i}, j: {j}, k: {k}, m: {m}")
                i += 1
                j = m
                continue
            return False

        #Checked every character in input and did not find the pattern...
        if j > len(input_line):
            return False

        #Start of line anchor
        if not start_anchor and pattern[0] == r"^":
            start_anchor = True
            i += 1
        if start_anchor and i == 0:
            return False

        #Character class
        elif pattern[i] == "\\":
            i += 1
            if pattern[i] == "d":
                if match_digit(input_line[j]):
                    i += 1
                    j += 1
                else:
                    i = 0
                    k += 1
                    j = k
            elif pattern[i] == "w":
                if match_alphanumeric(input_line[j]):
                    i += 1
                    j += 1
                else:
                    i = 0
                    k += 1
                    j = k

        #Character group
        elif pattern[i] == "[":
            i += 1
            #Generate match_string
            match_string = ""
            while i < len(pattern):
                if pattern[i] != "]":
                    match_string = match_string + pattern[i]
                    i += 1
                else:
                    break

            if match_string[0] == r"^":
                if not match_negative_char_group(input_line[j:], match_string[1:]): return False
                else: return True
            else:
                if not match_positive_char_group(input_line[j:], match_string): return False
                else: return True

        #Match literal
        else:
            #print(f"pattern[{i}]:{pattern[i]}")
            if pattern[i] == r"+" and len(last_char) > 0:
                #print("matched...")
                if i <= len(pattern) - 2:
                    #print("next in pattern is + or ? and 3 from end...")
                    if pattern[i+1] == input_line[j]:
                        #print("setting m...")
                        m = j
                if match_literal(input_line[j], last_char):
                    j += 1
                else:
                    i += 1
                    last_char = "+"
            elif match_literal(input_line[j], pattern[i]):
                last_char = pattern[i]
                i += 1
                j += 1
            elif last_char == "+":
                j -= 1
            elif pattern[i] == r"?":
                i += 1
            elif pattern[i+1] == r"?":
                i += 2
            else:
                i = 0
                k += 1
                j = k
    return True

def parse_alternations(pattern):
    if len(pattern) < 5: #need (_|_) 5 chars to create any alternations
        return [pattern]
    alternations = []
    alternation = ""

    #Everything before (
    i = 0
    while i < len(pattern):
        if pattern[i] != r"(":
            alternation+= pattern[i]
            i += 1
        else:
            i += 1
            break
    print(f"1...{alternation}")
    #Everything within () inclusive () ex: "(cat|dog|bird)" -> "cat|dog|bird"
    within_parens = ""
    while i < len(pattern):
        if pattern[i] != r")":
            within_parens += pattern[i]
            i += 1
        else:
            i += 1
            break
    print(f"2...{within_parens}")

    #Split up "or" alternations
    if len(within_parens) > 0:
        for variation in within_parens.split("|"):
            variation = alternation + variation
            alternations.append(variation)
    else:
        alternations.append(alternation)
    print(f"3...{alternations}")

    #Get everything after variations
    next_alternations = parse_alternations(pattern[i:])

    #Compile every combination
    results = []
    for alternation in alternations:
        if next_alternations:
            for next_alternation in next_alternations:
                results.append(alternation + next_alternation)
        else:
            results.append(alternation)

    return results




def match_literal(input_line, pattern):
    #print(f"match_literal({input_line}, {pattern})")
    return True if input_line == pattern or pattern == r"." else False

def match_digit(input_line):
    return input_line.isdigit()

def match_alphanumeric(input_line):
    return input_line.isalnum() or input_line == "_"

def match_positive_char_group(input_line, match_string):
    print(f"match_positive_char_group... input_line: {input_line} | pattern: {match_string}")
    for char in match_string:
        if char in input_line:
            return True
    return False

def match_negative_char_group(input_line, match_string):
    print(f"match_negative_char_group... input_line: {input_line} | pattern: {match_string}")
    for char in match_string:
        if char not in input_line:
            return True
    return False


#py app/main.py -E "\d"
def main():
    pattern = sys.argv[2]
    input_line = sys.stdin.read()

    if sys.argv[1] != "-E":
        print("Expected first argument to be '-E'")
        exit(1)

    alternations = parse_alternations(pattern)
    print(f"Alternations: {alternations}")
    for alternation in alternations:
        if match_pattern(input_line, alternation):
            print("SUCCESS!", file=sys.stderr)
            exit(0)
        else:
            print(f"~~~~~~~~did not find match for {alternation}")
    print("FAILURE!", file=sys.stderr)
    exit(1)


if __name__ == "__main__":
    main()
