

def segment_policy(text: str) -> dict:
    """
    Splits privacy policy text into structured target sections based on regex header matches.
    Returns a dictionary mapping section keys to extracted text excerpts.
    """
    lines = text.split('\n')
    current_section = "general"
    sections={"general":[]}
    for line in lines:
        clean_line = line.strip()
        if not clean_line:
            continue
        if clean_line.startswith("===") and clean_line.endswith("==="):
            currhead=clean_line.strip("=").strip().lower()
            current_section = currhead
            if current_section not in sections:
                sections[current_section] = []
            continue
        sections[current_section].append(clean_line)
    # Join lines back into single text blocks
    return {k: "\n".join(v) for k, v in sections.items() if v}
