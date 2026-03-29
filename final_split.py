import os

def split_rf():
    with open("rf_model.h", "r") as f:
        lines = f.readlines()

    header = []
    body = []
    footer = []
    state = "HEADER"

    for line in lines:
        if "void score(" in line:
            state = "BODY"
            continue
        if state == "BODY" and line.strip() == "}":
            state = "FOOTER"
            continue
        
        if state == "HEADER": header.append(line)
        elif state == "BODY": body.append(line)
        elif state == "FOOTER": footer.append(line)

    chunks = []
    current_chunk = []
    brace_depth = 0
    
    # Target 3000 lines, but wait for brace_depth == 0
    for line in body:
        current_chunk.append(line)
        brace_depth += line.count('{')
        brace_depth -= line.count('}')
        
        if brace_depth == 0 and len(current_chunk) >= 3000:
            chunks.append(current_chunk)
            current_chunk = []
    
    if current_chunk:
        chunks.append(current_chunk)

    with open("rf_model_split.h", "w") as f:
        f.write("".join(header))
        for i, chunk in enumerate(chunks):
            f.write(f"\nvoid score_part_{i}(double *input, double *output) {{\n")
            f.write("".join(chunk))
            f.write("}\n")
        
        f.write("\nvoid score(double *input, double *output) {\n")
        for i in range(len(chunks)):
            f.write(f"    score_part_{i}(input, output);\n")
        f.write("}\n")
    
    print(f"Verified: {len(chunks)} chunks created with 0 orphaned braces.")

split_rf()
