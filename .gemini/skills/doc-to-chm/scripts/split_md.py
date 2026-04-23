import os
import re
import sys
import argparse
import shutil

def slugify(text):
    """Create a safe filename from text."""
    text = re.sub(r'[\\/*?:"<>|]', "", text)
    return text.strip().replace(' ', '_')

def clean_markdown(text):
    # Remove 3 or more consecutive newlines
    text = re.sub(r'\n{3,}', '\n\n', text)
    # Fix bold spacing issues like `** text **` to `**text**`
    text = re.sub(r'\*\*\s+([^\*]+?)\s+\*\*', r'**\1**', text)
    lines = [line.rstrip() for line in text.split('\n')]
    return '\n'.join(lines).strip() + '\n'

def find_assets_dir(source_file):
    # Look for an 'assets' folder next to the source file
    source_dir = os.path.dirname(os.path.abspath(source_file))
    assets_dir = os.path.join(source_dir, 'assets')
    if os.path.exists(assets_dir):
        return assets_dir
    return None

def main():
    parser = argparse.ArgumentParser(description="Split a Markdown file by H1/H2 headers into folders.")
    parser.add_argument("--input", required=True, help="Input .md file")
    parser.add_argument("--output-dir", required=True, help="Directory to save the split .md files and assets")
    args = parser.parse_args()

    input_file = os.path.abspath(args.input)
    output_dir = os.path.abspath(args.output_dir)

    if not os.path.exists(input_file):
        print(f"Error: {input_file} not found.")
        sys.exit(1)

    assets_src_dir = find_assets_dir(input_file)

    if os.path.exists(output_dir):
        shutil.rmtree(output_dir)
    os.makedirs(output_dir)

    with open(input_file, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    current_h1 = "00_Introduction"
    current_h2 = "00_intro"
    h1_counter = 0
    h2_counter = 0
    
    sections = {}
    current_section_key = (current_h1, current_h2)
    sections[current_section_key] = []

    # Parse by # and ##
    for line in lines:
        h1_match = re.match(r'^#\s+(.+)', line)
        h2_match = re.match(r'^##\s+(.+)', line)
        
        if h1_match:
            h1_counter += 1
            title = h1_match.group(1).strip()
            current_h1 = f"{h1_counter:02d}_{slugify(title)}"
            current_h2 = "00_intro"
            h2_counter = 0
            current_section_key = (current_h1, current_h2)
            sections[current_section_key] = [line]
        elif h2_match:
            h2_counter += 1
            title = h2_match.group(1).strip()
            current_h2 = f"{h2_counter:02d}_{slugify(title)}"
            current_section_key = (current_h1, current_h2)
            sections[current_section_key] = [line]
        else:
            sections[current_section_key].append(line)

    img_pattern = re.compile(r'!\[.*?\]\((.*?)\)|<img.*?src="(.*?)".*?>')

    # Save to disk
    for (h1_folder, h2_file), sec_lines in sections.items():
        if not sec_lines or all(not l.strip() for l in sec_lines):
            continue # Skip empty sections

        folder_path = os.path.join(output_dir, h1_folder)
        folder_assets_path = os.path.join(folder_path, 'assets')
        
        if not os.path.exists(folder_path):
            os.makedirs(folder_path)
            
        processed_lines = []
        for line in sec_lines:
            new_line = line
            matches = img_pattern.finditer(line)
            for match in matches:
                img_path = match.group(1) if match.group(1) else match.group(2)
                if not img_path: continue
                
                img_filename = os.path.basename(img_path)
                
                # Resolve and copy asset if possible
                if assets_src_dir:
                    src_img_full_path = os.path.join(assets_src_dir, img_filename)
                    if os.path.exists(src_img_full_path):
                        if not os.path.exists(folder_assets_path):
                            os.makedirs(folder_assets_path)
                        dst_img_full_path = os.path.join(folder_assets_path, img_filename)
                        shutil.copy2(src_img_full_path, dst_img_full_path)
                
                # Replace path in markdown
                new_line = new_line.replace(img_path, f'assets/{img_filename}')
            
            processed_lines.append(new_line)
            
        cleaned_text = clean_markdown("".join(processed_lines))
        
        file_path = os.path.join(folder_path, f"{h2_file}.md")
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(cleaned_text)

    print(f"Generic Markdown splitting complete into {output_dir}.")

if __name__ == "__main__":
    main()
