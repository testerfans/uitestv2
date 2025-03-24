import re

def extract_prefix_and_bracket_values(text: str):
    # Define the pattern
    pattern = r"([\w\u4e00-\u9fa5-]+)(\[[^\]]*\])*(\[[^\]]*\])?"
    
    # Match the pattern
    if re.match(pattern, text):
        matches = re.findall(pattern, text)
        for match in matches:
            prefix = match[0]  # The prefix before the brackets (e.g., "表头-商品编码")
            # Clean the bracketed values
            bracket_values = [re.sub(r'\[|\]', '', s) for s in match[1:] if s]
            return prefix, bracket_values

    return None, None  # In case no match is found

# Example usage:
text = "表头-商品编码[1]"
prefix, bracket_values = extract_prefix_and_bracket_values(text)
print("Prefix:", prefix)
print("Bracket Values:", bracket_values)
