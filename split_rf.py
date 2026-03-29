import os
import re

def split_rf_final_v4():
    with open("rf_model.h", "r") as f:
        content = f.read()

    # 1. Split the file into "Before Score" and "Inside Score"
    # This regex splits exactly at the first 'void score' it finds
    parts = re.split(r'void score\s*\([^)]*\)\s*\{', content, maxsplit=1)
    
    if len(parts) < 2:
        print("ERROR: Could not find 'void score' function.")
        return

    header_stuff = parts[0]
    # The 'logic' is everything until the very last closing brace of the file
    remaining = parts[1]
    last_brace_idx = remaining.rfind('}')
    body_logic = remaining[:last_brace_idx].strip()

    # 2. Extract Global Variables from the body logic
    var_declarations = sorted(list(set(re.findall(r'double var\d+\[\d+\];', body_logic))))
    
    # Remove these declarations from the body so they don't cause local/global conflicts
    for decl in var_declarations:
        body_logic = body_logic.replace(decl, "")

    # 3. Chunking the body logic
    lines = body_logic.splitlines()
    chunks = []
    current_chunk = []
    brace_depth = 0
    for line in lines:
        if not line.strip(): continue
        current_chunk.append(line)
        brace_depth += line.count('{')
        brace_depth -= line.count('}')
        if brace_depth == 0 and len(current_chunk) >= 4000:
            chunks.append("\n".join(current_chunk))
            current_chunk = []
    if current_chunk:
        chunks.append("\n".join(current_chunk))

    # 4. Write the final cleaned file
    with open("rf_model_split.h", "w") as f:
        f.write("#include <Arduino.h>\n")
        # Header stuff contains helper functions like add_vectors
        f.write(header_stuff.strip() + "\n\n")
        
        f.write("// --- GLOBALS ---\n")
        for decl in var_declarations:
            f.write(f"{decl}\n")
            
        f.write("\n// --- SUB-FUNCTIONS ---\n")
        for i, chunk in enumerate(chunks):
            f.write(f"void score_part_{i}(double *input, double *output) {{\n")
            f.write(chunk)
            f.write("\n}\n\n")
            
        f.write("// --- MASTER SCORE ---\n")
        f.write("void score(double *input, double *output) {\n")
        for i in range(len(chunks)):
            f.write(f"    score_part_{i}(input, output);\n")
        f.write("}\n")

    print(f"Verified: {len(chunks)} chunks created. Original 'score' removed.")

split_rf_final_v4()
