import os
import sys
import argparse
import shutil
import subprocess
import re

def main():
    parser = argparse.ArgumentParser(description="Convert structured MD folders to flat HTMLs with a unified CSS.")
    parser.add_argument("--input-dir", required=True, help="Directory containing the MD folders (e.g., materials_md)")
    parser.add_argument("--output-dir", required=True, help="Directory to save the resulting HTMLs (e.g., materials_html)")
    parser.add_argument("--css", required=True, help="Path to the CSS file to embed")
    args = parser.parse_args()

    input_dir = os.path.abspath(args.input_dir)
    output_dir = os.path.abspath(args.output_dir)
    css_file = os.path.abspath(args.css)

    if os.path.exists(output_dir):
        shutil.rmtree(output_dir)
    os.makedirs(output_dir)
    
    assets_dst = os.path.join(output_dir, 'assets')
    os.makedirs(assets_dst)
    
    with open(css_file, 'r', encoding='utf-8') as cf:
        css_content = cf.read()
        
    # CSS: Hiding Pandoc titles and forcing layout
    optimized_css = css_content + "\n.title { display: none !important; }\nheader { display: none !important; }\n"
        
    # Inject X-UA-Compatible for IE engine support in CHM
    header_html = f"""<meta http-equiv="X-UA-Compatible" content="IE=edge">\n<meta charset="UTF-8">\n<style>\n{optimized_css}\n</style>\n"""
    header_file = os.path.join(output_dir, 'temp_header.html')
    with open(header_file, 'w', encoding='utf-8') as hf:
        hf.write(header_html)

    toc_lines = []
    folders = sorted([d for d in os.listdir(input_dir) if os.path.isdir(os.path.join(input_dir, d))])
    
    file_counter = 0
    for folder in folders:
        folder_path = os.path.join(input_dir, folder)
        
        # Copy assets
        folder_assets = os.path.join(folder_path, 'assets')
        if os.path.exists(folder_assets):
            for img in os.listdir(folder_assets):
                src_img = os.path.join(folder_assets, img)
                dst_img = os.path.join(assets_dst, img)
                if os.path.isfile(src_img) and not os.path.exists(dst_img):
                    shutil.copy2(src_img, dst_img)
                    
        md_files = sorted([f for f in os.listdir(folder_path) if f.endswith('.md')])
        for md_file in md_files:
            file_counter += 1
            md_path = os.path.join(folder_path, md_file)
            
            with open(md_path, 'r', encoding='utf-8') as f:
                first_line = f.readline().strip()
                
            title = ""
            if first_line.startswith('# '): title = first_line[2:].strip()
            elif first_line.startswith('## '): title = first_line[3:].strip()
            else: title = md_file.replace('.md', '')
                
            depth = 0 if md_file == '00_intro.md' else 1
            
            # Numeric filenames to prevent HHC5013 (Length/Char issues)
            html_filename = f"page_{file_counter:04d}.html"
            html_path = os.path.join(output_dir, html_filename)
            
            # Convert with Standalone mode to keep the "Good Style"
            try:
                subprocess.run([
                    "pandoc", md_path, "-o", html_path, 
                    "--standalone", "-H", header_file, "-t", "html4",
                    "--metadata", f"title={title}"
                ], check=True)
                
                # Sanitization: Removing ID and forced sizes
                with open(html_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                content = re.sub(r'\s(id|name)="[^"]*"', '', content)
                content = re.sub(r'(<img[^>]+)width="[^"]*"', r'\1', content)
                content = re.sub(r'(<img[^>]+)height="[^"]*"', r'\1', content)
                with open(html_path, 'w', encoding='utf-8') as f:
                    f.write(content)
                
                toc_lines.append(f"{depth} {title} | {html_filename}\n")
            except subprocess.CalledProcessError:
                pass

    os.remove(header_file)
    with open(os.path.join(output_dir, 'toc.txt'), 'w', encoding='utf-8') as f:
        f.writelines(toc_lines)

if __name__ == "__main__":
    main()
