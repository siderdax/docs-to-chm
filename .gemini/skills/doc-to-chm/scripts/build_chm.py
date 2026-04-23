import os
import sys
import argparse
import subprocess

HHP_TEMPLATE = """
[OPTIONS]
Compatibility=1.1 or later
Compiled file={output_chm}
Contents file={project_name}.hhc
Default topic={default_topic}
Display compile progress=No
Language=0x412 Korean (Korea)
Title={title}

[FILES]
{files}
"""

HHC_START = """<!DOCTYPE HTML PUBLIC "-//IETF//DTD HTML//EN">
<HTML><HEAD><meta name="GENERATOR" content="Microsoft&reg; HTML Help Workshop 4.1">
<!-- Sitemap 1.0 --></HEAD><BODY>
<OBJECT type="text/site properties"><param name="ImageType" value="Folder"></OBJECT>
<UL>"""

HHC_END = "</UL></BODY></HTML>"

def find_hhc_compiler():
    paths = [r"C:\Program Files (x86)\HTML Help Workshop\hhc.exe", r"C:\Program Files\HTML Help Workshop\hhc.exe"]
    for p in paths:
        if os.path.exists(p): return p
    return None

def parse_toc_file(toc_path):
    items = []
    with open(toc_path, 'r', encoding='utf-8') as f:
        for line in f:
            if not line.strip() or '|' not in line: continue
            parts = line.strip().split(' ', 1)
            try:
                depth = int(parts[0])
                rest = parts[1]
            except ValueError:
                depth = 0
                rest = line.strip()
            name_part, file_part = rest.split('|', 1)
            items.append({
                'depth': depth,
                'name': name_part.strip(),
                'file': file_part.strip()
            })
    return items

def generate_project_files(build_dir, toc_items, output_chm, title):
    project_name = "project"
    default_topic = toc_items[0]['file'] if toc_items else ""
    
    file_list = []
    # Recursive file discovery to include all assets
    for root, dirs, files in os.walk(build_dir):
        for file in files:
            if not file.endswith(('.hhp', '.hhc', '.hhk', '.chm', '.txt', '.md', '.html.bak')):
                rel_path = os.path.relpath(os.path.join(root, file), build_dir)
                file_list.append(rel_path)
                
    hhp_content = HHP_TEMPLATE.format(
        output_chm=output_chm,
        project_name=project_name,
        default_topic=default_topic,
        title=title,
        files="\n".join(file_list)
    )
    
    hhp_path = os.path.join(build_dir, f"{project_name}.hhp")
    with open(hhp_path, 'w', encoding='cp949', errors='replace') as f:
        f.write(hhp_content)
        
    hhc_body = HHC_START
    current_depth = 0
    for item in toc_items:
        if item['depth'] > current_depth:
            for _ in range(item['depth'] - current_depth): hhc_body += "\n<UL>"
        elif item['depth'] < current_depth:
            for _ in range(current_depth - item['depth']): hhc_body += "\n</UL>"
        current_depth = item['depth']
        
        hhc_body += f'\n<LI> <OBJECT type="text/sitemap">'
        hhc_body += f'<param name="Name" value="{item["name"]}">'
        hhc_body += f'<param name="Local" value="{item["file"]}">'
        hhc_body += f'</OBJECT>'
        
    for _ in range(current_depth): hhc_body += "\n</UL>"
    hhc_body += HHC_END
    
    hhc_path = os.path.join(build_dir, f"{project_name}.hhc")
    with open(hhc_path, 'w', encoding='cp949', errors='replace') as f:
        f.write(hhc_body)
    return hhp_path

def main():
    parser = argparse.ArgumentParser(description="Compiles prepared HTML and TOC into a CHM file.")
    parser.add_argument("--dir", required=True)
    parser.add_argument("--toc", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--title", default="Help Manual")
    args = parser.parse_args()
    
    output_abs = os.path.abspath(args.output)
    os.makedirs(os.path.dirname(output_abs), exist_ok=True)

    print(f"Generating CHM project files in: {args.dir}")
    hhp_path = generate_project_files(args.dir, parse_toc_file(args.toc), output_abs, args.title)

    hhc_exe = find_hhc_compiler()
    if hhc_exe:
        subprocess.run(["powershell", "-Command", "Get-Process hh -ErrorAction SilentlyContinue | Stop-Process -Force"])
        subprocess.run([hhc_exe, os.path.basename(hhp_path)], cwd=args.dir)
        if os.path.exists(output_abs):
            print(f"SUCCESS: {output_abs}")
    else:
        print("ERROR: hhc.exe not found.")

if __name__ == "__main__":
    main()
