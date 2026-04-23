import os
import subprocess
import sys
import argparse

def convert_doc_to_docx(doc_path, docx_path):
    abs_doc = os.path.abspath(doc_path)
    abs_docx = os.path.abspath(docx_path)
    
    ps_cmd = f"""
$word = New-Object -ComObject Word.Application
$word.Visible = $false
try {{
    # Open silently, read-only
    $doc = $word.Documents.Open('{abs_doc}', $false, $true)
    # Save as wdFormatXMLDocument (16)
    $doc.SaveAs('{abs_docx}', 16)
    $doc.Close()
}} catch {{
    throw $_.Exception.Message
}} finally {{
    $word.Quit()
    [System.Runtime.Interopservices.Marshal]::ReleaseComObject($word) | Out-Null
}}
"""
    print("Converting .doc to .docx using Microsoft Word COM object...")
    try:
        subprocess.run(["powershell", "-Command", ps_cmd], check=True)
        return True
    except subprocess.CalledProcessError as e:
        print(f"Error during COM conversion: {e}")
        return False

def convert_docx_to_md(docx_path, md_path, output_dir):
    print("Converting .docx to .md using Pandoc...")
    # --extract-media extracts images. If we provide just the output_dir,
    # Pandoc usually places them in output_dir/media/. 
    # We will rename 'media' to 'assets' later if needed.
    try:
        subprocess.run([
            "pandoc", docx_path, 
            "-o", md_path, 
            f"--extract-media={output_dir}",
            "-t", "markdown" # Force markdown output
        ], check=True)
        return True
    except subprocess.CalledProcessError as e:
        print(f"Error during Pandoc conversion: {e}")
        return False

def main():
    parser = argparse.ArgumentParser(description="Convert DOC/DOCX to Markdown and extract assets.")
    parser.add_argument("--input", required=True, help="Input .doc or .docx file")
    parser.add_argument("--output-dir", required=True, help="Directory to save the resulting .md and assets")
    
    args = parser.parse_args()
    
    input_file = os.path.abspath(args.input)
    output_dir = os.path.abspath(args.output_dir)
    
    if not os.path.exists(input_file):
        print(f"File not found: {input_file}")
        sys.exit(1)
        
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        
    base_name = os.path.splitext(os.path.basename(input_file))[0]
    ext = os.path.splitext(input_file)[1].lower()
    
    md_file = os.path.join(output_dir, f"{base_name}.md")
    
    working_file = input_file
    temp_docx = None
    
    if ext == '.doc':
        temp_docx = os.path.join(output_dir, f"{base_name}_temp.docx")
        success = convert_doc_to_docx(input_file, temp_docx)
        if not success:
            print("Failed to convert legacy .doc format. Please save it as .docx manually.")
            sys.exit(1)
        working_file = temp_docx
        
    success = convert_docx_to_md(working_file, md_file, output_dir)
    
    if not success:
        print("Failed to create Markdown.")
        sys.exit(1)
        
    # Pandoc extracts media to {output_dir}/media. Let's rename it to {output_dir}/assets
    media_dir = os.path.join(output_dir, "media")
    assets_dir = os.path.join(output_dir, "assets")
    
    if os.path.exists(media_dir):
        if os.path.exists(assets_dir):
            import shutil
            shutil.rmtree(assets_dir)
        os.rename(media_dir, assets_dir)
        
        # Update references in MD file from 'media/' to 'assets/'
        with open(md_file, 'r', encoding='utf-8') as f:
            content = f.read()
        content = content.replace('media/', 'assets/')
        with open(md_file, 'w', encoding='utf-8') as f:
            f.write(content)
            
    print(f"Successfully created Markdown and extracted assets to: {output_dir}")
    
    if temp_docx and os.path.exists(temp_docx):
        os.remove(temp_docx)

if __name__ == "__main__":
    main()
